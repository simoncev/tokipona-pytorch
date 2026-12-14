"""Read-only CPU diagnostic on all missing-evidence training examples."""
import argparse
import hashlib
import json
from pathlib import Path
import time


def main():
    import torch
    from peft import PeftModel
    from transformers import set_seed
    from tokipona_torch.shared.model import load_base
    from tokipona_torch.training.data import read_rows, encode
    from tokipona_torch.shared.generation import generate_answer
    from tokipona_torch.training.pilot import batch_for

    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',type=Path,default=Path('runs/smollm2-expanded-001'))
    args=parser.parse_args()
    manifest=json.loads((args.run/'run.json').read_text(encoding='utf-8'))
    config=manifest['config']
    destination=args.run/'diagnostics/training_abstention_v1.json'
    if destination.exists():
        raise ValueError('Preserve the existing diagnostic before another run')
    train_path=Path(config['train'])
    train_hash=hashlib.sha256(train_path.read_bytes()).hexdigest()
    if train_hash!=manifest['dataset_sha256']['train']:
        raise ValueError('Training data differs from the completed run')
    rows=[r for _,r in read_rows(train_path) if r['task_type']=='unanswerable']
    if len(rows)!=10 or any(r['split']!='train' for r in rows):
        raise ValueError('Expected exactly ten missing-evidence training items')
    adapter_file=args.run/'adapter/adapter_model.safetensors'
    adapter_hash=hashlib.sha256(adapter_file.read_bytes()).hexdigest()
    result=dict(run=str(args.run),mode='diagnostic only; no weight updates',device='cpu',dtype='float32',
        decoding='greedy',max_new_tokens=config['max_new_tokens'],seed=config['seed'],
        train_sha256=train_hash,adapter_sha256=adapter_hash,rubric='doc/evaluation_rubric_v1.md',
        final_test_used=False,items=[dict(id=r['id'],question=r['question'],passage=r['passage'],
            source=r['source'],reference=r['messages'][-1]['content']) for r in rows],status='in_progress')
    destination.parent.mkdir(parents=True,exist_ok=True)
    def save():
        destination.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    torch.set_num_threads(config['threads']);set_seed(config['seed'])
    started=time.perf_counter()
    model,tokenizer,_=load_base(config['model'],'cpu')
    encoded=[encode(r,tokenizer,config['max_length'],'response') for r in rows]
    assert all(encoded)
    for phase in ('base','adapter'):
        if phase=='adapter':
            model=PeftModel.from_pretrained(model,args.run/'adapter')
        model.eval()
        for row,example,item in zip(rows,encoded,result['items'],strict=True):
            with torch.inference_mode():
                nll=model(**batch_for(example)).loss.item()
            item[phase]=dict(reference_nll=nll,supervised_tokens=sum(t!=-100 for t in example['labels'][1:]),
                **generate_answer(model,tokenizer,row['messages'][:-1],config['max_new_tokens'],return_metadata=True))
            save()
            print(phase,row['id'],'reference NLL',round(nll,5),flush=True)
    for item in result['items']:
        item['identical_text']=item['base']['text']==item['adapter']['text']
    assert hashlib.sha256(adapter_file.read_bytes()).hexdigest()==adapter_hash
    result.update(status='complete',elapsed_seconds=time.perf_counter()-started,
        reference_nll={phase:sum(i[phase]['reference_nll']*i[phase]['supervised_tokens'] for i in result['items'])/
            sum(i[phase]['supervised_tokens'] for i in result['items']) for phase in ('base','adapter')})
    save()
    print('Completed:',destination,flush=True)


if __name__=='__main__':
    main()
