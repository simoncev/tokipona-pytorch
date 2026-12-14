"""One complete CPU supervised epoch over the full eligible interview dataset."""
import argparse
import json
import os
from pathlib import Path
import time
import subprocess
import sys
from types import SimpleNamespace

import psutil
import torch
from transformers import Trainer, TrainerCallback, TrainingArguments, DataCollatorForSeq2Seq, set_seed

from scripts.prepare_full_book import read
from scripts.train_book_assistant_v1 import sha
from tokipona_torch.training.data import load_dataset
from tokipona_torch.shared.model import load_base
from tokipona_torch.training.model import add_lora
from tokipona_torch.shared.generation import generate_answer
from tokipona_torch.training.pilot import dump, validate_split_rows

OUT = Path('runs/book-assistant-full-001')
DATA = Path('data/book_assistant_v1/full_v1')


class Progress(TrainerCallback):
    def __init__(self, started):
        self.started=started
        self.pid=os.getpid()
        path=OUT/'progress.jsonl'
        self.cursor=path.stat().st_size if path.exists() else 0
    def on_step_end(self,args,state,control,**kwargs):
        path=OUT/'progress.jsonl'
        if path.exists():
            with path.open('rb') as stream:
                stream.seek(self.cursor)
                lines=stream.read().splitlines()
                self.cursor=stream.tell()
            for line in lines:
                record=json.loads(line)
                if record.get('pid')!=self.pid:
                    print('Another writer resumed; stopping this recovery run safely.',flush=True)
                    control.should_training_stop=True
                    control.should_save=True
        dump(OUT/'heartbeat.json',dict(pid=self.pid,step=state.global_step,
             timestamp_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())))
        if (OUT/'STOP').exists():
            control.should_training_stop=True
            control.should_save=True
    def on_epoch_end(self,args,state,control,**kwargs):
        if state.global_step<state.max_steps:
            control.should_evaluate=False
    def on_log(self,args,state,control,logs=None,**kwargs):
        record=dict(logs or {},pid=self.pid,step=state.global_step,elapsed_seconds=round(time.perf_counter()-self.started,2),
                    rss_mb=round(psutil.Process().memory_info().rss/2**20,1))
        with (OUT/'progress.jsonl').open('a',encoding='utf8') as stream:
            stream.write(json.dumps(record)+'\n')
        print(json.dumps(record),flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--resume',action='store_true')
    parser.add_argument('--finish',action='store_true',help='Verify, export to Ollama, and write the report after completion')
    args=parser.parse_args()
    os.environ['HF_HUB_OFFLINE']='1'
    os.environ['TRANSFORMERS_OFFLINE']='1'
    torch.set_num_threads(4)
    set_seed(42)
    started=time.perf_counter()
    if (OUT/'completed.json').exists():
        if args.finish:
            finish_delivery()
            return
        raise ValueError('Completed run exists; preserve it')
    if OUT.exists() and any(OUT.iterdir()) and not args.resume:
        raise ValueError('Run exists; use --resume after interruption')
    dataset_manifest=json.loads((DATA/'manifest.json').read_text(encoding='utf8'))
    for name,expected in dataset_manifest['output_sha256'].items():
        if sha(DATA/name)!=expected: raise ValueError('Frozen dataset changed')
    for path,expected in dataset_manifest['input_sha256'].items():
        if sha(path)!=expected: raise ValueError('Source input changed')
    train_rows,valid_rows=read(DATA/'train.jsonl'),read(DATA/'validation.jsonl')
    validate_split_rows(train_rows,valid_rows)
    OUT.mkdir(parents=True,exist_ok=True)
    # Windows releases this byte-range lease automatically if the process dies.
    import msvcrt
    lease=(OUT/'train.lock').open('a+b')
    if lease.tell()==0:
        lease.write(b'0');lease.flush()
    lease.seek(0)
    try: msvcrt.locking(lease.fileno(),msvcrt.LK_NBLCK,1)
    except OSError as exc: raise ValueError('Another recovery trainer holds the run lease') from exc
    # A process-scoped request prevents idle sleep without changing the user's power plan or display.
    import ctypes
    import atexit
    keep_awake=ctypes.windll.kernel32.SetThreadExecutionState
    if not keep_awake(0x80000001):
        raise OSError('Could not request temporary system wakefulness')
    atexit.register(keep_awake,0x80000000)
    dump(OUT/'process.json',dict(pid=os.getpid(),resume=args.resume,
         timestamp_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())))
    model,tokenizer,_=load_base('models/SmolLM2-360M-Instruct','cpu')
    train=load_dataset(DATA/'train.jsonl',tokenizer,1536,'response')
    valid=load_dataset(DATA/'validation.jsonl',tokenizer,1536,'response')
    comparisons_path=OUT/'before_after.json'
    if comparisons_path.exists():
        comparisons=json.loads(comparisons_path.read_text(encoding='utf8'))
    else:
        comparisons=[]
        for row in read('data/book_assistant_v1/chat_v1/validation.jsonl'):
            result=generate_answer(model,tokenizer,row['messages'][:-1],128,True)
            comparisons.append(dict(id=row['id'],reference=row['messages'][-1]['content'],
                prompt=row['messages'][:-1],before=result))
            print('Baseline:',row['id'],flush=True)
        dump(comparisons_path,comparisons)
    model=add_lora(model,SimpleNamespace(layers=8,rank=8,alpha=16,four_bit=False))
    model.config.use_cache=False
    settings=TrainingArguments(output_dir=str(OUT/'checkpoints'),num_train_epochs=1,
        learning_rate=0.0003,lr_scheduler_type='constant',optim='adamw_torch',
        per_device_train_batch_size=1,per_device_eval_batch_size=1,gradient_accumulation_steps=1,
        gradient_checkpointing=True,gradient_checkpointing_kwargs={'use_reentrant':False},
        use_cpu=True,logging_steps=10,eval_strategy='epoch',save_strategy='steps',save_steps=100,
        save_total_limit=2,report_to=[],seed=42,data_seed=42,disable_tqdm=True,dataloader_pin_memory=False)
    trainer=Trainer(model=model,args=settings,train_dataset=train,eval_dataset=valid,
        processing_class=tokenizer,data_collator=DataCollatorForSeq2Seq(tokenizer),callbacks=[Progress(started)])
    run_path=OUT/'run.json'
    if run_path.exists():
        manifest=json.loads(run_path.read_text(encoding='utf8'))
    else:
        baseline=trainer.evaluate()
        manifest=dict(stage='supervised LoRA',device='cpu',dtype='float32',epochs=1,threads=4,
            train_examples=len(train),validation_examples=len(valid),final_test_used=False,
            settings=settings.to_dict(),initial_validation_loss=baseline['eval_loss'],
            validation_loss_note='Trainer mean of per-example response losses; differs from earlier token-weighted pilot metric.',
            trainable_parameters=sum(p.numel() for p in model.parameters() if p.requires_grad),
            dataset_manifest_sha256=sha(DATA/'manifest.json'),
            model_config_sha256=sha('models/SmolLM2-360M-Instruct/config.json'),
            model_weights_sha256=sha('models/SmolLM2-360M-Instruct/model.safetensors'),
            dependencies={x:__import__('importlib.metadata',fromlist=['version']).version(x) for x in ['torch','transformers','peft','accelerate']})
        dump(run_path,manifest)
    checkpoint=None
    if args.resume:
        from transformers.trainer_utils import get_last_checkpoint
        checkpoint=get_last_checkpoint(str(OUT/'checkpoints'))
        if checkpoint is None: raise ValueError('No recoverable checkpoint found')
    outcome=trainer.train(resume_from_checkpoint=checkpoint)
    if trainer.state.global_step<len(train):
        dump(OUT/'interrupted.json',dict(step=trainer.state.global_step,status='Checkpointed before full epoch completion'))
        return
    model.config.use_cache=True
    trainer.save_model(str(OUT/'adapter'))
    tokenizer.save_pretrained(OUT/'adapter')
    final=next((r for r in reversed(trainer.state.log_history)
                if 'eval_loss' in r and r.get('step')==trainer.state.global_step),None)
    if final is None: raise ValueError('Final epoch validation was not recorded')
    manifest.update(final_validation_loss=final['eval_loss'],training_metrics=outcome.metrics,
                    completed_steps=trainer.state.global_step,elapsed_seconds=time.perf_counter()-started)
    dump(run_path,manifest)
    for row in comparisons:
        row['after']=generate_answer(model,tokenizer,row['prompt'],128,True)
        dump(comparisons_path,comparisons)
        print('Tuned:',row['id'],flush=True)
    dump(OUT/'completed.json',dict(status='completed',steps=trainer.state.global_step,
        elapsed_seconds=time.perf_counter()-started,final_test_used=False))
    print(json.dumps(manifest,indent=2),flush=True)
    if args.finish: finish_delivery()


def finish_delivery():
    if not (OUT/'delivery.json').exists():
        subprocess.run([sys.executable,'-u','-m','scripts.finalize_full_book'],check=True)
    subprocess.run([sys.executable,'-m','scripts.report_full_book'],check=True)


if __name__=='__main__': main()
