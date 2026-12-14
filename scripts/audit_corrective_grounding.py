"""Compare parent/corrected model with known source passages and retention probes."""
import gc
import os
from pathlib import Path
import sys
sys.stdout.reconfigure(encoding='utf-8')
for k in ('HF_HUB_OFFLINE','TRANSFORMERS_OFFLINE','HF_HUB_DISABLE_TELEMETRY','DO_NOT_TRACK',
          'WANDB_DISABLED','VSCMD_SKIP_SENDTELEMETRY','DOTNET_CLI_TELEMETRY_OPTOUT'):
    os.environ[k] = '1'
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from train_merged_keyword_base import read, rows, save, sha, utc
OUT = ROOT/'runs/corrective-merged-v1-001'
PARENT = ROOT/'runs/merged-keyword-base-v1-001'


def main():
    assert read(OUT/'completed.json')['reload_verified']
    if (OUT/'grounding_audit.json').exists():
        raise ValueError('Audit already exists')
    train = {r['id']:r for r in rows(ROOT/'data/merged_keyword_qa_v1/train.jsonl')}
    evidence = {r['evidence_id']:r for r in rows(ROOT/'data/merged_keyword_qa_v1/evidence.jsonl')}
    probes = rows(OUT/'probes.jsonl')
    selected = [r for r in probes if r['scope'] == 'old_training_retention' or r['id'].endswith('-0')]
    facts = dict(origin='merged-d60c7ca30549cd66846c', dijkstra='merged-abc59579b4aaeaccc33b',
                 gcd='merged-a6d80c7b4820d27d8422')
    grounded = []
    for p in selected:
        source = train[facts[p['fact']] if p['fact'] else p['id']]
        pieces = [evidence[eid] for eid in source['evidence_ids']]
        text = '\n\n'.join(e.get('source_text') or e.get('text') or '' for e in pieces)
        assert text and len(text) < 30000
        grounded.append(dict(id=p['id'], scope='known_relevant_passage_supplied',
            evidence_ids=source['evidence_ids'], reference=p['reference'],
            messages=[p['messages'][0], dict(role='user', content=
                'Answer the question using only this source excerpt. If the excerpt does not establish '
                'the answer, state that it does not. Keep the answer concise.\n\n'
                'Source excerpt:\n'+text+'\n\nQuestion: '+p['messages'][-1]['content'])]))
    original = read(PARENT/'before_after.json')
    positive_ids = {'merged-eecd571800d1a56e1d44','algorithm','algorithm-program'}
    controls = [dict(id=p['id'], scope='previously_correct_closed_book_control',
                    messages=p['prompt'], reference=p.get('reference'),
                    prior_recorded_answer=p['after']['text'])
                for p in original if p['id'] in positive_ids]
    assert len(controls) == 3 and len(grounded) == 11
    save(OUT/'grounding_protocol.json', dict(utc=utc(),
        caveat='Oracle passage assignment from existing evidence IDs; not an evaluated search/retrieval system.',
        heldout_facts=False, source_sha256=sha(Path(__file__)),
        conditions=['parent','checkpoint-192'], probes=grounded+controls))
    import torch
    from peft import PeftModel
    from tokipona_torch.shared.model import load_base
    from tokipona_torch.shared.generation import generate_answer
    torch.set_num_threads(4)
    outputs = read(OUT/'grounding_audit_partial.json') if (OUT/'grounding_audit_partial.json').exists() else []
    done = {(r['model'], r['id']) for r in outputs}
    for tag, adapter in [('parent',PARENT/'adapter'),('checkpoint-192',OUT/'checkpoint-192')]:
        base, tokenizer, _ = load_base(str(ROOT/'models/SmolLM2-360M-Instruct'), 'cpu', tokenizer_source=str(adapter))
        model = PeftModel.from_pretrained(base, str(adapter))
        for p in grounded+controls:
            if (tag, p['id']) in done:
                continue
            answer = generate_answer(model, tokenizer, p['messages'], 96, return_metadata=True)
            outputs.append(dict(model=tag, **p, answer=answer))
            save(OUT/'grounding_audit_partial.json', outputs)
            print(tag+' '+p['id']+': '+answer['text'], flush=True)
        del model, base
        gc.collect()
    save(OUT/'grounding_audit.json', dict(completed_utc=utc(), results=outputs,
        caveat='Known relevant passages supplied by evidence ID; not end-to-end retrieval accuracy.'))
    lines = ['# Source-assisted answers and additional retention checks', '',
        'Passages were assigned using dataset evidence IDs. This tests use of a relevant passage, '
        'not search quality, unseen facts, or deployed RAG.', '']
    for p in grounded+controls:
        lines += [f"## {p['id']} ({p['scope']})", '', f"Reference: {p['reference']}", '']
        for r in outputs:
            if r['id'] == p['id']:
                lines += [f"{r['model']}: {r['answer']['text']}", '']
    (OUT/'grounding_report.md').write_text('\n'.join(lines), encoding='utf-8')


if __name__ == '__main__':
    main()
