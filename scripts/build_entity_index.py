"""Build or verify the optional, collection-specific SQLite entity index."""
import argparse
from collections import Counter
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import time

from tokipona_torch.runtime.person_names import PersonNames, normalize
from tokipona_torch.runtime.paths import DEFAULT_COLLECTION, INDEXES
from tokipona_torch.shared.collection import read_collection

MODEL = 'en_core_web_sm'
SCHEMA = """
CREATE TABLE metadata(key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE books(book_key TEXT PRIMARY KEY, title TEXT NOT NULL);
CREATE TABLE passages(
    id TEXT PRIMARY KEY, book_key TEXT NOT NULL REFERENCES books, page INTEGER, chapter, epub_href TEXT
);
CREATE TABLE entities(
    id INTEGER PRIMARY KEY, name TEXT NOT NULL, normalized TEXT NOT NULL, label TEXT NOT NULL,
    UNIQUE(normalized, label)
);
CREATE TABLE mentions(
    passage_id TEXT NOT NULL REFERENCES passages, start_char INTEGER NOT NULL, end_char INTEGER NOT NULL,
    entity_id INTEGER NOT NULL REFERENCES entities, surface TEXT NOT NULL,
    PRIMARY KEY(passage_id, start_char), CHECK(start_char >= 0 AND end_char > start_char)
);
"""
VIEWS = """
CREATE INDEX by_entity ON mentions(entity_id, passage_id);
CREATE INDEX by_book ON passages(book_key);
CREATE VIEW entity_counts AS
    SELECT e.id, e.name, e.normalized, e.label, count(*) AS occurrences,
           count(DISTINCT m.passage_id) AS passages, count(DISTINCT p.book_key) AS books
    FROM entities e JOIN mentions m ON m.entity_id=e.id JOIN passages p ON p.id=m.passage_id
    GROUP BY e.id;
CREATE VIEW citations AS
    SELECT e.name, e.normalized, e.label, m.surface, b.book_key, b.title, p.page, p.chapter,
           p.epub_href, m.passage_id, m.start_char, m.end_char
    FROM entities e JOIN mentions m ON m.entity_id=e.id
    JOIN passages p ON p.id=m.passage_id JOIN books b ON b.book_key=p.book_key;
"""


def citation(row):
    return row['id'], row['book_key'], row.get('page'), row.get('chapter'), row.get('epub_href')


def verify(path, books, rows, digest):
    with closing(sqlite3.connect(path.resolve().as_uri() + '?mode=ro', uri=True)) as db:
        if db.execute('PRAGMA integrity_check').fetchall() != [('ok',)] or db.execute('PRAGMA foreign_key_check').fetchone():
            raise ValueError('Damaged entity index')
        meta = dict(db.execute('SELECT * FROM metadata'))
        if meta['manifest'] != digest or meta['schema'] != '1':
            raise ValueError('Index belongs to a different collection or schema')
        if dict(db.execute('SELECT * FROM books')) != books:
            raise ValueError('Book metadata mismatch')
        if set(db.execute('SELECT * FROM passages')) != {citation(r) for r in rows}:
            raise ValueError('Passage references differ from the collection')
        texts = {r['id']: r['text'] for r in rows}
        labels = Counter()
        for uid, start, end, surface, key, label in db.execute(
                'SELECT passage_id,start_char,end_char,surface,normalized,label FROM citations'):
            if end > len(texts[uid]) or texts[uid][start:end] != surface or normalize(surface) != key:
                raise ValueError(f'Invalid mention at {uid}:{start}')
            labels[label] += 1
        if sum(labels.values()) != int(meta['mentions']):
            raise ValueError('Mention count mismatch')
        print('Verified', len(books), 'books,', len(rows), 'passages,', sum(labels.values()), 'mentions')
        print('Distinct names by label and occurrence counts:')
        for item in db.execute('SELECT label,count(*),sum(occurrences) FROM entity_counts GROUP BY label ORDER BY 3 DESC'):
            print(*item)


