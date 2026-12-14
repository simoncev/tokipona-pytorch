"""Fresh-base merged-book Q&A LoRA experiment. No exports or previous adapters modified."""
import argparse
import atexit
from collections import Counter
import ctypes
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import time
from types import SimpleNamespace

from scripts.training_sources import TRAINING_SOURCES

for key in ('HF_HUB_OFFLINE','TRANSFORMERS_OFFLINE','HF_HUB_DISABLE_TELEMETRY','DO_NOT_TRACK',
            'WANDB_DISABLED','VSCMD_SKIP_SENDTELEMETRY','DOTNET_CLI_TELEMETRY_OPTOUT'):
    os.environ[key] = '1'
os.environ['WANDB_MODE'] = 'disabled'
os.environ['TOKENIZERS_PARALLELISM'] = 'false'
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/'data/merged_keyword_qa_v1'
BASE = ROOT/'models/SmolLM2-360M-Instruct'
DEFAULT = ROOT/'runs/merged-keyword-base-v1-001'


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def rows(path):
    return [json.loads(s) for s in Path(path).read_text(encoding='utf-8-sig').splitlines() if s.strip()]


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def utc():
    return datetime.now(timezone.utc).isoformat()


def save(path, value):
    path = Path(path)
    temp = path.with_suffix(path.suffix+'.tmp')
    temp.write_bytes((json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
    for attempt in range(8):
        try:
            temp.replace(path)
            return
        except PermissionError:
            if attempt==7: raise
            time.sleep(min(.025*2**attempt,.5))


def select_seen(train, books):
    result=[]
    for book in books:
        group={}
        for r in train:
            if r['book_key']==book:
                group.setdefault(r['concept_group'],[]).append(r)
        chosen=[]
        for values in group.values():
            chosen.append(values.pop(0))
        remaining=[r for values in group.values() for r in values]
        result.extend((chosen+remaining)[:8])
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=DEFAULT)
    parser.add_argument('--smoke',action='store_true')
    parser.add_argument('--resume',action='store_true')
    args=parser.parse_args()
    os.chdir(ROOT)
    out=args.output.resolve()
    if args.smoke and out==DEFAULT: parser.error('Smoke requires a separate output path')
    if (out/'completed.json').exists(): raise ValueError('Completed run preserved')
    if out.exists() and any(out.iterdir()) and not args.resume: raise ValueError('Existing run preserved; use --resume')
    out.mkdir(parents=True,exist_ok=True)
    import msvcrt
    lease=(out/'train.lock').open('a+b')
    if lease.tell()==0: lease.write(b'0'); lease.flush()
    lease.seek(0)
    try: msvcrt.locking(lease.fileno(),msvcrt.LK_NBLCK,1)
    except OSError as exc: raise ValueError('A trainer already holds this run lock') from exc
    atexit.register(lease.close)
    wake=ctypes.windll.kernel32.SetThreadExecutionState
    if not wake(0x80000003): raise OSError('Windows rejected wakefulness request')
    atexit.register(wake,0x80000000)
    started=time.perf_counter()
    save(out/'process.json',dict(pid=os.getpid(),started_utc=utc(),smoke=args.smoke,resume=args.resume,
                                wake_request='ES_CONTINUOUS | ES_SYSTEM_REQUIRED | ES_DISPLAY_REQUIRED'))
    def heartbeat(stage,step=0,**extra):
        record=dict(pid=os.getpid(),stage=stage,step=step,utc=utc(),
                    session_elapsed_seconds=round(time.perf_counter()-started,2),**extra)
        save(out/'heartbeat.json',record)
        return record
    heartbeat('validating_dataset')
    manifest=read(DATA/'manifest.json')
    if manifest['split_counts']!={'train':2311,'test':477,'validation':365,'legacy_validation':935}:
        raise ValueError('Unexpected frozen dataset counts')
    for name,expected in manifest['input_sha256'].items():
        if sha(ROOT/name)!=expected: raise ValueError('Dataset input changed: '+name)
    for name,expected in manifest['output_sha256'].items():
        if sha(DATA/name)!=expected: raise ValueError('Dataset output changed: '+name)
    audit=read(ROOT/'runs/dataset-audits/merged-keyword-qa-v1.json')
    if audit['status']!='passed' or audit['manifest_sha256']!=sha(DATA/'manifest.json'):
        raise ValueError('Matching independent dataset audit required')
    # Only training and development content are loaded. Hashing test files for
    # integrity above does not expose their questions or answers to the trainer.
    train_rows=rows(DATA/'train.jsonl')
    valid_rows=rows(DATA/'validation.jsonl')
    books=sorted({r['book_key'] for r in train_rows})
    if {r['concept_group'] for r in train_rows}&{r['concept_group'] for r in valid_rows}:
        raise ValueError('Development family in training')
    for book in books:
        if abs(sum(r['sampling_weight'] for r in train_rows if r['book_key']==book)-1/8)>1e-10:
            raise ValueError('Invalid book weights')
    seen_rows=select_seen(train_rows,books)
    if args.smoke:
        train_rows=[r for book in books for r in [v for v in train_rows if v['book_key']==book][:2]]
        valid_rows=[next(r for r in valid_rows if r['book_key']==book) for book in books]
        seen_rows=[next(r for r in train_rows if r['book_key']==book) for book in books]
    from tokipona_torch.training.book_sampling import BookBalancedSampler
    sampler=BookBalancedSampler(train_rows,seed=42)
    schedule=[sampler.indices(e) for e in range(3)]
    for e,sequence in enumerate(schedule):
        actual=Counter(train_rows[i]['book_key'] for i in sequence)
        if dict(actual)!=sampler.quotas(e): raise ValueError('Unbalanced sampling schedule')
        if sequence!=sampler.indices(e): raise ValueError('Sampling is not reproducible')
    flat_schedule=sum(schedule,[])
    if set(flat_schedule)!=set(range(len(train_rows))): raise ValueError('Schedule misses training examples')
    expected_steps=2 if args.smoke else len(flat_schedule)
    original=read(ROOT/'runs/book-assistant-full-001/run.json')
    if sha(BASE/'model.safetensors')!=original['model_weights_sha256'] or sha(BASE/'config.json')!=original['model_config_sha256']:
        raise ValueError('Original base changed')
    import psutil
    import torch
    from transformers import Trainer, TrainerCallback, TrainingArguments, DataCollatorForSeq2Seq, set_seed
    from tokipona_torch.shared.model import load_base, load_adapter
    from tokipona_torch.training.model import add_lora
    from tokipona_torch.training.data import encode, inspect_example
    from tokipona_torch.shared.generation import generate_answer
    if psutil.virtual_memory().available<5*2**30: raise ValueError('Need at least 5 GiB available RAM')
    torch.set_num_threads(4)
    set_seed(42)
    protocol=dict(stage='fresh-base merged-book supervised LoRA',base=str(BASE.relative_to(ROOT)),
        base_sha256=sha(BASE/'model.safetensors'),base_config_sha256=sha(BASE/'config.json'),
        new_adapter=True,prior_custom_adapter_used=False,smoke=args.smoke,dataset_manifest_sha256=sha(DATA/'manifest.json'),
        system=manifest['system'],train_examples=len(train_rows),validation_examples=len(valid_rows),
        train_seen_examples=len(seen_rows),epochs=3,expected_steps=expected_steps,device='cpu',dtype='float32',
        threads=4,batch_size=1,learning_rate=.00005,schedule='linear',warmup_ratio=.05,max_length=1024,
        lora=dict(layers=16,rank=16,alpha=32,targets=['q_proj','v_proj']),
        sampling='deterministic book-balanced cycling: per-book quotas differ by at most one per epoch; every row covered across three epochs',
        new_test_used=False,original_final_test_used=False,legacy_validation_used=False,
        source_sha256={p:sha(ROOT/p) for p in ('scripts/train_merged_keyword_base.py', 'tokipona_torch/training/book_sampling.py',
            *TRAINING_SOURCES)})
    if (out/'protocol.json').exists() and read(out/'protocol.json')!=protocol: raise ValueError('Resume protocol changed')
    save(out/'protocol.json',protocol)
    save(out/'sampling_schedule.json',dict(epochs=[dict(epoch=e,book_draws=sampler.quotas(e),
        row_ids_sha256=hashlib.sha256('\n'.join(train_rows[i]['id'] for i in sequence).encode()).hexdigest())
        for e,sequence in enumerate(schedule)],unique_rows_covered=len(set(flat_schedule)),
        total_draws=len(flat_schedule),seed=42,guaranteed_full_training_coverage=True))
    heartbeat('loading_original_base')
    base_model,tokenizer,_=load_base(str(BASE),'cpu')
    if getattr(base_model,'peft_config',None): raise ValueError('Base unexpectedly has an adapter')
    comparisons=[]
    for book in books:
        for scope,pool in [('train_seen',train_rows),('development',valid_rows)]:
            candidates=[r for r in pool if r['book_key']==book]
            row=next((r for r in candidates if r['prompt_mode']!='book_scoped'),candidates[0])
            comparisons.append(dict(id=row['id'],book_key=book,scope=scope,prompt=row['messages'][:-1],reference=row['messages'][-1]['content']))
    if args.smoke: comparisons=comparisons[:2]
    else:
        for identifier,q in [('algorithm','What is algorithm?'),
            ('algorithm-program','How does an algorithm differ from a computer program?'),
            ('abstraction','In The Age of Algorithms, why do the mechanic and the traffic officer describe the same car differently?'),
            ('dp','In Design and Analysis of Algorithms: A Contemporary Perspective, how does dynamic programming avoid repeated work, and when should a table entry be computed?')]:
            comparisons.append(dict(id=identifier,scope='previously_used_development_diagnostic',
                prompt=[dict(role='system',content=manifest['system']),dict(role='user',content=q)],reference=None))
    base_model.eval()
    base_reference=generate_answer(base_model,tokenizer,comparisons[0]['prompt'],128,True)
    model=add_lora(base_model,SimpleNamespace(layers=16,rank=16,alpha=32,four_bit=False))
    if not all(torch.count_nonzero(p).item()==0 for name,p in model.named_parameters() if 'lora_B' in name):
        raise ValueError('Fresh adapter is not initialized with zero B matrices')
    model.eval()
    fresh_reference=generate_answer(model,tokenizer,comparisons[0]['prompt'],128,True)
    if base_reference!=fresh_reference: raise ValueError('Fresh LoRA changes original-base generation')
    save(out/'base_initialization.json',dict(verified=True,prior_adapter_loaded=False,
        base_sha256=protocol['base_sha256'],fresh_lora_zero_b=True,exact_base_generation_match=True,
        prompt=comparisons[0]['prompt'],generation=base_reference))
    if (out/'before_after.json').exists(): comparisons=read(out/'before_after.json')
    for item in comparisons:
        if 'before' not in item:
            item['before']=generate_answer(model,tokenizer,item['prompt'],128,True)
            save(out/'before_after.json',comparisons)
            heartbeat('baseline_generation',id=item['id'])
            print('Baseline:',item['id'],flush=True)
    initial_adapter={n:p.detach().cpu().clone() for n,p in model.named_parameters() if p.requires_grad}
    if sum(p.numel() for p in initial_adapter.values())!=819200: raise ValueError('Unexpected trainable parameter count')
    def encoded(records,training=False):
        values=[]
        for i,row in enumerate(records):
            audit=inspect_example(row,tokenizer,1024)
            if audit['truncated'] or not audit['eos_supervised']: raise ValueError('Bad tokenization: '+row['id'])
            value=encode(row,tokenizer,1024,'response')
            if training: value['_sample_index']=i
            values.append(value)
        return values
    eval_data={'validation_'+book:encoded([r for r in valid_rows if r['book_key']==book]) for book in books}
    eval_data['train_seen']=encoded(seen_rows)
    checkpoint=None
    observed=[]
    if args.resume:
        from transformers.trainer_utils import get_last_checkpoint
        checkpoint=get_last_checkpoint(str(out/'checkpoints')) if (out/'checkpoints').exists() else None
        if checkpoint:
            observed=read(Path(checkpoint)/'sampling_observed.json')['indices']
            if len(observed)!=read(Path(checkpoint)/'trainer_state.json')['global_step']:
                raise ValueError('Sampling recovery trace differs from checkpoint')
        elif (out/'progress.jsonl').exists() and any(r['step']>0 for r in rows(out/'progress.jsonl')):
            raise ValueError('No recovery checkpoint for prior updates')
    class Progress(TrainerCallback):
        def on_step_end(self,training_args,state,control,**kwargs):
            heartbeat('training',state.global_step,total_steps=expected_steps,rss_mib=round(psutil.Process().memory_info().rss/2**20,1))
            if (out/'STOP').exists(): control.should_training_stop=True; control.should_save=True
        def on_log(self,training_args,state,control,logs=None,**kwargs):
            record=heartbeat('training_or_evaluation',state.global_step,total_steps=expected_steps,metrics=logs or {})
            with (out/'progress.jsonl').open('a',encoding='utf-8') as stream: stream.write(json.dumps(record)+'\n')
            print(json.dumps(record),flush=True)
        def on_save(self,training_args,state,control,**kwargs):
            path=out/'checkpoints'/f'checkpoint-{state.global_step}'
            save(path/'sampling_observed.json',dict(indices=observed,steps=state.global_step))
    collate_base=DataCollatorForSeq2Seq(tokenizer)
    def collate(features):
        sample_indices=[f.get('_sample_index') for f in features]
        batch=collate_base([{k:v for k,v in f.items() if k!='_sample_index'} for f in features])
        if sample_indices[0] is not None: batch['_sample_index']=torch.tensor(sample_indices)
        return batch
    class BalancedTrainer(Trainer):
        def _get_train_sampler(self,train_dataset=None): return sampler
        def training_step(self,model,inputs,*positional,**keywords):
            for index in inputs.pop('_sample_index').tolist():
                if index!=flat_schedule[len(observed)]: raise ValueError('Observed sampler differs from frozen schedule')
                observed.append(index)
            return super().training_step(model,inputs,*positional,**keywords)
    settings=TrainingArguments(output_dir=str(out/'checkpoints'),num_train_epochs=3,max_steps=2 if args.smoke else -1,
        learning_rate=.00005,lr_scheduler_type='linear',warmup_ratio=.05,optim='adamw_torch',
        per_device_train_batch_size=1,per_device_eval_batch_size=1,gradient_accumulation_steps=1,
        gradient_checkpointing=True,gradient_checkpointing_kwargs={'use_reentrant':False},use_cpu=True,
        logging_steps=1 if args.smoke else 10,eval_strategy='steps',eval_steps=1 if args.smoke else 1000,
        save_strategy='steps',save_steps=1 if args.smoke else 250,save_total_limit=3,
        report_to=[],seed=42,data_seed=42,disable_tqdm=True,dataloader_pin_memory=False,
        dataloader_num_workers=0,remove_unused_columns=False,max_grad_norm=1.)
    model.config.use_cache=False
    trainer=BalancedTrainer(model=model,args=settings,train_dataset=encoded(train_rows,True),eval_dataset=eval_data,
        processing_class=tokenizer,data_collator=collate,callbacks=[Progress()])
    if (out/'run.json').exists(): run=read(out/'run.json')
    else:
        initial=trainer.evaluate()
        run=dict(protocol=protocol,initial_validation=initial,started_utc=utc(),trainable_parameters=819200,
            base_initialization_verified=True,new_test_used=False,original_final_test_used=False,
            validation_note='Development families are held out of the new run. Exact training probes measure memorization. Test and legacy evaluation content are not used.',
            dependencies={name:__import__('importlib.metadata',fromlist=['version']).version(name) for name in ('torch','transformers','peft','accelerate')})
        save(out/'run.json',run)
    outcome=trainer.train(resume_from_checkpoint=checkpoint)
    if trainer.state.global_step<expected_steps:
        save(out/'interrupted.json',dict(step=trainer.state.global_step,utc=utc(),recoverable=True))
        return
    if trainer.state.global_step!=expected_steps or len(observed)!=expected_steps:
        raise ValueError('Unexpected update or sampling count')
    if not args.smoke and set(observed)!=set(range(len(train_rows))): raise ValueError('Training skipped source rows')
    save(out/'sampling_observed.json',dict(steps=len(observed),book_draws=dict(Counter(train_rows[i]['book_key'] for i in observed)),
        unique_training_rows=len(set(observed)),exact_schedule_match=observed==flat_schedule[:expected_steps]))
    final=trainer.evaluate()
    changed=any(not torch.equal(initial_adapter[n],p.detach().cpu()) for n,p in model.named_parameters() if n in initial_adapter)
    if not changed: raise ValueError('Adapter weights did not change')
    del initial_adapter
    model.config.use_cache=True
    trainer.save_model(str(out/'adapter'))
    tokenizer.save_pretrained(out/'adapter')
    model.eval()
    for item in comparisons:
        item['after']=generate_answer(model,tokenizer,item['prompt'],128,True)
        save(out/'before_after.json',comparisons)
        heartbeat('final_generation',expected_steps,id=item['id'])
    expected=comparisons[0]['after']
    del trainer,model,base_model
    import gc
    gc.collect()
    reloaded,reload_tokenizer=load_adapter(out/'adapter',str(BASE),'cpu')
    actual=generate_answer(reloaded,reload_tokenizer,comparisons[0]['prompt'],128,True)
    if actual!=expected: raise ValueError('Exact saved-adapter generation reload failed')
    if sha(BASE/'model.safetensors')!=protocol['base_sha256']: raise ValueError('Base weights changed')
    save(out/'reload_verification.json',dict(matches=True,id=comparisons[0]['id'],generation=actual,
                                           adapter_sha256=sha(out/'adapter/adapter_model.safetensors')))
    run.update(final_validation=final,completed_steps=expected_steps,completed_utc=utc(),
               adapter_weight_changes_verified=True,sampling_verified=True,training_metrics=outcome.metrics)
    save(out/'run.json',run)
    report=['# Fresh-base merged keyword Q&A experiment','',
        f'{expected_steps} updates; {len(train_rows)} source training rows; fresh LoRA on the original base; eight-book balanced cycling.',
        '', 'New test and protected legacy evaluation were not used. Loss is not factual-accuracy proof.', '',
        '| Scope | Before | After |','|---|---:|---:|']
    for scope in ['train_seen']+['validation_'+b for b in books]:
        key='eval_'+scope+'_loss'
        report.append(f'| {scope} | {run["initial_validation"][key]:.6f} | {final[key]:.6f} |')
    for item in comparisons:
        report.extend(['', '## '+item['id'],'',item['prompt'][-1]['content'],'','Before: '+item['before']['text'],'','After: '+item['after']['text']])
    (out/'report.md').write_bytes(('\n'.join(report)+'\n').encode('utf-8'))
    save(out/'completed.json',dict(status='completed',utc=utc(),steps=expected_steps,smoke=args.smoke,
        reload_verified=True,base_initialization_verified=True,adapter_weight_changes_verified=True,
        sampling_verified=True,new_test_used=False,original_final_test_used=False))
    heartbeat('completed',expected_steps,total_steps=expected_steps)
    print('Verified completion:',expected_steps,flush=True)


if __name__=='__main__': main()
