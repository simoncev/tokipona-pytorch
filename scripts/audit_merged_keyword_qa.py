"""Independent audit of saved merged Q&A artifacts; no training or model loading."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/'data/merged_keyword_qa_v1'


def read(path):
    return [json.loads(s) for s in path.read_text(encoding='utf-8-sig').splitlines() if s.strip()]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(text):
    text=re.sub(r'^In .*?: (?=(What|Why|How|When|Where|Which|Who)\b)', '', text)
    return re.sub(r'\s+', ' ',unicodedata.normalize('NFKC',text)).strip().casefold()


def main():
    manifest=json.loads((DATA/'manifest.json').read_text(encoding='utf-8'))
    for name,value in manifest['input_sha256'].items():
        assert sha(ROOT/name)==value, 'Changed input: '+name
    for name,value in manifest['output_sha256'].items():
        assert sha(DATA/name)==value, 'Changed output: '+name
    rows=read(DATA/'all_qa.jsonl')
    split_rows={s:read(DATA/(s+'.jsonl')) for s in ('train','validation','test','legacy_validation')}
    assert sorted(r['id'] for r in rows)==sorted(r['id'] for values in split_rows.values() for r in values)
    assert len({r['id'] for r in rows})==len(rows)
    groups=defaultdict(set)
    questions=defaultdict(set)
    answers=defaultdict(set)
    pairs=set()
    sources={e['evidence_id']:e for e in read(DATA/'evidence.jsonl')}
    pages=defaultdict(set)
    interviews=defaultdict(set)
    for row in rows:
        split=row['split']
        assert [m['role'] for m in row['messages']]==['system','user','assistant']
        q,a=row['messages'][1]['content'],row['messages'][2]['content']
        assert q.endswith('?') and '\ufffd' not in q+a
        assert row['messages'][0]['content']==manifest['system']
        assert row['approved_for_training']==(split=='train')
        assert row['usage']==('training' if split=='train' else 'evaluation_only')
        assert row['total_tokens']<=1024 and row['supervised_tokens']>0
        pair=(canonical(q),canonical(a))
        assert (q.casefold(),a.casefold()) not in pairs
        pairs.add((q.casefold(),a.casefold()))
        groups[row['concept_group']].add(split)
        questions[canonical(q)].add(split)
        answers[canonical(q)].add(canonical(a))
        for source_id in row['evidence_ids']:
            p=sources[source_id]
            text=p.get('source_text',p.get('text',''))
            anchor=p.get('evidence_anchor',p.get('supporting_substring',''))
            assert canonical(anchor) in canonical(text)
            if p.get('pdf_page'):
                pages[(p['book_key'],p['pdf_page'])].add(split)
            if p['book_key']=='living':
                interviews[p['contributor']].add(split)
                assert canonical(p['contributor']) in canonical(a)
    assert all(len(v)==1 for v in groups.values())
    assert all(len(v)==1 for v in questions.values())
    assert all(len(v)==1 for v in answers.values())
    assert all(len(v)==1 for v in pages.values())
    assert all(len(v)==1 for v in interviews.values())
    for book in manifest['by_book']:
        train=[r for r in split_rows['train'] if r['book_key']==book]
        assert abs(sum(r['sampling_weight'] for r in train)-1/8)<1e-10
        for split in ('validation','test'):
            assert len({r['concept_group'] for r in split_rows[split] if r['book_key']==book})>=3
    protected=read(DATA/'legacy_wording_and_interviews.jsonl')
    train_questions={canonical(r['messages'][1]['content']) for r in split_rows['train']}
    overlaps=[r['original']['id'] for r in protected if canonical(r['original']['messages'][1]['content']) in train_questions]
    assert not overlaps,overlaps
    # Flag very similar cross-split question wording for review. Do not infer
    # semantic non-overlap from a zero count here.
    unique={canonical(r['messages'][1]['content']):r for r in rows}
    stop=set('what why how when where which who is are does do the a an of to in and for can as be by with'.split())
    tokens={q:set(re.findall(r'[a-z0-9]+',q))-stop for q in unique}
    inverted=defaultdict(set)
    flags=[]
    for q,row in unique.items():
        words=tokens[q]
        if len(words)<5: continue
        candidates=set().union(*(inverted[w] for w in words))
        for prior in candidates:
            other=unique[prior]
            if row['split']==other['split']: continue
            if row['book_key']=='living' or other['book_key']=='living': continue
            similarity=len(words&tokens[prior])/len(words|tokens[prior])
            if similarity>=0.85:
                flags.append(dict(a=row['id'],b=other['id'],similarity=similarity,question_a=q,question_b=prior))
        for word in words: inverted[word].add(q)
    report=dict(status='passed' if not flags else 'requires_near_overlap_review',
        checked_utc=datetime.now(timezone.utc).isoformat(),manifest_sha256=sha(DATA/'manifest.json'),
        examples=len(rows),split_counts={s:len(v) for s,v in split_rows.items()},
        hashes_verified=len(manifest['input_sha256'])+len(manifest['output_sha256']),
        concept_groups_disjoint=True,bare_questions_disjoint=True,source_pages_disjoint=True,
        interviews_disjoint=True,book_weights_equal=True,original_withheld_prompts_not_in_train=True,
        near_overlap_flags=flags,note='Independent saved-artifact integrity audit, not factual-accuracy certification. Semantic overlap beyond the grouping rules can remain.')
    out=ROOT/'runs/dataset-audits/merged-keyword-qa-v1.json'
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2))


if __name__=='__main__': main()
