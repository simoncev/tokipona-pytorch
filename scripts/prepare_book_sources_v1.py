"""Freeze traceable, token-budgeted interview passages for the book assistant."""
import bisect
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re


def sha(data):
    return hashlib.sha256(data).hexdigest()


def json_text(value):
    return json.dumps(value,ensure_ascii=False,indent=2)+'\n'


def jsonl(rows):
    return ''.join(json.dumps(row,ensure_ascii=False)+'\n' for row in rows)


def normalized_body(text):
    text=re.sub(r'^AN INTERVIEW[^\n]*\n?', '', text, count=1, flags=re.MULTILINE)
    return ' '.join(text.split())


def windows(text, tokenizer, maximum, minimum):
    tokens=tokenizer(text,add_special_tokens=False,return_offsets_mapping=True)
    offsets=tokens['offset_mapping']
    ends=[end for _,end in offsets]
    sentence_ends=[m.end() for m in re.finditer(r'''[.!?]["'\u201d\u2019)]?(?=\s|$)''',text)]
    i=0
    while i<len(offsets):
        limit=min(i+maximum,len(offsets))
        j=limit
        if limit<len(offsets):
            candidates=[e for e in sentence_ends if offsets[min(i+minimum-1,limit-1)][1]<=e<=offsets[limit-1][1]]
            if candidates:
                j=bisect.bisect_right(ends,candidates[-1])
            else:
                while j>i+1 and offsets[j-1][1]<len(text) and not text[offsets[j-1][1]].isspace():
                    j-=1
        # Re-tokenizing without leading whitespace can change the first token.
        while True:
            start,end=offsets[i][0],offsets[j-1][1]
            piece=text[start:end]
            left=len(piece)-len(piece.lstrip())
            right=len(piece.rstrip())
            start+=left;end=offsets[i][0]+right
            content=text[start:end]
            count=len(tokenizer(content,add_special_tokens=False)['input_ids'])
            if count<=maximum or j==i+1:
                break
            j-=1
        if count>maximum or j<=i:
            raise ValueError('Could not make progress within source token budget')
        yield start,end,content,count
        i=j


