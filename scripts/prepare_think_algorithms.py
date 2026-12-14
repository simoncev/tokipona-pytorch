"""Prepare Jeff Edmonds, second edition, with chapter-level holdouts."""
import re
import unicodedata
from bisect import bisect_right
from pathlib import Path
import json

import sys
import pymupdf


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.train_merged_keyword_base import read, rows, sha, save

VALIDATION = {2, 6, 14, 15, 26, 29, 34, 36}
TEST = {4, 13, 27, 39}


def terms(text):
    return set(re.findall(r'[a-z]{4,}', text.lower())) - set(
        'that this with then from what does when each have which will into they their these only than'.split())


def evidence(text, card):
    # Select a literal source excerpt by lexical overlap, excluding running headers.
    words = text.split()
    targets = terms(card)
    windows = [' '.join(words[i:i+36]) for i in range(0, len(words), 8)]
    return max(windows, key=lambda fragment: len(terms(fragment) & targets))


TOPICS = Path(__file__).with_name('think_algorithms_topics.txt').resolve()


def main():
    source = ROOT/'book_sources/How to Think About Algorithms, 2ed.pdf'
    title = 'How to Think about Algorithms, Second Edition'
    with pymupdf.open(source) as document:
        chapters = [(label,page) for level,label,page in document.get_toc() if level == 2]
        assert [int(label.split()[0]) for label,_ in chapters] == list(range(1,43))
        starts = [page for _,page in chapters]
        pages = [' '.join(unicodedata.normalize('NFKC', page.get_text()).replace(chr(173),'').split())
                 for page in document]
        assert len(pages) == 618 and 'JEFF EDMONDS' in pages[4] and 'Second Edition' in pages[4]
        (ROOT/'runs/think-algorithms-pages.json').write_text(json.dumps(pages), encoding='utf8')
    prior = ROOT / 'data/learn_to_code_sft_v1'
    old = read(prior / 'manifest.json')
    sets = {name: [] for name in ('train_new','validation_held_cards','validation_paraphrases','validation_seen','test')}
    all_cards = TOPICS.read_text(encoding='utf-8-sig').splitlines()
    used = set()
    for line in sorted(all_cards, key=lambda row:int(row.split('|')[0])):
        page, first, topic, answer = line.split('|')
        page = int(page)
        assert starts[0] <= page < 579 and page not in used and first.endswith('?')
        used.add(page)
        chapter = bisect_right(starts, page)
        passage = pages[page-1]
        anchor = evidence(passage, line)
        assert anchor in passage and len(anchor) > 20
        questions = [
            f'In How to Think about Algorithms, {first[0].lower()}{first[1:]}',
            first,
            f'How does Jeff Edmonds explain {topic}?',
            f'What should I understand about {topic} according to Edmonds?']
        for variant, prompt in enumerate(questions):
            if chapter in TEST:
                scope = 'test'
            elif chapter in VALIDATION:
                scope = 'validation_held_cards'
            else:
                scope = 'validation_paraphrases' if variant == 3 else 'train_new'
            messages = [dict(role=role,content=value) for role,value in zip(('system','user','assistant'),(old['system'],prompt,answer))]
            row = dict(id=f'think-algorithms-{page}-{variant}',group_id=f'think-algorithms-{page}',book_key='think-algorithms',chapter_number=chapter,pdf_page=int(page),evidence_anchor=anchor,
                       approved_for_training=scope=='train_new', split='train' if scope=='train_new' else 'test' if scope=='test' else 'validation',messages=messages)
            sets[scope].append(row)
            if scope == 'train_new' and variant == 0:
                sets['validation_seen'].append(dict(row,split='validation',approved_for_training=False))
    previous = ROOT/'data/ai_history_sft_v1/training.jsonl'
    selected = [r for r in rows(previous) if r['book_key'] != 'ai-history' or r['id'].endswith('-0')]
    sets['training'] = sets['train_new'] + selected
    sets['validation_retention'] = rows(prior/'validation_retention.jsonl')
    extra = [ROOT/f for f in ['data/ai_history_sft_v1/validation_held_cards.jsonl', 'data/math_foundation_sft_v1/validation_held_cards.jsonl', 'data/living_computers_sft_v1/validation_held_cards.jsonl', 'data/deep_thinking_sft_v1/validation_held_cards.jsonl', 'data/deep_learning_revolution_sft_v2/validation_held_cards.jsonl', 'data/clean_cpp20_sft_v1/validation_held_cards.jsonl', 'data/beyond_vibe_sft_v1/validation_held_cards.jsonl', 'data/prompt_engineering_sft_v1/validation_held_cards.jsonl', 'data/ai_coders_sft_v1/validation_held_cards.jsonl', 'data/creativity_code_sft_v1/validation_held_cards.jsonl', 'data/learn_to_code_sft_v1/validation_held_cards.jsonl', 'data/llm_projects_sft_v1/validation_held_cards.jsonl', 'data/neuron_brain_sft_v1/validation_held_cards.jsonl', 'data/os_concepts_sft_v1/validation_held_cards.jsonl', 'data/programmers_brain_sft_v1/validation_held_cards.jsonl', 'data/quantum_concepts_sft_v1/validation_held_cards.jsonl', 'data/ruby_language_sft_v1/validation_held_cards.jsonl', 'data/rust_language_sft_v1/validation_held_cards.jsonl', 'data/secret_life_sft_v1/validation_held_cards.jsonl', 'data/we_programmers_sft_v1/validation_held_cards.jsonl']]
    for f in extra:
        groups = {}
        for r in rows(f):
            if r['book_key'] in {item['book_key'] for item in selected}:
                groups.setdefault(r['group_id'], r)
        sets['validation_retention'].extend(list(groups.values())[:2])
    out = ROOT/'data/think_algorithms_sft_v1'
    train_pages = {r['pdf_page'] for r in sets['train_new']}
    assert not TEST & VALIDATION
    for scope, expected in [('train_new', set(range(1,43))-VALIDATION-TEST),
                            ('validation_held_cards', VALIDATION), ('test', TEST)]:
        assert {r['chapter_number'] for r in sets[scope]} == expected
    assert len({r['book_key'] for r in selected}) == 28
    assert len({r['id'] for r in sets['training']}) == len(sets['training'])
    assert {r['pdf_page'] for r in sets['validation_paraphrases']} == train_pages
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
    inputs = extra + [TOPICS,Path(__file__).resolve(),source,previous,prior/'manifest.json',prior/'validation_retention.jsonl']
    manifest = dict(title=title,chapter_count=len(starts),topic_count=len(all_cards),held_pages=sorted({r['pdf_page'] for r in sets['validation_held_cards']}),
                    validation_chapters=sorted(VALIDATION),test_chapters=sorted(TEST),test_examples=len(sets['test']),system=old['system'],learning_rate=2e-5,expected_steps=2*len(sets['training']),
                    new_train_examples=len(sets['train_new']),replay_examples=len(selected),output_sha256=outputs,
                    input_sha256={str(p.relative_to(ROOT)):sha(p) for p in inputs},
                    evaluation_note='Held-out chapters, reserved wordings, seen examples and earlier-book retention are evaluated separately. Lower loss does not establish factual accuracy.')
    save(out/'manifest.json',manifest)
    lines = ['# '+title, 'Jeff Edmonds  /  Expanded question set',
             f'{len(all_cards)} topics across {len(starts)} chapters. Page numbers refer to the PDF.',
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
                lines.append('Source excerpt: ' + r['evidence_anchor'])
                lines.append(ans['content'])
            lines.append('- '+q['content'])
    (out/'questions.md').write_text('\n\n'.join(lines),encoding='utf8')
    print({k:len(v) for k,v in sets.items()})

if __name__ == '__main__':
    main()

