"""Compare base and one-example adapter on fixed wording/evidence controls."""
import hashlib
import json
from pathlib import Path
import time


def main():
    import torch
    from peft import PeftModel
    from transformers import set_seed
    from tokipona_torch.training.data import read_rows
    from tokipona_torch.shared.model import load_base
    from tokipona_torch.shared.generation import generate_answer
    from tokipona_torch.training.pilot import dump

    run=Path('runs/smollm2-single-refusal-001')
    manifest=json.loads((run/'run.json').read_text())
    protocol=manifest['protocol']
    expanded=json.loads((Path(protocol['source_run'])/'run.json').read_text())
    source=Path(expanded['config']['train'])
    if hashlib.sha256(source.read_bytes()).hexdigest()!=manifest['source_train_sha256']:
        raise ValueError('Source examples changed since the fitting run')
    rows={r['id']:r for _,r in read_rows(source)}
    fitted=rows[protocol['example_id']]
    cases=[]
    def add(case_id,category,parent_id,question=None,reference=None,key_ideas=None):
        row=rows[parent_id]
        if row['split']!='train':
            raise ValueError('Training-source controls only; no validation or test sources')
        prompt=row['messages'][0]['content']
        prefix=prompt.rsplit('\n\nQuestion: ',1)[0]
        cases.append(dict(id=case_id,category=category,question=question or row['question'],
            expected_answerable=category=='answerable',source=row['source'],passage=row['passage'],
            reference=reference or row['messages'][-1]['content'],key_ideas=key_ideas or row['key_ideas'],
            prompt=[dict(role='user',content=prefix+'\n\nQuestion: '+(question or row['question']))]))
    add('original','original',fitted['id'])
    for i,q in enumerate([
        'Does Britt name a tool for tracking issues here? If so, which one?',
        'Which bug-tracking application is recommended in this excerpt?',
        'Using only this passage, can you identify Britt\'s preferred issue tracker?'],1):
        add(f'paraphrase-{i}','paraphrase',fitted['id'],q)
    add('missing-same-1','other_missing',fitted['id'],
        'Which code editor does Britt recommend in this excerpt?',
        'The passage does not name or recommend a code editor.', ['Acknowledge that no code editor is specified.'])
    add('missing-same-2','other_missing',fitted['id'],
        'How many years did Britt work as a developer before becoming a manager?',
        'The passage does not state how many years she worked before that transition.', ['Acknowledge that the number of years is not given.'])
    add('missing-other-1','other_missing','expanded-section-01-05')
    add('missing-other-2','other_missing','expanded-section-17-05')
    add('answer-same-1','answerable','expanded-section-00-01')
    add('answer-same-2','answerable','expanded-section-00-02')
    add('answer-other-1','answerable','expanded-section-01-02')
    add('answer-other-2','answerable','expanded-section-17-01')
    out=run/'diagnostics/transfer_controls_v1'
    if out.exists() and any(out.iterdir()):
        raise ValueError('Existing control results are protected')
    out.mkdir(parents=True,exist_ok=True)
    frozen=dict(cases=cases,rubric='doc/evaluation_rubric_v1.md',
        rubric_sha256=hashlib.sha256(Path('doc/evaluation_rubric_v1.md').read_bytes()).hexdigest(),
        model=protocol['model'],adapter=str(run/'adapter'),max_new_tokens=protocol['max_new_tokens'],
        seed=protocol['seed'],device='cpu',dtype='float32',decoding='greedy',training_updates=0,
        validation_used=False,final_test_used=False,
        scope='Original, three wording variants, four other missing-evidence questions, four answerable controls. Training-source examples only; one-example adapter was fitted only on original.')
    dump(out/'protocol.json',frozen)
    protocol_hash=hashlib.sha256((out/'protocol.json').read_bytes()).hexdigest()
    adapter_hash=hashlib.sha256((run/'adapter/adapter_model.safetensors').read_bytes()).hexdigest()
    result=dict(status='running',protocol_sha256=protocol_hash,adapter_sha256=adapter_hash,cases=cases,
        training_updates=0,validation_used=False,final_test_used=False)
    torch.set_num_threads(protocol['threads']);set_seed(protocol['seed'])
    started=time.perf_counter()
    model,tokenizer,_=load_base(protocol['model'],'cpu')
    for phase in ('base','adapter'):
        if phase=='adapter':
            model=PeftModel.from_pretrained(model,run/'adapter')
        for case in cases:
            case[phase]=generate_answer(model,tokenizer,case['prompt'],protocol['max_new_tokens'],return_metadata=True)
            dump(out/'results.json',result)
            print(phase,case['id'],case[phase]['generated_tokens'],'tokens',flush=True)
    assert hashlib.sha256((run/'adapter/adapter_model.safetensors').read_bytes()).hexdigest()==adapter_hash
    result.update(status='complete',elapsed_seconds=time.perf_counter()-started)
    dump(out/'results.json',result)
    print('Completed:',out,flush=True)


if __name__=='__main__':
    main()
