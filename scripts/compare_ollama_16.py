"""Run the frozen 16-case local comparison, saving original responses incrementally."""
import json
from pathlib import Path
import time
from urllib.request import Request,urlopen

from scripts.train_book_assistant_v1 import sha
from tokipona_torch.training.pilot import dump

OUT=Path('runs/base-vs-book-16-001')
PROTOCOL=Path('protocols/comparison_16_protocol.json')


def api(endpoint,body=None):
    request=Request('http://localhost:11434/api/'+endpoint,
                    data=None if body is None else json.dumps(body).encode(),
                    headers={'Content-Type':'application/json'})
    with urlopen(request,timeout=300) as response:return json.load(response)


def main():
    protocol=json.loads(PROTOCOL.read_text(encoding='utf8'))
    if len(protocol['cases'])!=16 or len({c['id'] for c in protocol['cases']})!=16:
        raise ValueError('Expected sixteen unique fixed cases')
    models=protocol['models']
    configs={m:api('show',{'model':m}) for m in models}
    a,b=(configs[m] for m in models)
    checks=dict(template=a['template']==b['template'],system=a['system']==b['system'],
                parameters=sorted(a['parameters'].splitlines())==sorted(b['parameters'].splitlines()),
                quantization=a['details']['quantization_level']==b['details']['quantization_level']=='Q8_0')
    if not all(checks.values()): raise ValueError('Model settings differ')
    sources={}
    input_hashes={}
    for split in ('train','validation'):
        path=Path(f'data/book_assistant_v1/chat_v1/{split}.jsonl')
        input_hashes[str(path)]=sha(path)
        for row in map(json.loads,path.read_text(encoding='utf8').splitlines()):
            if row['split']!=split: raise ValueError('Unexpected source split')
            sources[row['id']]=row
    tags=api('tags')['models']
    digests={m:next(r['digest'] for r in tags if r['name']==m+':latest') for m in models}
    cases=[]
    for c in protocol['cases']:
        row=dict(c)
        row['messages']=[dict(role='system',content=a['system'])]
        if c.get('source_id'):
            source=sources[c['source_id']]
            if source['split']!=c['source_split']: raise ValueError('Prompt/source split mismatch')
            pages=sorted({s['pdf_page'] for s in source['excerpt_source']})
            user=(f'Living by the Code; interview with {source["contributor"]}; PDF pages {pages}.\n'
                  f'Interview excerpt:\n{source["excerpt"]}\n\nQuestion: {c["question"]}')
            row['source']=dict(id=source['id'],contributor=source['contributor'],split=source['split'],
                excerpt=source['excerpt'],spans=source['excerpt_source'])
        else:user=c['question']
        row['messages'].append(dict(role='user',content=user))
        cases.append(row)
    frozen=dict(protocol=protocol,protocol_sha256=sha(PROTOCOL),input_sha256=input_hashes,
                model_digests=digests,settings_checks=checks,cases=cases,final_test_used=False)
    OUT.mkdir(parents=True,exist_ok=True)
    lock=OUT/'prompts.json'
    if lock.exists():
        if json.loads(lock.read_text(encoding='utf8'))!=frozen:
            raise ValueError('Frozen prompts, sources, or models changed; version the comparison')
    else:dump(lock,frozen)
    results_path=OUT/'results.json'
    results=json.loads(results_path.read_text(encoding='utf8')) if results_path.exists() else []
    for i,case in enumerate(cases):
        # Alternate which model runs first; retain measured load time separately.
        order=models if i%2==0 else list(reversed(models))
        for model in order:
            if any(r['id']==case['id'] and r['model']==model for r in results): continue
            start=time.perf_counter()
            response=api('chat',dict(model=model,messages=case['messages'],stream=False,
                                  options=protocol['options'],keep_alive='5m'))
            if not response.get('done') or not response.get('message',{}).get('content','').strip():
                raise ValueError('Incomplete or empty model response')
            results.append(dict(id=case['id'],model=model,category=case['category'],
                elapsed_seconds=time.perf_counter()-start,response=response))
            dump(results_path,results)
            print(f'{case["id"]} {model}: {response.get("eval_count")} tokens; {response.get("done_reason")}',flush=True)
    if len(results)!=32: raise ValueError('Expected exactly thirty-two model responses')
    loaded=api('ps')['models']
    selected=[r for r in loaded if r['name'].split(':')[0] in models]
    if not selected or any(r.get('size_vram',0)!=0 for r in selected):
        raise ValueError('Cannot verify CPU-only inference')
    dump(OUT/'completed.json',dict(responses=len(results),cases=len(cases),cpu_verified=True,
                                  results_sha256=sha(results_path),prompts_sha256=sha(lock),final_test_used=False))
    print('Comparison generation completed; assistant review and report remain separate.',flush=True)


if __name__=='__main__':main()
