"""Prepare page-checked keyword questions for Artificial Intelligence: An Illustrated History from Medieval Robots to Neural Networks incremental run."""
from bisect import bisect_right
from pathlib import Path
import json

import sys
import pymupdf


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.train_merged_keyword_base import read, rows, sha, save

HELD = {35,57,82,106,129,150,173,197,219,245,267,292,317,340,364}

TOPICS = Path(__file__).with_name('ai_history_topics.txt').resolve()


def main():
    source = ROOT / "book_sources" / 'rtificial_intelligence_an_illustrated_history_from_medieval_robots.pdf'
    with pymupdf.open(source) as document:
        entries = {page: label.split(': ',1) for level,label,page in document.get_toc() if 21 <= page < 377}
        assert len(entries)==100 and document.get_toc()[105][2]==377
        pages = [' '.join(document[i].get_text().split()) for i in range(391)]
        assert 'CLIFFORD A. PICKOVER' in pages[3]
        (ROOT/'runs/ai-history-pages.json').write_text(json.dumps(pages),encoding='utf8')
    STARTS = sorted(entries)
    title = "Artificial Intelligence: An Illustrated History from Medieval Robots to Neural Networks"
    prior = ROOT / 'data/learn_to_code_sft_v1'
    old = read(prior / 'manifest.json')
    sets = {name: [] for name in ('train_new','validation_held_cards','validation_paraphrases','validation_seen')}
    all_cards = TOPICS.read_text(encoding='utf-8-sig').splitlines()
    used = set()
    for line in sorted(all_cards, key=lambda row:int(row.split('|')[0])):
        page, first, answer = line.split('|')
        page = int(page)
        date, topic = entries[page]
        passage = pages[page-1]
        assert passage.startswith('c. 1300 BC ' if page == 21 else date) and page not in used, (page,date)
        anchor = passage[:65]
        used.add(page)
        chapter = bisect_right(STARTS, page)
        questions = [
            (f'In Artificial Intelligence: An Illustrated History, {first[0].lower()}{first[1:]}', answer),
            (first, answer),
            (f'What does Clifford Pickover discuss in the entry "{topic}"?', answer),
            (f'Summarize the entry titled "{topic}" in Pickover’s illustrated history of AI.', answer)]
        for variant, (prompt, answer) in enumerate(questions):
            scope = 'validation_held_cards' if page in HELD else 'validation_paraphrases' if variant == 3 else 'train_new'
            messages = [dict(role=role,content=value) for role,value in zip(('system','user','assistant'),(old['system'],prompt,answer))]
            row = dict(id=f'ai-history-{page}-{variant}',group_id=f'ai-history-{page}',book_key='ai-history',chapter_number=chapter,pdf_page=int(page),evidence_anchor=anchor,
                       approved_for_training=scope=='train_new', split='train' if scope=='train_new' else 'validation',messages=messages)
            sets[scope].append(row)
            if scope == 'train_new' and variant == 0:
                sets['validation_seen'].append(dict(row,split='validation',approved_for_training=False))
    previous = ROOT/'data/math_foundation_sft_v1/training.jsonl'
    selected = [r for r in rows(previous) if r['book_key'] != 'math-foundation' or r['id'].endswith('-0')]
    sets['training'] = sets['train_new'] + selected
    sets['validation_retention'] = rows(prior/'validation_retention.jsonl')
    extra = [ROOT/f for f in ['data/math_foundation_sft_v1/validation_held_cards.jsonl', 'data/living_computers_sft_v1/validation_held_cards.jsonl', 'data/deep_thinking_sft_v1/validation_held_cards.jsonl', 'data/deep_learning_revolution_sft_v2/validation_held_cards.jsonl', 'data/clean_cpp20_sft_v1/validation_held_cards.jsonl', 'data/beyond_vibe_sft_v1/validation_held_cards.jsonl', 'data/prompt_engineering_sft_v1/validation_held_cards.jsonl', 'data/ai_coders_sft_v1/validation_held_cards.jsonl', 'data/creativity_code_sft_v1/validation_held_cards.jsonl', 'data/learn_to_code_sft_v1/validation_held_cards.jsonl', 'data/llm_projects_sft_v1/validation_held_cards.jsonl', 'data/neuron_brain_sft_v1/validation_held_cards.jsonl', 'data/os_concepts_sft_v1/validation_held_cards.jsonl', 'data/programmers_brain_sft_v1/validation_held_cards.jsonl', 'data/quantum_concepts_sft_v1/validation_held_cards.jsonl', 'data/ruby_language_sft_v1/validation_held_cards.jsonl', 'data/rust_language_sft_v1/validation_held_cards.jsonl', 'data/secret_life_sft_v1/validation_held_cards.jsonl', 'data/we_programmers_sft_v1/validation_held_cards.jsonl']]
    for f in extra:
        groups = {}
        for r in rows(f):
            if r['book_key'] in {item['book_key'] for item in selected}:
                groups.setdefault(r['group_id'], r)
        sets['validation_retention'].extend(list(groups.values())[:2])
    out = ROOT/'data/ai_history_sft_v1'
    train_pages = {r['pdf_page'] for r in sets['train_new']}
    assert not train_pages & HELD
    assert used == set(entries)
    assert len({r['book_key'] for r in selected}) == 27
    assert len({r['id'] for r in sets['training']}) == len(sets['training'])
    assert {r['chapter_number'] for r in sets['train_new']} == {STARTS.index(page)+1 for page in used-HELD}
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
    lines = ['# '+title, 'Clifford A. Pickover  /  Expanded question set',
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

