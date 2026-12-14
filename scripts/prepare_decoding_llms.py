"""Prepare the chapter-split extended dataset for Decoding Large Language Models."""
from pathlib import Path
import json
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.train_merged_keyword_base import read, rows, save, sha
import re,xml.etree.ElementTree as ET
from zipfile import ZipFile

def sections(source):
    result = {}
    with ZipFile(source) as z:
        for ch in range(1,16):
            href=f'OEBPS/B21242_{ch:02}.xhtml'
            doc=ET.fromstring(z.read(href))
            current=None
            n=0
            for e in doc.iter():
                kind=e.tag.split('}')[-1]
                if kind not in ('h1','h2','h3','h4','p','li'): continue
                value=' '.join(' '.join(e.itertext()).split())
                if kind.startswith('h'):
                    n+=1
                    current=dict(chapter=ch,href=href,fragment=e.get('id') or next((x.get('id') for x in e.iter() if x.get('id')), ''),title=value,paragraphs=[])
                    result[f'{ch}.{n}']=current
                elif current and value:
                    current['paragraphs'].append(value)
    return result

VALIDATION = {8,12}
TEST = {10,14}
TOPICS = Path(__file__).with_name('decoding_llms_topics.txt')


def main():
    source = ROOT/'book_sources/Decoding Large Language Models.epub'
    title = 'Decoding Large Language Models'
    index = sections(source)
    save(ROOT/'runs/decoding-llms-sections.json',index)
    prior = ROOT/'data/think_algorithms_sft_v1'
    old = read(prior/'manifest.json')
    sets = {name: [] for name in ('train_new','validation_held_cards','validation_paraphrases','validation_seen','test')}
    all_cards = TOPICS.read_text(encoding='utf-8-sig').splitlines()
    used = set()
    def terms(text):
        return set(re.findall('[a-z]{4,}',text.casefold())) - {'that','what','with','this','from','does','which','their','they','when','have'}
    for line in all_cards:
        key, question, answer = line.split('|')
        section = index[key]
        ch = section['chapter']
        assert key not in used and question.endswith('?') and answer.strip()
        used.add(key)
        heading = section['title']
        href = section['href'] + ('#'+section['fragment'] if section['fragment'] else '')
        targets = terms(question+' '+answer)
        paragraphs = [p for p in section['paragraphs'] if len(p)>35]
        passage = max(paragraphs,key=lambda p:len(terms(p[:450]) & targets))
        anchor = passage[:450]
        prompts = [
            f'In {title}, {question[0].lower()}{question[1:]}',
            question,
            f'In chapter {ch}, under "{heading}", {question[0].lower()}{question[1:]}',
            f'What does Irena Cronin explain in the section "{heading}" of chapter {ch} of {title}?']
        for variant,prompt in enumerate(prompts):
            if ch in TEST:
                scope='test'
            elif ch in VALIDATION:
                scope='validation_held_cards'
            else:
                scope='validation_paraphrases' if variant==3 else 'train_new'
            messages=[dict(role=role,content=value) for role,value in zip(('system','user','assistant'),(old['system'],prompt,answer))]
            group=f'decoding-llms-{key}'
            row=dict(id=f'{group}-{variant}',group_id=group,book_key='decoding-llms',chapter_number=ch,
                     section_id=key,section_title=heading,epub_href=href,evidence_anchor=anchor,
                     approved_for_training=scope=='train_new',split='train' if scope=='train_new' else 'test' if scope=='test' else 'validation',messages=messages)
            sets[scope].append(row)
            if scope=='train_new' and variant==0:
                sets['validation_seen'].append(dict(row,split='validation',approved_for_training=False))
    previous=prior/'training.jsonl'
    selected=[r for r in rows(previous) if r['book_key']!='think-algorithms' or r['id'].endswith('-0')]
    sets['training']=sets['train_new']+selected
    sets['validation_retention']=rows(prior/'validation_retention.jsonl')
    held=prior/'validation_held_cards.jsonl'
    sets['validation_retention'].extend([r for r in rows(held) if r['id'].endswith('-0')][:2])
    out=ROOT/'data/decoding_llms_sft_v1'
    assert len({r['book_key'] for r in selected})==29
    assert not TEST & VALIDATION
    for scope,expected in [('train_new',set(range(1,16))-VALIDATION-TEST),('test',TEST),('validation_held_cards',VALIDATION)]:
        assert {r['chapter_number'] for r in sets[scope]}==expected
    assert len({r['id'] for r in sets['training']})==len(sets['training'])
    assert {r['group_id'] for r in sets['train_new']}=={r['group_id'] for r in sets['validation_paraphrases']}
    def prompts(items):
        return [r['messages'][-2]['content'].casefold().strip() for r in items]
    all_new = sets['test'] + sets['train_new'] + sets['validation_held_cards'] + sets['validation_paraphrases']
    assert len(set(prompts(all_new))) == len(all_new)
    assert not set(prompts(sets['training'])) & set(prompts(sets['validation_held_cards'] + sets['validation_paraphrases'] + sets['validation_retention'] + sets['test']))
    out.mkdir(exist_ok=True)
    outputs = {}
    for name, items in sets.items():
        path = out/(name+'.jsonl')
        payload = ''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in items).encode()
        if path.exists() and path.read_bytes()!=payload:
            raise ValueError(f'Existing dataset differs: {path}')
        path.write_bytes(payload)
        outputs[path.name] = sha(path)
    inputs = [held,TOPICS,Path(__file__).resolve(),source,previous,prior/'manifest.json',prior/'validation_retention.jsonl']
    manifest = dict(title=title,chapter_count=15,topic_count=len(all_cards),
                    validation_chapters=sorted(VALIDATION),test_chapters=sorted(TEST),test_examples=len(sets['test']),system=old['system'],learning_rate=2e-5,expected_steps=2*len(sets['training']),
                    new_train_examples=len(sets['train_new']),replay_examples=len(selected),output_sha256=outputs,
                    input_sha256={str(p.relative_to(ROOT)):sha(p) for p in inputs},
                    evaluation_note='Held-out chapters, reserved wordings, seen examples and earlier-book retention are evaluated separately. Lower loss does not establish factual accuracy.')
    save(out/'manifest.json',manifest)
    lines = ['# '+title, 'Irena Cronin  /  Expanded question set',
             f'{len(all_cards)} topics across {15} chapters. References use EPUB paths.',
             'Each training topic has one reserved wording. All questions on the held chapters are reserved.']
    for scope in ('train_new','validation_paraphrases','validation_held_cards'):
        lines.append('## '+scope.replace('_',' ').title())
        last = None
        for r in sets[scope]:
            _, q, ans = r['messages']
            if last != r['section_id']:
                last = r['section_id']
                lines.append(f"### Chapter {r['chapter_number']} / {r['section_title']} ({r['epub_href']})")
                lines.append('Source excerpt: ' + r['evidence_anchor'])
                lines.append(ans['content'])
            lines.append('- '+q['content'])
    (out/'questions.md').write_text('\n\n'.join(lines),encoding='utf8')
    print({k:len(v) for k,v in sets.items()})

if __name__ == '__main__':
    main()

