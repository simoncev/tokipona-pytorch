"""Phase 1: measure English NER on the local books without modifying the reader."""
from collections import Counter, defaultdict
import json
import re
import time

from tokipona_torch.runtime.paths import DEFAULT_COLLECTION, RUNS
from tokipona_torch.shared.collection import read_collection

# First occurrence in each complete passage. These are positive probes, not exhaustive labels.
MENTIONS = [
    ('full-deep-learning-revolution-4-0', 'Terrence J. Sejnowski', 'PERSON'),
    ('full-deep-learning-revolution-4-0', 'The MIT Press', 'ORG'),
    ('full-deep-learning-revolution-4-0', 'London', 'GPE'),
    ('full-second-277-0', 'Geoffrey Hinton', 'PERSON'),
    ('full-creativity-code-177-0', 'Vladimir Voevodsky', 'PERSON'),
    ('full-math-14-0', 'Alan Turing', 'PERSON'),
    ('full-age-31-0', 'Ada Lovelace', 'PERSON'),
    ('full-design-27-0', 'Donald Knuth', 'PERSON'),
    ('full-age-29-0', 'Charles Babbage', 'PERSON'),
    ('full-design-5-0', 'New York', 'GPE'),
    ('full-quantum-concepts-43-0', 'Albert Einstein', 'PERSON'),
    ('full-thinking-51-0', 'Stanford University', 'ORG'),
    ('full-ai-coders-2-0', 'Microsoft', 'ORG'),
]
QUESTIONS = [
    ('full', 'Who is Terrence J. Sejnowski?', 'Terrence J. Sejnowski'),
    ('full', 'What did Geoffrey Hinton discover?', 'Geoffrey Hinton'),
    ('full', 'When was Ada Lovelace born?', 'Ada Lovelace'),
    ('surname', 'Who is Sejnowski?', 'Sejnowski'),
    ('surname', 'Who was Einstein?', 'Einstein'),
    ('surname', 'What did Sejnowski contribute to deep learning?', 'Sejnowski'),
    ('typo', 'Who is Sejnowsky?', 'Sejnowsky'),
    ('typo', 'What did Sejnowsky contribute to deep learning?', 'Sejnowsky'),
    ('negative', 'Who is responsible?', None),
    ('negative', 'Who is speaking?', None),
    ('negative', 'Who is the author?', None),
    ('negative', 'Who invented computers?', None),
]


def sample(rows):
    # Up to ten evenly distributed passages per book, plus the curated examples.
    books = defaultdict(list)
    for row in rows:
        books[row['book_key']].append(row)
    selected = {uid for uid, _, _ in MENTIONS}
    for group in books.values():
        selected.update(group[i * (len(group) - 1) // 9]['id'] for i in range(10))
    return {row['id']: row for row in rows if row['id'] in selected}


def scores(results, key):
    totals = Counter(item[key] for item in results)
    hits = Counter(item[key] for item in results if item['passed'])
    return {label: [hits[label], total] for label, total in totals.items()}


def audit_surname(nlp, rows, surname):
    """Check label coverage, including predictions with overly wide boundaries."""
    pattern = re.compile(r'\b' + re.escape(surname) + r'\b')
    texts = [r['text'] for r in rows if pattern.search(r['text'])]
    labels = Counter()
    for doc in nlp.pipe(texts, batch_size=8):
        for match in pattern.finditer(doc.text):
            label = next((e.label_ for e in doc.ents
                          if e.start_char <= match.start() and e.end_char >= match.end()), 'miss')
            labels[label] += 1
    return dict(name=surname, passages=len(texts), occurrences=sum(labels.values()), labels=labels)


def main():
    import spacy
    spacy.require_cpu()
    nlp = spacy.load('en_core_web_sm', enable=['ner'])
    manifest, _, rows, digest = read_collection(DEFAULT_COLLECTION)
    selected = sample(rows)
    questions = []
    for group, question, expected in QUESTIONS:
        entities = [(e.text, e.label_) for e in nlp(question).ents]
        people = [text for text, label in entities if label == 'PERSON']
        questions.append(dict(group=group, question=question, expected=expected, entities=entities,
                              passed=people == ([expected] if expected else [])))
    probes = defaultdict(list)
    for uid, name, label in MENTIONS:
        probes[uid].append((name, label, selected[uid]['text'].index(name)))
    counts = Counter()
    mentions = []
    started = time.perf_counter()
    texts = (row['text'] for row in selected.values())
    for uid, doc in zip(selected, nlp.pipe(texts, batch_size=16), strict=True):
        counts.update(e.label_ for e in doc.ents)
        for name, label, start in probes[uid]:
            found = [(e.text, e.label_) for e in doc.ents
                     if e.end_char > start and e.start_char < start + len(name)]
            mentions.append(dict(id=uid, name=name, expected=label, found=found,
                                 passed=found == [(name, label)]))
    summary = dict(spacy=spacy.__version__, model=nlp.meta['version'], manifest=digest,
                   books=len(manifest['books']), passages=len(selected), corpus=len(rows),
                   seconds=round(time.perf_counter() - started, 2), entities=counts,
                   mention_scores=scores(mentions, 'expected'), question_scores=scores(questions, 'group'),
                   surname_audit=audit_surname(nlp, rows, 'Sejnowski'))
    report = RUNS / 'ner-phase1.json'
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(json.dumps(dict(summary=summary, mentions=mentions, questions=questions),
                                 indent=2), encoding='utf8')
    print(summary)
    for data in (mentions, questions):
        print(sum(item['passed'] for item in data), 'of', len(data))
        for item in data:
            if not item['passed']:
                print(ascii(item))
    print(report)


if __name__ == '__main__':
    main()
