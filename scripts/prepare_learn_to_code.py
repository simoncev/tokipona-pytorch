"""Freeze source-linked keyword Q&A and earlier-book replay for a new stage."""
import hashlib
import json
import os
from pathlib import Path
import random
import re
import sys
for k in ('HF_HUB_OFFLINE','TRANSFORMERS_OFFLINE','HF_HUB_DISABLE_TELEMETRY','DO_NOT_TRACK',
          'WANDB_DISABLED','VSCMD_SKIP_SENDTELEMETRY','DOTNET_CLI_TELEMETRY_OPTOUT'):
    os.environ[k]='1'
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.learn_to_code_seeds import CARDS,TITLE,AUTHOR
from scripts.train_merged_keyword_base import read,rows,sha,save
OUT=ROOT/'data/learn_to_code_sft_v1'
SOURCE=ROOT/'data/new_book_20261212/source'


def normalize(s):
    return ' '.join(re.sub(r'(\w)-\s*\n\s*(\w)',r'\1\2',s).lower().split())


def main():
    pages={r['pdf_page']:r for r in rows(SOURCE/'pages.jsonl')}
    original=read(SOURCE/'manifest.json')
    assert sha(ROOT/original['source_file'])==original['source_sha256']
    assert sha(SOURCE/'pages.jsonl')==original['pages_sha256']
    system=read(ROOT/'data/merged_keyword_qa_v1/manifest.json')['system']
    assert len(CARDS)==40
    questions=[]
    for i,(key,page,anchor,answer,forms) in enumerate(CARDS):
        source=pages[page]
        assert hashlib.sha256(source['text'].encode()).hexdigest()==source['text_sha256']
        if normalize(anchor) not in normalize(source['text']):
            raise ValueError(f'Missing evidence anchor: {key}, page {page}, {anchor}')
        assert len(forms)==6 and all(q.endswith('?') for q in forms)
        held=i%4==3
        for variant,question in enumerate(forms):
            scope='new_book_held_out_cards' if held else 'reserved_wording_of_taught_card' if variant==5 else 'new_training'
            training=scope=='new_training'
            prompt=('In '+TITLE+': '+question) if variant%2==0 else question
            extra=[299] if key=='constant-time' else []
            questions.append(dict(id=f'learn-code-{key}-{variant}',fact_id=key,group_id=f'learn-code-page-{page}',
                chapter=i//4+1,book_key='learn-code',split='train' if training else 'validation',
                usage='training' if training else 'validation_only',approved_for_training=training,
                approved_for_evaluation=not training,evaluation_scope=scope,variant=variant,
                keyword=question.split()[0].upper(),review='Assistant source review; no independent human review.',
                messages=[dict(role='system',content=system),dict(role='user',content=prompt),dict(role='assistant',content=answer)],
                provenance=dict(book=TITLE,author=AUTHOR,pdf_page=page,printed_page=page-30,
                    supporting_pdf_pages=[page]+extra,source_sha256=original['source_sha256'],
                    page_text_sha256=source['text_sha256'],evidence_anchor=anchor,
                    source_text='\n\n'.join(pages[n]['text'] for n in [page]+extra))))
    new=[r for r in questions if r['split']=='train']
    held=[r for r in questions if r['evaluation_scope']=='new_book_held_out_cards']
    paraphrases=[r for r in questions if r['evaluation_scope']=='reserved_wording_of_taught_card']
    assert (len(new),len(held),len(paraphrases))==(150,60,30)
    assert not {r['group_id'] for r in new}&{r['group_id'] for r in held}
    assert len({r['messages'][1]['content'] for r in questions})==240
    old=rows(ROOT/'data/merged_keyword_qa_v1/train.jsonl')
    byid={r['id']:r for r in old}
    rng=random.Random(20261212)
    replay=[]
    retention=[]
    for book in sorted({r['book_key'] for r in old}):
        pool=[r for r in old if r['book_key']==book]
        rng.shuffle(pool)
        selected=pool[:20]
        for row in selected:
            item=dict(row)
            item.update(id='learn-code-replay-'+row['id'],evaluation_scope='old_training_replay')
            replay.append(item)
        groups={r['concept_group'] for r in selected}
        candidates=[r for r in pool[20:] if r['concept_group'] not in groups]
        seen=set()
        for row in candidates:
            if row['concept_group'] in seen:
                continue
            seen.add(row['concept_group'])
            item=dict(row)
            item.update(approved_for_training=False,approved_for_evaluation=True,split='validation',
                usage='validation_only',evaluation_scope='prior_training_retention')
            retention.append(item)
            if len(seen)==4:
                break
    corrections=rows(ROOT/'runs/corrective-merged-v1-001/corrections.jsonl')
    for row in corrections:
        source=byid[row['original_id']]
        replay.append(dict(id='learn-code-replay-'+row['id'],book_key=source['book_key'],
            fact_id=source['source_concept'],group_id=source['concept_group'],split='train',usage='training',
            approved_for_training=True,approved_for_evaluation=False,
            evaluation_scope='prior_corrective_training_replay',messages=row['messages'],
            evidence_ids=row['evidence_ids'],original_id=row['original_id']))
    # Keep retention losses out of this stage's replay concept groups.
    replay_groups={r.get('concept_group',r.get('group_id')) for r in replay}
    retention=[r for r in retention if r['concept_group'] not in replay_groups]
    assert len(replay)==169
    seen=[r for r in new if r['variant']==0][::3]
    from transformers import AutoTokenizer
    from tokipona_torch.data import inspect_example
    tokenizer=AutoTokenizer.from_pretrained(str(ROOT/'models/SmolLM2-360M-Instruct'),local_files_only=True)
    inspections=[]
    for row in questions+replay+retention:
        audit=inspect_example(row,tokenizer,512)
        if audit['truncated'] or not audit['eos_supervised']:
            raise ValueError('Truncated/unsupervised answer: '+row['id'])
        inspections.append(dict(id=row['id'],total_tokens=audit['original_tokens'],
            supervised_tokens=audit['supervised_tokens'],eos_supervised=True))
    outputs={'questions.jsonl':questions,'train_new.jsonl':new,'replay.jsonl':replay,
        'training.jsonl':new+replay,'validation_held_cards.jsonl':held,
        'validation_paraphrases.jsonl':paraphrases,'validation_seen.jsonl':seen,
        'validation_retention.jsonl':retention}
    blobs={name:''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in values).encode() for name,values in outputs.items()}
    blobs['label_audit.json']=(json.dumps(inspections,indent=2)+'\n').encode()
    inputs=[Path(__file__),ROOT/'scripts/learn_to_code_seeds.py',SOURCE/'manifest.json',SOURCE/'pages.jsonl',
        ROOT/original['source_file'],ROOT/'data/merged_keyword_qa_v1/train.jsonl',
        ROOT/'runs/corrective-merged-v1-001/corrections.jsonl']
    manifest=dict(title=TITLE,author=AUTHOR,system=system,questions=240,fact_cards=40,
        new_train_examples=len(new),replay_examples=len(replay),training_examples=len(new+replay),
        held_card_examples=len(held),reserved_wording_examples=len(paraphrases),retention_examples=len(retention),
        epochs=2,expected_steps=2*len(new+replay),learning_rate=2e-5,
        prior_adapter='runs/corrective-merged-v1-001/checkpoint-192',
        input_sha256={str(p.relative_to(ROOT)):sha(p) for p in inputs},
        output_sha256={name:hashlib.sha256(data).hexdigest() for name,data in blobs.items()},
        final_test_used=False,review='Assistant review of prose and code descriptions; no independent human semantic review.',
        evaluation_note='Held cards use separate pages in this new stage; generic concepts may already occur in prior books. '
            'Reserved wordings test taught-card recall, not unseen facts. Retention is prior training knowledge. '
            'Two epochs, fresh optimizer, old and recent correction replay. Lower loss does not establish factual accuracy.')
    blobs['manifest.json']=(json.dumps(manifest,indent=2)+'\n').encode()
    OUT.mkdir(parents=True,exist_ok=True)
    for name,data in blobs.items():
        if (OUT/name).exists() and (OUT/name).read_bytes()!=data:
            raise ValueError('Existing dataset preserved: '+name)
        (OUT/name).write_bytes(data)
    print(json.dumps(manifest,indent=2))


if __name__=='__main__':
    main()
