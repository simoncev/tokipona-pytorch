"""Portable, versioned book collection contract. Standard library only."""
import hashlib
import json
from pathlib import Path
import re


FORMAT = 'tokipona.collection'
VERSION = 1


def sha256(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def source_name(key, kind):
    if not isinstance(key, str) or not re.fullmatch('[a-z0-9][a-z0-9_-]*', key):
        raise ValueError(f'Invalid book key: {key!r}')
    if kind not in ('pdf', 'epub'):
        raise ValueError(f'Unsupported book type: {kind!r}')
    return f'{key}.{kind}'


def unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'Duplicate JSON field: {key}')
        result[key] = value
    return result


def read_object(line):
    obj = json.loads(line, object_pairs_hook=unique_fields)
    if not isinstance(obj, dict):
        raise ValueError('Expected a JSON object')
    return obj


def checked_file(root, name):
    path = root / name
    if path.is_symlink() or path.resolve() != path or not path.is_file():
        raise ValueError(f'Missing or redirected collection file: {name}')
    return path


def positive(value):
    return type(value) is int and value > 0


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def read_collection(directory):
    """Validate every file and citation before returning the portable records."""
    root = Path(directory).resolve()
    raw = checked_file(root, 'manifest.json').read_bytes()
    manifest = read_object(raw.decode('utf8'))
    if (manifest.get('format') != FORMAT or type(manifest.get('version')) is not int
            or manifest['version'] != VERSION):
        raise ValueError('Unsupported collection format or version')
    books = manifest.get('books')
    if not isinstance(books, list) or not books or not nonempty(manifest.get('name')):
        raise ValueError('Expected a named collection with books')
    sources = {}
    for book in books:
        if not isinstance(book, dict):
            raise ValueError('Invalid book metadata')
        key, kind = book.get('key'), book.get('type')
        filename = source_name(key, kind)
        if key in sources or not nonempty(book.get('title')) or not positive(book.get('passages')):
            raise ValueError(f'Invalid or duplicate book: {key}')
        original = book.get('original_sha256')
        if not isinstance(original, str) or not re.fullmatch('[0-9a-f]{64}', original):
            raise ValueError(f'Invalid original checksum: {key}')
        if kind == 'pdf' and not positive(book.get('pages')):
            raise ValueError(f'Invalid page count: {key}')
        path = checked_file(root, Path('sources') / filename)
        if sha256(path) != book.get('sha256'):
            raise ValueError(f'Source checksum mismatch: {key}')
        sources[key] = path

    passages = checked_file(root, 'passages.jsonl')
    if sha256(passages) != manifest.get('passages_sha256'):
        raise ValueError('Passage checksum mismatch')
    records, seen = [], set()
    with passages.open(encoding='utf8') as stream:
        for book in books:
            key = book['key']
            for _ in range(book['passages']):
                line = stream.readline()
                if not line:
                    raise ValueError(f'Missing passages for {key}')
                row = read_object(line)
                uid = row.get('id')
                if (not nonempty(uid) or uid in seen or row.get('book_key') != key
                        or not nonempty(row.get('text'))):
                    raise ValueError(f'Invalid or duplicate passage at line {len(records) + 1}')
                if book['type'] == 'pdf':
                    page = row.get('page')
                    if (not positive(page) or page > book['pages']
                            or 'chapter' in row or 'epub_href' in row):
                        raise ValueError(f'Invalid PDF page for {uid}')
                elif 'page' in row or not ((positive(row.get('chapter')) or nonempty(row.get('chapter')))
                          and nonempty(row.get('epub_href'))):
                    raise ValueError(f'Invalid EPUB citation for {uid}')
                seen.add(uid)
                records.append(row)
        if stream.readline():
            raise ValueError('Unexpected extra passages')
    return manifest, sources, records, hashlib.sha256(raw).hexdigest()
