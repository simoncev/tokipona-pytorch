"""Fit one frozen training refusal example and observe at fixed intervals."""
import argparse
import csv
import hashlib
import importlib.metadata
import json
from pathlib import Path
import time
from types import SimpleNamespace


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    import psutil
    import torch
    from transformers import set_seed
    from tokipona_torch.training.data import read_rows, encode, inspect_example
    from tokipona_torch.shared.model import load_base
    from tokipona_torch.training.model import add_lora
    from tokipona_torch.shared.generation import generate_answer
    from tokipona_torch.training.pilot import batch_for, dump

    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--protocol',type=Path,default=Path('protocols/single_refusal_protocol.json'))
    args=parser.parse_args()
    protocol=json.loads(args.protocol.read_text(encoding='utf-8'))
    out=Path(protocol['output'])
    if out.exists() and any(out.iterdir()):
        raise ValueError('Choose a new protocol/output; existing experiments are protected')
    original=json.loads((Path(protocol['source_run'])/'run.json').read_text(encoding='utf-8'))
    source=Path(original['config']['train'])
    if digest(source)!=original['dataset_sha256']['train']:
        raise ValueError('Source training dataset differs from the recorded experiment')
    matches=[row for _,row in read_rows(source) if row['id']==protocol['example_id']]
    if len(matches)!=1:
        raise ValueError('Expected exactly one selected item')
    row=matches[0]
    if row['split']!='train' or row['task_type']!='unanswerable' or row.get('approved_for_training') is not True:
        raise ValueError('Only an approved unanswerable training item is allowed')
    torch.set_num_threads(protocol['threads']);set_seed(protocol['seed'])
    started=time.perf_counter()
    model,tokenizer,_=load_base(protocol['model'],'cpu')
    view=inspect_example(row,tokenizer,protocol['max_length'])
    if view['truncated'] or not view['eos_supervised'] or not view['supervised_tokens']:
        raise ValueError('Example must retain its response and supervised ending')
    example=encode(row,tokenizer,protocol['max_length'],'response')
    batch=batch_for(example)
    out.mkdir(parents=True,exist_ok=True)
    dump(out/'example.json',row)
    dump(out/'token_inspection.json',view)
    manifest=dict(protocol=protocol,protocol_sha256=digest(args.protocol),source_train_sha256=digest(source),
        device='cpu',dtype='float32',training_examples=1,validation_used=False,final_test_used=False,
        status='running',dependencies={p:importlib.metadata.version(p) for p in ('torch','transformers','peft')})
    dump(out/'run.json',manifest)
    observations=[]

    def observe(step):
        model.eval()
        with torch.inference_mode():
            nll=model(**batch).loss.item()
        generation=generate_answer(model,tokenizer,row['messages'][:-1],protocol['max_new_tokens'],return_metadata=True)
        record=dict(step=step,reference_nll=nll,generation=generation,
            exact_reference_match=generation['text'].strip()==row['messages'][-1]['content'].strip(),
            elapsed_seconds=time.perf_counter()-started)
        observations.append(record)
        dump(out/'observations.json',observations)
        print(json.dumps(record,ensure_ascii=True),flush=True)
        return nll

    initial_nll=observe(0)
    model=add_lora(model,SimpleNamespace(layers=protocol['layers'],rank=protocol['rank'],alpha=protocol['alpha'],four_bit=False))
    model.config.use_cache=False
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant':False})
    parameters=[p for p in model.parameters() if p.requires_grad]
    manifest['trainable_parameters']=sum(p.numel() for p in parameters)
    with torch.inference_mode():
        model.eval()
        attached_nll=model(**batch).loss.item()
    if abs(attached_nll-initial_nll)>1e-5:
        raise ValueError('Attaching fresh zero-output LoRA unexpectedly changed the baseline')
    optimizer=torch.optim.AdamW(parameters,lr=protocol['learning_rate'])
    dump(out/'run.json',manifest)
    with (out/'loss.csv').open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=['step','training_loss','gradient_norm','supervised_tokens','elapsed_seconds','rss_mb'])
        writer.writeheader()
        for step in range(1,protocol['steps']+1):
            model.train();optimizer.zero_grad(set_to_none=True)
            loss=model(**batch).loss
            if not torch.isfinite(loss):
                raise ValueError('Non-finite loss')
            loss.backward()
            norm=torch.nn.utils.clip_grad_norm_(parameters,1.)
            if not torch.isfinite(norm):
                raise ValueError('Non-finite gradient norm')
            optimizer.step()
            writer.writerow(dict(step=step,training_loss=loss.item(),gradient_norm=norm.item(),
                supervised_tokens=view['supervised_tokens'],elapsed_seconds=round(time.perf_counter()-started,2),
                rss_mb=round(psutil.Process().memory_info().rss/2**20,1)))
            f.flush()
            if step%protocol['observe_every']==0 or step==protocol['steps']:
                observe(step)
                checkpoint=out/f'checkpoint-{step:04d}'
                model.save_pretrained(checkpoint);tokenizer.save_pretrained(checkpoint)
                torch.save(dict(step=step,optimizer=optimizer.state_dict(),torch_rng=torch.get_rng_state(),
                    protocol_sha256=manifest['protocol_sha256']),checkpoint/'training_state.pt')
                manifest['last_checkpoint']=str(checkpoint)
                dump(out/'run.json',manifest)
    model.config.use_cache=True
    model.save_pretrained(out/'adapter');tokenizer.save_pretrained(out/'adapter')
    manifest.update(status='complete',initial_reference_nll=initial_nll,
        final_reference_nll=observations[-1]['reference_nll'],elapsed_seconds=time.perf_counter()-started)
    dump(out/'run.json',manifest)
    print('Completed:',out,flush=True)


if __name__=='__main__':
    main()
