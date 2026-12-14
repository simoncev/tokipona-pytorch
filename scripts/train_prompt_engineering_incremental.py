"""Continue the latest corrected adapter on Prompt Engineering for Generative AI, with replay.

No automatic export. --resume uses this run's latest optimizer checkpoint.
A STOP file requests a saved interruption. Windows wakefulness is temporary.
"""
import argparse
import atexit
import ctypes
import gc
import json
import os
from pathlib import Path
import sys
import time
for key in ('HF_HUB_OFFLINE','TRANSFORMERS_OFFLINE','HF_HUB_DISABLE_TELEMETRY','DO_NOT_TRACK',
            'WANDB_DISABLED','VSCMD_SKIP_SENDTELEMETRY','DOTNET_CLI_TELEMETRY_OPTOUT'):
    os.environ[key]='1'
os.environ['WANDB_MODE']='disabled'
os.environ['TOKENIZERS_PARALLELISM']='false'
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.train_merged_keyword_base import read,rows,save,sha,utc
DATA=ROOT/'data/prompt_engineering_sft_v1'
BASE=ROOT/'models/SmolLM2-360M-Instruct'
PARENT=ROOT/'runs/ai-coders-incremental-v1-001'
PRIOR=PARENT/'adapter'
DEFAULT=ROOT/'runs/prompt-engineering-incremental-v1-001'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--resume',action='store_true')
    parser.add_argument('--output',type=Path,default=DEFAULT)
    args=parser.parse_args()
    os.chdir(ROOT)
    out=args.output.resolve()
    if (out/'completed.json').exists():
        raise ValueError('Completed run preserved')
    if out.exists() and any(out.iterdir()) and not args.resume:
        raise ValueError('Existing run preserved; inspect it and use --resume')
    out.mkdir(parents=True,exist_ok=True)
    import msvcrt
    lease=(out/'train.lock').open('a+b')
    if lease.tell()==0:
        lease.write(b'0');lease.flush()
    lease.seek(0)
    try:
        msvcrt.locking(lease.fileno(),msvcrt.LK_NBLCK,1)
    except OSError as exc:
        raise ValueError('Another trainer holds this run lock') from exc
    atexit.register(lease.close)
    wake=ctypes.windll.kernel32.SetThreadExecutionState
    if not wake(0x80000003):
        raise OSError('Windows rejected temporary wakefulness')
    atexit.register(wake,0x80000000)
    start=time.perf_counter()
    save(out/'process.json',dict(pid=os.getpid(),started_utc=utc(),resume=args.resume,
         wake_request='ES_CONTINUOUS | ES_SYSTEM_REQUIRED | ES_DISPLAY_REQUIRED'))
    manifest=read(DATA/'manifest.json')
    expected=manifest['expected_steps']
    def heartbeat(stage,step=0,**extra):
        save(out/'heartbeat.json',dict(pid=os.getpid(),utc=utc(),stage=stage,step=step,
            total_steps=expected,elapsed_seconds=round(time.perf_counter()-start,2),**extra))
    heartbeat('checking_inputs')
    for name,digest in manifest['input_sha256'].items():
        if sha(ROOT/name)!=digest:
            raise ValueError('Frozen input changed: '+name)
    for name,digest in manifest['output_sha256'].items():
        if sha(DATA/name)!=digest:
            raise ValueError('Frozen dataset changed: '+name)
    completed=read(PARENT/'completed.json')
    parent_protocol=read(PARENT/'run.json')['protocol']
    deployment=read(ROOT/'models/tokipona-ai-coders-v1/deployment.json')
    prior_hash=sha(PRIOR/'adapter_model.safetensors')
    if not (completed['status']=='completed' and completed['steps']==354 and completed['smoke'] is False
            and completed['reload_verified'] is True and read(PARENT/'reload_verification.json')['matches'] is True
            and read(PARENT/'reload_verification.json')['adapter_sha256']==prior_hash and deployment['adapter_sha256']==prior_hash):
        raise ValueError('Verified AI and Machine Learning for Coders parent adapter required')
    base_hash=sha(BASE/'model.safetensors')
    assert base_hash==parent_protocol['base_sha256']
    train=rows(DATA/'training.jsonl')
    scopes={scope:rows(DATA/name) for scope,name in dict(
        new_held_cards='validation_held_cards.jsonl',new_paraphrases='validation_paraphrases.jsonl',
        new_seen='validation_seen.jsonl',prior_retention='validation_retention.jsonl').items()}
    assert len(train)==manifest['new_train_examples']+manifest['replay_examples'] and expected==2*len(train)
    assert all(r['approved_for_training'] is True and r['split']=='train' for r in train)
    taught={r['group_id'] for r in rows(DATA/'train_new.jsonl')}
    assert not taught&{r['group_id'] for r in scopes['new_held_cards']}
    protocol=dict(title=manifest['title'],stage='incremental closed-book keyword Q&A with replay',
        parent_adapter=str(PRIOR.relative_to(ROOT)),parent_adapter_sha256=prior_hash,
        base=str(BASE.relative_to(ROOT)),base_sha256=base_hash,new_adapter=False,
        system=manifest['system'],dataset_manifest_sha256=sha(DATA/'manifest.json'),
        training_examples=len(train),new_examples=manifest['new_train_examples'],replay_examples=manifest['replay_examples'],epochs=2,expected_steps=expected,
        learning_rate=manifest['learning_rate'],optimizer='fresh AdamW for this data stage',
        max_length=512,device='cpu',dtype='float32',threads=4,batch_size=1,smoke=False,
        final_test_used=False,evaluation_note=manifest['evaluation_note'],
        trainer_sha256=sha(Path(__file__)))
    if (out/'protocol.json').exists():
        assert read(out/'protocol.json')==protocol
    else:
        save(out/'protocol.json',protocol)
    import psutil
    if psutil.virtual_memory().available<5*2**30:
        raise ValueError('At least 5 GiB available RAM required')
    # Windows venv launchers can remain as a Python parent of the real interpreter.
    # They are part of this invocation, not duplicate trainers.
    own_processes={os.getpid()}|{p.pid for p in psutil.Process().parents()}
    for process in psutil.process_iter(['pid','name','cmdline']):
        try:
            if process.pid in own_processes or 'python' not in (process.info['name'] or '').lower():
                continue
            commands=process.info['cmdline'] or []
            if any(Path(arg).name.startswith('train_') or arg.startswith('scripts.train_') for arg in commands):
                raise ValueError('Another Python trainer is visible, PID '+str(process.pid))
        except (psutil.AccessDenied,psutil.NoSuchProcess):
            pass
    import torch
    from transformers import Trainer,TrainerCallback,TrainingArguments,DataCollatorForSeq2Seq,set_seed
    from peft import PeftModel,get_peft_model_state_dict
    from safetensors.torch import load_file
    from tokipona_torch.shared.model import load_base, load_adapter
    from tokipona_torch.training.data import encode, inspect_example
    from tokipona_torch.shared.generation import generate_answer
    torch.set_num_threads(4)
    set_seed(42)
    heartbeat('loading_parent')
    base,tokenizer,_=load_base(str(BASE),'cpu',tokenizer_source=str(PRIOR))
    model=PeftModel.from_pretrained(base,str(PRIOR),is_trainable=True)
    saved=load_file(str(PRIOR/'adapter_model.safetensors'))
    loaded=get_peft_model_state_dict(model)
    assert set(saved)==set(loaded) and all(torch.equal(saved[k],loaded[k].cpu()) for k in saved)
    del saved,loaded,base
    initial={name:p.detach().cpu().clone() for name,p in model.named_parameters() if p.requires_grad}
    assert sum(p.numel() for p in initial.values())==819200
    def encoded(records):
        values=[]
        for row in records:
            audit=inspect_example(row,tokenizer,512)
            if audit['truncated'] or not audit['eos_supervised']:
                raise ValueError('Invalid supervision: '+row['id'])
            values.append(encode(row,tokenizer,512,'response'))
        return values
    if (out/'before_after.json').exists():
        comparisons=read(out/'before_after.json')
    else:
        comparisons=[]
        for scope,pool in [('new_seen',scopes['new_seen']),('new_held_cards',scopes['new_held_cards']),
                           ('new_paraphrases',scopes['new_paraphrases'])]:
            for row in pool[:2]:
                comparisons.append(dict(id=row['id'],scope=scope,prompt=row['messages'][:-1],
                    reference=row['messages'][-1]['content']))
        for row in rows(ROOT/'runs/corrective-merged-v1-001/probes.jsonl')[:3]:
            comparisons.append(dict(id=row['id'],scope='prior_corrected_fact',prompt=row['messages'],reference=row['reference']))
        for row in read(ROOT/'runs/merged-keyword-base-v1-001/before_after.json'):
            if row['id'] in ('algorithm','algorithm-program'):
                comparisons.append(dict(id=row['id'],scope='prior_general_diagnostic',prompt=row['prompt'],reference=row.get('reference')))
        save(out/'before_after.json',comparisons)
    for row in comparisons:
        if 'before' not in row:
            heartbeat('baseline_generation',id=row['id'])
            row['before']=generate_answer(model,tokenizer,row['prompt'],96,True)
            save(out/'before_after.json',comparisons)
    model.config.use_cache=False
    class Progress(TrainerCallback):
        def on_step_end(self,args,state,control,**kwargs):
            heartbeat('training',state.global_step)
            if (out/'STOP').exists():
                control.should_training_stop=True
                control.should_save=True
        def on_log(self,args,state,control,logs=None,**kwargs):
            record=dict(step=state.global_step,total_steps=expected,utc=utc(),metrics=logs or {})
            with (out/'progress.jsonl').open('a',encoding='utf-8') as stream:
                stream.write(json.dumps(record)+'\n')
            heartbeat('evaluation' if any(k.startswith('eval_') for k in (logs or {})) else 'training',state.global_step)
            print(json.dumps(record),flush=True)
    settings=TrainingArguments(output_dir=str(out/'checkpoints'),num_train_epochs=2,
        learning_rate=protocol['learning_rate'],lr_scheduler_type='linear',warmup_ratio=.05,
        optim='adamw_torch',per_device_train_batch_size=1,per_device_eval_batch_size=1,
        gradient_checkpointing=True,gradient_checkpointing_kwargs={'use_reentrant':False},
        use_cpu=True,logging_steps=10,eval_strategy='steps',eval_steps=50,save_strategy='steps',
        save_steps=50,save_total_limit=3,report_to=[],seed=42,data_seed=42,disable_tqdm=True,
        dataloader_pin_memory=False,max_grad_norm=1.)
    trainer=Trainer(model=model,args=settings,train_dataset=encoded(train),
        eval_dataset={key:encoded(value) for key,value in scopes.items()},processing_class=tokenizer,
        data_collator=DataCollatorForSeq2Seq(tokenizer),callbacks=[Progress()])
    if (out/'run.json').exists():
        run=read(out/'run.json')
        assert run['protocol']==protocol
    else:
        heartbeat('baseline_validation')
        run=dict(protocol=protocol,initial_validation=trainer.evaluate(),started_utc=utc(),
            trainable_parameters=sum(p.numel() for p in model.parameters() if p.requires_grad),
            parent_tensor_identity_verified=True,final_test_used=False)
        save(out/'run.json',run)
    checkpoint=None
    if args.resume:
        from transformers.trainer_utils import get_last_checkpoint
        checkpoint=get_last_checkpoint(str(out/'checkpoints')) if (out/'checkpoints').exists() else None
        if checkpoint is None and (out/'progress.jsonl').exists() and any(r['step']>0 for r in rows(out/'progress.jsonl')):
            raise ValueError('No recovery checkpoint for recorded updates; original run preserved')
    outcome=trainer.train(resume_from_checkpoint=checkpoint)
    step=trainer.state.global_step
    if step<expected:
        save(out/'interrupted.json',dict(step=step,utc=utc(),recoverable=True))
        heartbeat('checkpointed_interruption',step)
        return
    final=trainer.evaluate()
    assert any(not torch.equal(initial[name],p.detach().cpu()) for name,p in model.named_parameters() if name in initial)
    model.config.use_cache=True
    trainer.save_model(str(out/'adapter'))
    tokenizer.save_pretrained(out/'adapter')
    for row in comparisons:
        heartbeat('final_generation',step,id=row['id'])
        row['after']=generate_answer(model,tokenizer,row['prompt'],96,True)
        save(out/'before_after.json',comparisons)
    expected_answer=comparisons[0]['after']
    del initial,trainer,model
    gc.collect()
    heartbeat('reload_verification',step)
    model,tokenizer=load_adapter(out/'adapter',str(BASE),'cpu')
    actual=generate_answer(model,tokenizer,comparisons[0]['prompt'],96,True)
    assert actual==expected_answer
    assert sha(PRIOR/'adapter_model.safetensors')==prior_hash and sha(BASE/'model.safetensors')==base_hash
    save(out/'reload_verification.json',dict(matches=True,adapter_sha256=sha(out/'adapter/adapter_model.safetensors'),generation=actual))
    run.update(final_validation=final,completed_steps=step,completed_utc=utc(),training_metrics=outcome.metrics,
        adapter_weight_changes_verified=True,parent_unchanged=True,base_unchanged=True)
    save(out/'run.json',run)
    report=['# '+manifest['title']+' incremental experiment','',
        'Continued the AI and Machine Learning for Coders adapter on source-linked questions and earlier-book replay.',
        '',manifest['evaluation_note'],'','| Scope | Before loss | After loss |','|---|---:|---:|']
    for scope in scopes:
        key='eval_'+scope+'_loss'
        report.append(f'| {scope} | {run["initial_validation"][key]:.6f} | {final[key]:.6f} |')
    for row in comparisons:
        report+=['','## '+row['id']+' ('+row['scope']+')','',row['prompt'][-1]['content'],
            '','Before: '+row['before']['text'],'','After: '+row['after']['text']]
    (out/'report.md').write_text('\n'.join(report)+'\n',encoding='utf-8')
    save(out/'completed.json',dict(status='completed',steps=step,smoke=False,reload_verified=True,
        parent_tensor_identity_verified=True,adapter_weight_changes_verified=True,utc=utc(),
        final_test_used=False,exported=False))
    heartbeat('completed',step)
    print('COMPLETED '+str(out),flush=True)


if __name__=='__main__':
    main()










