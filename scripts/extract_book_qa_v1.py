"""Extract auditable natural interview Q/A candidates without inventing answers."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re


START=re.compile(r'(?<!\w)(?:What|How|Why|Which|Who|When|Where|Do|Does|Did|Is|Are|Was|Were|Can|Could|Would|Should|Have|Has|Will|Tell|Describe|Any)\b')
PREFACE=re.compile(r"^(?:You (?:are|have|recently|spend|started|switched|went|work|seem|mentioned|talked|said|became|wrote)|You['\u2019](?:ve|re)|As (?:a|an)|In addition to|In your|Let['\u2019]s talk|That['\u2019]s (?:very|an|interesting)|Imagine|A (?:few|common))\b")
QUESTION_END=re.compile(r'\?["\u201d]?\s*$')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def normalize(text):
    return ' '.join(text.split())


def body_document(section,source_policy):
    start=next(p['pdf_page'] for p in section['pages'] if 'AN INTERVIEW' in p['text'])
    chunks=[];pages=[];cursor=0
    for page in section['pages']:
        if page['pdf_page']<start or page['pdf_page'] in source_policy['part_divider_pdf_pages'] or not page['text'].strip():
            continue
        raw=page['text']
        heading=re.search(r'^AN INTERVIEW[^\n]*\n?',raw,re.MULTILINE)
        offset=heading.end() if heading else 0
        content=raw[offset:]
        if chunks:
            chunks.append('\n');cursor+=1
        pages.append(dict(pdf_page=page['pdf_page'],start=cursor,end=cursor+len(content),raw_offset=offset,
            prepared_page_sha256=sha(raw.encode())))
        chunks.append(content);cursor+=len(content)
    return ''.join(chunks),pages


def boundaries(text,policy):
    lines=[];cursor=0
    for raw in text.splitlines(keepends=True):
        stripped=raw.strip()
        left=len(raw)-len(raw.lstrip())
        lines.append(dict(text=stripped,start=cursor+left,end=cursor+len(raw.rstrip())))
        cursor+=len(raw)
    found=[];unmatched=[];last_end=-1
    for j,line in enumerate(lines):
        if not QUESTION_END.search(line['text']):
            continue
        if re.search(r'\?["\u201d]\s*$',line['text']):
            unmatched.append(line['start']);continue
        available=[]
        for i in range(max(0,j-policy['maximum_question_lines']+1),j+1):
            match=START.search(lines[i]['text'])
            if match and lines[i]['start']+match.start()>last_end and not (match.start()>0 and lines[i]['text'][match.start()-1] in '\u201c"'):
                available.append((i,match.start()))
            elif PREFACE.match(lines[i]['text']) and lines[i]['start']>last_end:
                available.append((i,0))
        if not available:
            unmatched.append(line['start']);continue
        # The nearest interrogative start avoids swallowing earlier answer prose.
        i,inline_offset=available[-1]
        compound=False
        begin=lines[i]['start']+inline_offset
        for earlier,offset in reversed(available[:-1]):
            earlier_begin=lines[earlier]['start']+offset
            if text[earlier_begin:begin].rstrip().endswith('?'):
                i,inline_offset=earlier,offset
                begin=earlier_begin;compound=True
        expanded=bool(PREFACE.match(lines[i]['text']))
        if expanded:
            inline_offset=0
        for k in range(i-1,max(-1,i-policy['maximum_question_lines']),-1):
            if lines[k]['start']<=last_end: break
            if PREFACE.match(lines[k]['text']):
                i=k;expanded=True
        begin=lines[i]['start'] if expanded else lines[i]['start']+inline_offset
        question=normalize(text[begin:line['end']])
        if len(question.split())>policy['maximum_question_words']:
            unmatched.append(line['start']);continue
        record=dict(start=begin,end=line['end'],preface_expanded=expanded,
            mid_line=bool(inline_offset and not expanded),compound_recovered=compound)
        # Consecutive questions form one interviewer turn, not an empty answer.
        if found and not text[found[-1]['end']:record['start']].strip():
            found[-1]['end']=record['end']
            found[-1]['preface_expanded'] |= expanded
            found[-1]['mid_line'] |= record['mid_line']
            found[-1]['compound_recovered'] |= compound
        else:
            found.append(record)
        last_end=line['end']
    return found,unmatched


def spans(pages,start,end):
    result=[]
    for page in pages:
        a=max(start,page['start']);b=min(end,page['end'])
        if a<b:
            result.append(dict(pdf_page=page['pdf_page'],start_char=page['raw_offset']+a-page['start'],
                end_char=page['raw_offset']+b-page['start'],prepared_page_sha256=page['prepared_page_sha256']))
    return result


def extract(section,source_policy,policy):
    text,pages=body_document(section,source_policy)
    turns,unmatched=boundaries(text,policy)
    result=[]
    for i,question in enumerate(turns):
        answer_start=question['end'];answer_end=turns[i+1]['start'] if i+1<len(turns) else len(text)
        raw_answer=text[answer_start:answer_end]
        left=len(raw_answer)-len(raw_answer.lstrip());right=len(raw_answer.rstrip())
        answer_start+=left;answer_end=question['end']+right
        q=normalize(text[question['start']:question['end']]);answer=normalize(text[answer_start:answer_end])
        flags=[]
        if question['preface_expanded']: flags.append('question_context_expanded_review')
        if question['mid_line']: flags.append('question_begins_mid_line_review')
        if question['compound_recovered']: flags.append('compound_question_recovered_review')
        if len(q.split())<4: flags.append('short_question')
        if len(answer.split())<policy['minimum_answer_words']: flags.append('short_answer')
        if any(answer_start<=point<answer_end for point in unmatched): flags.append('unresolved_question_boundary')
        if '?' in answer: flags.append('question_inside_answer')
        if re.search(r'^\s*[\u201c"]',text[answer_start:answer_end],re.MULTILINE): flags.append('possible_pull_quote')
        if answer and not re.search(r'[.!?\u201d\u2019"\)]$',answer): flags.append('possibly_incomplete_answer')
        if i+1==len(turns): flags.append('interview_tail_review')
        identifier=f"qa-{section['section_id']}-{i+1:03d}-{sha((q+'\n'+answer).encode())[:10]}"
        result.append(dict(id=identifier,split=section['split'],contributor=section['contributor'],
            group_id=section['group_id'],section_id=section['section_id'],question=q,answer=answer,
            question_source=spans(pages,question['start'],question['end']),
            answer_source=spans(pages,answer_start,answer_end),
            offset_basis='Prepared section page text, zero-based characters, end exclusive; whitespace normalized in exported strings',
            quality_flags=flags,question_context_expanded=question['preface_expanded'],
            boundary_status='structurally_eligible' if not flags else 'needs_review',
            text_origin='Original interview text; whitespace normalization only',approved_for_training=False))
    return result,dict(section_id=section['section_id'],split=section['split'],candidates=len(result),
        unresolved_question_endings=len(unmatched))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    policy_path=Path('protocols/book_assistant_v1_qa.json')
    policy=json.loads(policy_path.read_text())
    # The signed-off policy records the original location of its sibling.
    source_policy=json.loads(policy_path.with_name(Path(policy['source_policy']).name).read_text())
    lock=json.loads(Path(policy['source_lock']).read_text())
    source=Path(source_policy['source_sections'])
    if sha(source.read_bytes())!=lock['sections_sha256']:
        raise ValueError('Prepared source sections changed since step 1')
    sections=[json.loads(line) for line in source.read_text(encoding='utf-8').splitlines()]
    rows=[];sections_audit=[]
    for section in sections:
        if section['kind']!='interview': continue
        if lock['groups'].get(section['group_id'])!=section['split']:
            raise ValueError('Contributor split changed')
        pairs,audit=extract(section,source_policy,policy)
        rows.extend(pairs);sections_audit.append(audit)
    # Raw Q/A does not set training sequence limits or silently truncate answers.
    from transformers import AutoTokenizer
    tokenizer=AutoTokenizer.from_pretrained(source_policy['tokenizer'],local_files_only=True)
    for row in rows:
        row['question_tokens']=len(tokenizer(row['question'],add_special_tokens=False)['input_ids'])
        row['answer_tokens']=len(tokenizer(row['answer'],add_special_tokens=False)['input_ids'])
        if row['answer_tokens']>512:
            row['quality_flags'].append('long_answer_requires_target_design')
            row['boundary_status']='needs_review'
    duplicate_groups={}
    for row in rows:
        key=sha((row['question'].lower()+'\n'+row['answer'].lower()).encode())
        duplicate_groups.setdefault(key,[]).append(row)
    conflicts=0
    for duplicates in duplicate_groups.values():
        if len({r['split'] for r in duplicates})>1:
            conflicts+=1
            for row in duplicates:
                row['quality_flags'].append('cross_split_exact_pair_duplicate')
                row['boundary_status']='needs_review'
    counts={split:dict(candidates=sum(r['split']==split for r in rows),
        structurally_eligible=sum(r['split']==split and not r['quality_flags'] for r in rows),
        needs_review=sum(r['split']==split and bool(r['quality_flags']) for r in rows)) for split in ('train','validation','test')}
    manifest=dict(version=policy['version'],policy_sha256=sha(policy_path.read_bytes()),
        parser_sha256=sha(Path(__file__).read_bytes()),source_lock_sha256=sha(Path(policy['source_lock']).read_bytes()),
        counts=counts,sections=sections_audit,flags=dict(Counter(flag for r in rows for flag in r['quality_flags'])),
        training_approved=0,model_training_performed=False,final_test_evaluated=False,cross_split_exact_pair_conflicts=conflicts,
        limitations=['Question boundaries are inferred from plain text, without PDF font metadata.',
                    'Structural eligibility does not imply semantic approval or correct speaker boundaries.',
                    'Original answers may be long, contain rhetorical questions or decorative pull quotes.',
                    'No chat-format examples are approved at this stage.'])
    out=args.output or Path(policy['output'])
    files={out/'qa_manifest.json':json.dumps(manifest,indent=2)+'\n'}
    for split in ('train','validation','test'):
        files[out/f'{split}.candidates.jsonl']=''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows if r['split']==split)
    for path,contents in files.items():
        if path.exists() and path.read_text(encoding='utf-8')!=contents:
            raise ValueError('Existing candidate export differs; choose a new output directory')
    out.mkdir(parents=True,exist_ok=True)
    for path,contents in files.items():
        if not path.exists(): path.write_text(contents,encoding='utf-8')
    print(json.dumps(dict(counts=counts,flags=manifest['flags'],sections=len(sections_audit)),indent=2))


if __name__=='__main__':
    main()
