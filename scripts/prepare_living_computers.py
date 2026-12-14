"""Prepare page-checked keyword questions for Living Computers: Replicators, Information Processing, and the Evolution of Life incremental run."""
from bisect import bisect_right
from pathlib import Path
import json

import sys
import pymupdf
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.train_merged_keyword_base import read, rows, sha, save

# Physical pages from the PDF bookmarks.
STARTS = [20,46,70,102,126,150,186,220,252]
HELD = {24,36,51,77,104,140,154,176,195,205,234,246,253}

TOPICS = Path(__file__).with_name('living_computers_topics.txt').resolve()


def main():
    source = ROOT / "book_sources" / 'Living_Computers_Replicators,_Information_Processing,_and_the_Evolution.pdf'
    pdf = PdfReader(source)
    with pymupdf.open(source) as document:
        assert [page for level, _, page in document.get_toc()
                if level == 1 and 20 <= page < 258] == STARTS
    title = "Living Computers: Replicators, Information Processing, and the Evolution of Life"
    prior = ROOT / 'data/learn_to_code_sft_v1'
    old = read(prior / 'manifest.json')
    sets = {name: [] for name in ('train_new','validation_held_cards','validation_paraphrases','validation_seen')}
    all_cards = TOPICS.read_text(encoding='utf-8-sig').splitlines()
    used = set()
    for line in sorted(all_cards, key=lambda row:int(row.split('|')[0])):
        page, anchor, topic, answer, first, second, reserved = line.split('|')
        general = ('What does Brazma say about ', 'How does Alvis Brazma describe ',
                   'What point does Brazma make about ', 'How does Brazma explain ')
        questions = [first, second, general[int(page)%4]+topic+'?', reserved]
        passage = ' '.join(pdf.pages[int(page)-1].extract_text().split())
        assert anchor in passage and len(questions) == 4, (page,anchor)
        assert page not in used and all(q.endswith('?') for q in questions)
        used.add(page)
        chapter = bisect_right(STARTS, int(page))
        for variant, question in enumerate(questions):
            scope = 'validation_held_cards' if int(page) in HELD else 'validation_paraphrases' if variant == len(questions)-1 else 'train_new'
            prompt = f'In Living Computers, {question[0].lower()}{question[1:]}' if variant == 0 else question
            messages = [dict(role=role,content=value) for role,value in zip(('system','user','assistant'),(old['system'],prompt,answer))]
            row = dict(id=f'living-computers-{page}-{variant}',group_id=f'living-computers-{page}',book_key='living-computers',chapter_number=chapter,pdf_page=int(page),evidence_anchor=anchor,
                       approved_for_training=scope=='train_new', split='train' if scope=='train_new' else 'validation',messages=messages)
            sets[scope].append(row)
            if scope == 'train_new' and variant == 0:
                sets['validation_seen'].append(dict(row,split='validation',approved_for_training=False))
    previous = ROOT/'data/deep_thinking_sft_v1/training.jsonl'
    selected = [r for r in rows(previous) if r['book_key'] != 'deep-thinking' or r['id'].endswith('-0')]
    sets['training'] = sets['train_new'] + selected
    sets['validation_retention'] = rows(prior/'validation_retention.jsonl')
    extra = [ROOT/f for f in ['data/deep_thinking_sft_v1/validation_held_cards.jsonl', 'data/deep_learning_revolution_sft_v2/validation_held_cards.jsonl', 'data/clean_cpp20_sft_v1/validation_held_cards.jsonl', 'data/beyond_vibe_sft_v1/validation_held_cards.jsonl', 'data/prompt_engineering_sft_v1/validation_held_cards.jsonl', 'data/ai_coders_sft_v1/validation_held_cards.jsonl', 'data/creativity_code_sft_v1/validation_held_cards.jsonl', 'data/learn_to_code_sft_v1/validation_held_cards.jsonl', 'data/llm_projects_sft_v1/validation_held_cards.jsonl', 'data/neuron_brain_sft_v1/validation_held_cards.jsonl', 'data/os_concepts_sft_v1/validation_held_cards.jsonl', 'data/programmers_brain_sft_v1/validation_held_cards.jsonl', 'data/quantum_concepts_sft_v1/validation_held_cards.jsonl', 'data/ruby_language_sft_v1/validation_held_cards.jsonl', 'data/rust_language_sft_v1/validation_held_cards.jsonl', 'data/secret_life_sft_v1/validation_held_cards.jsonl', 'data/we_programmers_sft_v1/validation_held_cards.jsonl']]
    for f in extra:
        groups = {}
        for r in rows(f):
            if r['book_key'] in {item['book_key'] for item in selected}:
                groups.setdefault(r['group_id'], r)
        sets['validation_retention'].extend(list(groups.values())[:2])
    out = ROOT/'data/living_computers_sft_v1'
    train_pages = {r['pdf_page'] for r in sets['train_new']}
    assert not train_pages & HELD
    assert {r['chapter_number'] for r in sets['train_new']} == set(range(1,len(STARTS)+1))
    assert {r['pdf_page'] for r in sets['validation_held_cards']} == HELD
    assert {r['pdf_page'] for r in sets['validation_paraphrases']} == train_pages
    def prompts(items):
        return [r['messages'][-2]['content'].casefold().strip() for r in items]
    all_new = sets['train_new'] + sets['validation_held_cards'] + sets['validation_paraphrases']
    assert len(set(prompts(all_new))) == len(all_new)
    assert not set(prompts(sets['training'])) & set(prompts(sets['validation_held_cards'] + sets['validation_paraphrases'] + sets['validation_retention']))
    out.mkdir(exist_ok=True)
    outputs = {}
    for name, items in sets.items():
        path = out/(name+'.jsonl')
        payload = ''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in items).encode()
        if path.exists() and path.read_bytes()!=payload:
            raise ValueError(f'Existing dataset differs: {path}')
        path.write_bytes(payload)
        outputs[path.name] = sha(path)
    inputs = extra + [TOPICS,Path(__file__).resolve(),source,previous,prior/'manifest.json',prior/'validation_retention.jsonl']
    manifest = dict(title=title,chapter_count=len(STARTS),topic_count=len(all_cards),held_pages=sorted(HELD),system=old['system'],learning_rate=2e-5,expected_steps=2*len(sets['training']),
                    new_train_examples=len(sets['train_new']),replay_examples=len(selected),output_sha256=outputs,
                    input_sha256={str(p.relative_to(ROOT)):sha(p) for p in inputs},
                    evaluation_note='Separate-page held cards, reserved wordings, seen examples and earlier-book retention are evaluated separately. Lower loss does not establish factual accuracy.')
    save(out/'manifest.json',manifest)
    lines = ['# '+title, 'Alvis Brazma  /  Expanded question set',
             f'{len(all_cards)} topics across {len(STARTS)} chapters. Page numbers refer to the PDF.',
             'Each training topic has one reserved wording. All questions on the held pages are reserved.']
    for scope in ('train_new','validation_paraphrases','validation_held_cards'):
        lines.append('## '+scope.replace('_',' ').title())
        last = None
        for r in sets[scope]:
            _, q, ans = r['messages']
            if last != r['pdf_page']:
                last = r['pdf_page']
                link = '../../book_sources/' + source.name.replace(' ', '%20') + f'#page={last}'
                lines.append(f"### Chapter {r['chapter_number']} / [PDF page {last}]({link})")
                lines.append(ans['content'])
            lines.append('- '+q['content'])
    (out/'questions.md').write_text('\n\n'.join(lines),encoding='utf8')
    print({k:len(v) for k,v in sets.items()})

if __name__ == '__main__':
    main()