def build(path, books, rows, digest, predictions, versions):
    path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=path.parent) as directory:
        tmp = Path(directory) / 'entities.sqlite3'
        with closing(sqlite3.connect(tmp)) as db:
            db.execute('PRAGMA foreign_keys=ON')
            db.executescript(SCHEMA)
            db.executemany('INSERT INTO books VALUES (?,?)', books.items())
            db.executemany('INSERT INTO passages VALUES (?,?,?,?,?)', map(citation, rows))
            ids = {}
            total = 0
            for n, (row, spans) in enumerate(zip(rows, predictions, strict=True), 1):
                for start, end, label, surface in spans:
                    key = normalize(surface)
                    if not key:
                        continue
                    if (key, label) not in ids:
                        cursor = db.execute('INSERT INTO entities(name,normalized,label) VALUES (?,?,?)',
                                            (surface, key, label))
                        ids[key, label] = cursor.lastrowid
                    db.execute('INSERT INTO mentions VALUES (?,?,?,?,?)',
                               (row['id'], start, end, ids[key, label], surface))
                    total += 1
                if n % 1000 == 0:
                    print(f'{n}/{len(rows)} passages, {total} mentions', flush=True)
            meta = dict(versions, schema='1', manifest=digest, mentions=str(total))
            db.executemany('INSERT INTO metadata VALUES (?,?)', meta.items())
            db.commit()
            db.executescript(VIEWS)
        verify(tmp, books, rows, digest)
        tmp.replace(path)


def lookup(path, digest, name):
    """Inspect exact name matches without loading spaCy or changing the index."""
    with closing(sqlite3.connect(path.resolve().as_uri() + '?mode=ro', uri=True)) as db:
        meta = dict(db.execute('SELECT * FROM metadata'))
        if meta['manifest'] != digest or meta['schema'] != '1':
            raise ValueError('Index belongs to a different collection or schema')
        key = normalize(name)
        matches = db.execute(
            'SELECT label,occurrences,passages,books FROM entity_counts WHERE normalized=?', (key,)
        ).fetchall()
        if not matches:
            print('No exact entity match.')
        for label, count, passages, books in matches:
            print(f'{label} | mentions {count} | passages {passages} | books {books}')
            for title, page, chapter, uid in db.execute(
                    'SELECT DISTINCT title,page,chapter,passage_id FROM citations '
                    'WHERE normalized=? AND label=? ORDER BY title,page,chapter,passage_id LIMIT 10',
                    (key, label)):
                location = f'PDF page {page}' if page else f'EPUB chapter {chapter}'
                print(f'  {title} | {location} | {uid}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--collection', type=Path, default=DEFAULT_COLLECTION)
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument('--verify', action='store_true', help='Check existing index without spaCy')
    actions.add_argument('--lookup', help='Show counts and up to ten passages per label for an exact name')
    actions.add_argument('--resolve', metavar='NAME', help='Inspect person aliases or proposed spellings')
    parser.add_argument('--book', help='Restrict --resolve to a collection book key')
    args = parser.parse_args()
    if args.book is not None and args.resolve is None:
        parser.error('--book requires --resolve')
    manifest, _, rows, digest = read_collection(args.collection)
    books = {b['key']: b['title'] for b in manifest['books']}
    path = INDEXES / 'entities' / digest / 'entities.sqlite3'
    if args.resolve is not None:
        if args.book is not None and args.book not in books:
            parser.error('Unknown book key')
        result = PersonNames.load(path, digest, args.book or '').resolve(args.resolve)
        print('Status:', result.status)
        for label, values in [('Candidate', result.candidates), ('Alias', result.aliases),
                              ('Suggested spelling', result.suggestions)]:
            for value in values:
                print(f'{label}: {value}')
    elif args.lookup is not None:
        lookup(path, digest, args.lookup)
    elif args.verify:
        verify(path, books, rows, digest)
    else:
        import spacy
        spacy.require_cpu()
        nlp = spacy.load(MODEL, enable=['ner'])
        versions = dict(spacy=spacy.__version__, model=MODEL, model_version=nlp.meta['version'])
        docs = nlp.pipe((r['text'] for r in rows), batch_size=16)
        predictions = ([(e.start_char, e.end_char, e.label_, e.text) for e in doc.ents] for doc in docs)
        started = time.perf_counter()
        build(path, books, rows, digest, predictions, versions)
        print(f'Built in {time.perf_counter()-started:.1f}s')
    print(path)


if __name__ == '__main__':
    main()