def main():
    from transformers import AutoTokenizer
    policy_path=Path('book_sources/book_assistant_v1.json')
    policy=json.loads(policy_path.read_text(encoding='utf-8'))
    source=Path(policy['source_sections'])
    manifest_path=Path(policy['source_manifest'])
    manifest=json.loads(manifest_path.read_text(encoding='utf-8'))
    raw_path=Path(policy['raw_pages'])
    if sha(raw_path.read_bytes())!=manifest['pages_sha256']:
        raise ValueError('Raw page records changed since the extraction manifest')
    sections=[json.loads(line) for line in source.read_text(encoding='utf-8').splitlines()]
    tokenizer=AutoTokenizer.from_pretrained(policy['tokenizer'],local_files_only=True,use_fast=True)
    passages=[];issues=[];exclusions=[];body_page_count=0;groups={}
    for section in sections:
        if section['kind']!='interview':
            exclusions.append(dict(section_id=section['section_id'],reason='Further Reading contributor attribution pending'))
            continue
        split=section['split'];group=section['group_id']
        if manifest['groups'].get(group)!=split or group in groups:
            raise ValueError('Source grouping changed or contributor group is duplicated')
        groups[group]=split
        start_page=next((p['pdf_page'] for p in section['pages'] if 'AN INTERVIEW' in p['text']),None)
        if start_page is None:
            raise ValueError('Interview body marker missing; review before preparing')
        spans=[];parts=[];cursor=0
        for page in section['pages']:
            number=page['pdf_page']
            if number<start_page:
                continue
            if number in policy['part_divider_pdf_pages']:
                exclusions.append(dict(section_id=section['section_id'],pdf_page=number,reason='Part divider'))
                continue
            text=normalized_body(page['text'])
            if not text:
                issues.append(dict(section_id=section['section_id'],pdf_page=number,kind='no_text_returned',
                    action='Visual review needed; do not assume blank or OCR-complete'))
                continue
            body_page_count+=1
            if parts:
                parts.append('\n\n');cursor+=2
            spans.append(dict(pdf_page=number,start=cursor,end=cursor+len(text),page_text=text))
            parts.append(text);cursor+=len(text)
        text=''.join(parts)
        for index,(start,end,content,count) in enumerate(windows(text,tokenizer,policy['max_source_tokens'],policy['preferred_min_tokens'])):
            evidence=[]
            for page in spans:
                a=max(start,page['start']);b=min(end,page['end'])
                if a<b:
                    evidence.append(dict(pdf_page=page['pdf_page'],start_char=a-page['start'],end_char=b-page['start'],
                        normalized_page_sha256=sha(page['page_text'].encode())))
            if not evidence:
                raise ValueError('Passage has no source provenance')
            passage_id=f"lbtc-{section['section_id']}-{index:03d}-{sha(content.encode())[:10]}"
            flags=[]
            if len(content.split())<policy['minimum_words']:
                flags.append('short_fragment')
            if '\ufffd' in content or any(c in content for c in ('\ufffe','\uffff','\u00ad')):
                flags.append('suspicious_extraction_character')
            passages.append(dict(id=passage_id,document_id=section['document_id'],section_id=section['section_id'],
                contributor=section['contributor'],group_id=group,split=split,text=content,source_tokens=count,
                text_sha256=sha(content.encode()),source_spans=evidence,
                offset_basis='Normalized interview body page text, zero-based characters, end exclusive',
                quality_flags=flags,instruction_ready=False))
    if Counter(groups.values())!=Counter(train=33,validation=4,test=4):
        raise ValueError('Expected original 33/4/4 interview assignment')
    # Exact duplicates and highly similar text across splits must not become examples.
    exact=defaultdict(list)
    for row in passages:
        exact[row['text_sha256']].append(row)
    conflicts=[]
    for duplicate_rows in exact.values():
        if len({r['split'] for r in duplicate_rows})>1:
            for r in duplicate_rows:
                r['quality_flags'].append('cross_split_exact_duplicate')
            conflicts.append(dict(kind='exact',ids=[r['id'] for r in duplicate_rows]))
    shingles=[]
    for row in passages:
        words=re.findall(r'\w+',row['text'].lower())
        shingles.append({tuple(words[i:i+5]) for i in range(len(words)-4)} if len(words)>=40 else set())
    for i,a in enumerate(passages):
        sa=shingles[i]
        if not sa: continue
        for j in range(i+1,len(passages)):
            b=passages[j];sb=shingles[j]
            if a['split']==b['split'] or not sb or min(len(sa),len(sb))/max(len(sa),len(sb))<policy['near_duplicate_jaccard']:
                continue
            similarity=len(sa&sb)/len(sa|sb)
            if similarity>=policy['near_duplicate_jaccard']:
                for row in (a,b):
                    if 'cross_split_near_duplicate' not in row['quality_flags']:
                        row['quality_flags'].append('cross_split_near_duplicate')
                conflicts.append(dict(kind='near',ids=[a['id'],b['id']],jaccard=similarity))
    counts={split:dict(interviews=sum(value==split for value in groups.values()),
        candidates=sum(r['split']==split for r in passages),
        eligible_sources=sum(r['split']==split and not r['quality_flags'] for r in passages),
        quarantined=sum(r['split']==split and bool(r['quality_flags']) for r in passages)) for split in ('train','validation','test')}
    lock=dict(version=policy['version'],policy_sha256=sha(policy_path.read_bytes()),sections_sha256=sha(source.read_bytes()),
        raw_pages_sha256=sha(raw_path.read_bytes()),source_manifest_sha256=sha(manifest_path.read_bytes()),
        tokenizer_sha256=sha(tokenizer.backend_tokenizer.to_str().encode()),groups=groups,counts=counts,
        selected_body_text_pages=body_page_count,excluded_sections=sum(s['kind']!='interview' for s in sections),
        no_text_body_pages=len(issues),duplicate_conflicts=len(conflicts),model_training_performed=False,
        instruction_examples_created=0,limitations=['Source passages only; not reviewed dialogue pairs or approved training targets.',
            'Sentence boundaries are heuristic; passages may contain partial turns or questions.',
            'No-text pages are not OCR/visually verified.',
            'Exact/near duplicate checks do not detect all semantic overlap.',
            'Test sources prepared mechanically; no model generation or scoring.'])
    output=Path(policy['output'])
    files={output/'source_manifest.json':json_text(lock),output/'quality_review.json':json_text(dict(no_text_pages=issues,excluded=exclusions,duplicate_conflicts=conflicts)),
        output/'quarantine.jsonl':jsonl([r for r in passages if r['quality_flags']])}
    for split in ('train','validation','test'):
        files[output/f'{split}.passages.jsonl']=jsonl([r for r in passages if r['split']==split and not r['quality_flags']])
    for path,contents in files.items():
        if path.exists() and path.read_text(encoding='utf-8')!=contents:
            raise ValueError(f'{path}: frozen output differs; use a new version')
    output.mkdir(parents=True,exist_ok=True)
    for path,contents in files.items():
        if not path.exists():
            path.write_text(contents,encoding='utf-8')
    print(json_text(lock))


if __name__=='__main__':
    main()
