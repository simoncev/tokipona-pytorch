"""Build a source-grounded pilot from approved QA cards and the published collection."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import random
import re

from tokipona_torch.runtime.collection import reading_index
from tokipona_torch.runtime.paths import ROOT, RUNS
from scripts.compare_mellum2 import prompt

OUT = RUNS / 'mellum2-grounded-v1'
FILES = {'test': 'test', 'validation': 'validation_held_cards', 'train': 'train_new'}
RESERVED = {'os-concepts': {467, 477}, 'thinking': {104, 107}, 'ai-history': {311},
            'design': {120, 121, 130, 131, 21}, 'think-algorithms': {346},
            'programmers-brain': {46, 58}}


def normalize(text):
    return ' '.join(re.sub(r'[\x00-\x1f\ufffd]', ' ', text).split())


def terms(text):
    return set(re.findall(r'\b[a-z0-9]{4,}\b', text.lower())) - set(
        'this that with from what does their when which have into they then where these those about'.split())


def location(row):
    return row['book_key'], row.get('pdf_page') or row.get('epub_href', '').split('#')[0]


def candidates(index):
    pages = defaultdict(list)
    for row in index.rows:
        loc = row['pages'][0] if row['pages'] else row.get('epub_href', '').split('#')[0]
        if loc and loc not in RESERVED.get(row['book_key'], set()):
            pages[row['book_key'], loc].append(normalize(row['text']))
    roots = sorted(p.parent for p in (ROOT / 'data').glob('*sft*/train_new.jsonl')
                   if p.parent.name != 'deep_learning_revolution_sft_v1')
    owners, groups, questions, anchors = {}, {}, {}, {}
    for split, stem in FILES.items():
        for directory in roots:
            path = directory / (stem + '.jsonl')
            if not path.is_file():
                continue
            for line in path.read_text(encoding='utf-8-sig').splitlines():
                row = json.loads(line)
                if row.get('split') != split or (split == 'train' and row.get('approved_for_training') is not True):
                    continue
                key = location(row)
                anchor = normalize(row.get('evidence_anchor') or '')
                question, answer = [normalize(m['content']) for m in row['messages'][-2:]]
                group = row['group_id']
                if len(anchor) < 8 or key not in pages:
                    continue
                # Reserve held-out locations even if the example later fails quality checks.
                if any(owner != split for owner in (
                    owners.setdefault(key, split), groups.setdefault(group, split),
                    questions.setdefault(question.lower(), split), anchors.setdefault(anchor.lower(), split))):
                    continue
                text = next((t for t in pages[key] if anchor.lower() in t.lower()), None)
                if not text:
                    continue
                start = max(0, text.lower().find(anchor.lower()) - 180)
                excerpt = text[start:start+780]
                if anchor.lower() not in excerpt.lower():
                    continue
                words = terms(answer)
                if len(words & terms(excerpt)) < max(2, len(words) * 0.55):
                    # For weak paraphrase matches, use an objectively checkable
                    # quote completion rather than training on the paraphrase.
                    parts = anchor.split()
                    if (len(parts) < 22 or excerpt.count(' '.join(parts[:10])) != 1
                            or sum(w.isalpha() for w in parts[:20]) < 13):
                        continue
                    question = ('Quote the next ten whitespace-separated words immediately after '
                                f'"{" ".join(parts[:10])}" and cite the source.')
                    answer = ' '.join(parts[10:20])
                yield split, dict(id=row['id'], group=group, book=key[0], location=key[1],
                                  excerpt=excerpt, question=question, answer=answer, anchor=anchor)


def examples(rows, titles, rng):
    # One answer per group. Distractors are unique locations from the same split.
    chosen = {}
    for row in rows:
        chosen.setdefault(row['group'], row)
    pool = list(chosen.values())
    rng.shuffle(pool)
    counts = Counter()
    for row in pool:
        if counts[row['book']] >= 32:
            continue
        ranked = sorted(pool, key=lambda x: (x['book'] == row['book'],
                        len(terms(x['excerpt']) & terms(row['question']))), reverse=True)
        options, seen = [], {(row['book'], row['location'])}
        for item in ranked:
            key = item['book'], item['location']
            cue = ' '.join(row['anchor'].split()[:10]).lower()
            if key not in seen and cue not in item['excerpt'].lower():
                options.append(item)
                seen.add(key)
            if len(options) == 5:
                break
        if len(options) < 5:
            continue
        counts[row['book']] += 1
        paired = sum(counts.values()) % 4 == 0
        for negative in ([False, True] if paired else [False]):
            evidence = options.copy()
            question = row['question']
            if paired and not question.startswith('Quote the next'):
                question += ' Answer only if the exact phrase "' + row['anchor'] + '" appears in an excerpt.'
            if negative:
                target = 'INSUFFICIENT EVIDENCE'
            else:
                pos = rng.randrange(5)
                evidence[pos] = row
                target = f"{row['answer']} [S{pos+1}]"
            sources = [dict(book=titles[s['book']], pages=[s['location']], excerpt=s['excerpt']) for s in evidence]
            messages = prompt(sources, question)
            for i, s in enumerate(evidence):
                if isinstance(s['location'], str):
                    messages[-1]['content'] = messages[-1]['content'].replace(
                        f"[S{i+1}] {titles[s['book']]} PDF pages", f"[S{i+1}] {titles[s['book']]} EPUB section")
            messages.append(dict(role='assistant', content=target))
            yield dict(id=row['id'] + ('-absent' if negative else '-grounded'), group=row['group'],
                       book=row['book'], negative=negative, sources=[[s['book'], s['location']] for s in evidence],
                       messages=messages)


def main():
    index = reading_index()
    by_split = defaultdict(list)
    for split, row in candidates(index):
        by_split[split].append(row)
    OUT.mkdir(parents=True, exist_ok=True)
    summary = dict(index=index.fingerprint)
    for split, rows in by_split.items():
        records = list(examples(rows, index.books, random.Random(42)))
        random.Random(2026).shuffle(records)
        if not records:
            raise ValueError(f'Empty {split}')
        (OUT / f'{split}.jsonl').write_text(''.join(json.dumps(x, ensure_ascii=False)+'\n' for x in records), encoding='utf8')
        summary[split] = dict(rows=len(records), negative=sum(r['negative'] for r in records),
                              books=dict(Counter(r['book'] for r in records)))
    if set(by_split) != set(FILES):
        raise ValueError('Missing split')
    (OUT/'manifest.json').write_text(json.dumps(summary, indent=2), encoding='utf8')
    print(summary)


if __name__ == '__main__':
    main()
