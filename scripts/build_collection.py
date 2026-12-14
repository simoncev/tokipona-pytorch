"""Build a new portable collection directly from catalogued PDF and EPUB files."""
import argparse
import json
from pathlib import Path
import shutil
import tempfile

from scripts.collection_sources import extract
from tokipona_torch.shared.collection import (
    FORMAT, VERSION, positive, read_collection, read_object, sha256, source_name,
)
from tokipona_torch.shared.paths import ROOT


def prepare_source(key, item, directory, destination):
    if not isinstance(item, dict) or not isinstance(item.get('filename'), str):
        raise ValueError(f'Invalid catalog entry: {key}')
    path = directory / item['filename']
    kind = path.suffix.lower().lstrip('.')
    target = destination / source_name(key, kind)
    if path.name != item['filename'] or path.is_symlink() or path.resolve().parent != directory.resolve():
        raise ValueError(f'Invalid book path: {key}')
    if sha256(path) != item['sha256']:
        raise ValueError(f'Changed source: {key}')
    meta = dict(key=key, title=item['title'], type=kind, original_sha256=item['sha256'])
    if kind == 'pdf':
        import pymupdf
        with pymupdf.open(path) as pdf:
            last = item.get('last_page', len(pdf))
            if not positive(last) or last > len(pdf):
                raise ValueError(f'Invalid PDF page limit: {key}')
            meta['pages'] = last
            if last < len(pdf):
                with pymupdf.open() as selected:
                    selected.insert_pdf(pdf, to_page=last - 1)
                    selected.save(target, no_new_id=True)
    elif 'last_page' in item:
        raise ValueError(f'Page limit on EPUB: {key}')
    if not target.exists():
        shutil.copyfile(path, target)
        if sha256(target) != item['sha256']:
            raise ValueError(f'Source changed while copying: {key}')
    meta['sha256'] = sha256(target)
    return meta, target


def build(output, catalog, sources, name):
    if output.exists():
        raise FileExistsError(f'Choose a new collection directory: {output}')
    items = read_object(catalog.read_text(encoding='utf8'))
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        stage = Path(tmp) / 'collection'
        (stage / 'sources').mkdir(parents=True)
        passages = stage / 'passages.jsonl'
        books = []
        with passages.open('w', encoding='utf8', newline='\n') as stream:
            for key, item in items.items():
                meta, path = prepare_source(key, item, sources, stage / 'sources')
                meta['passages'] = 0
                for row in extract(key, meta['title'], path):
                    record = dict(id=row['id'], book_key=key, text=row['text'])
                    if row['pages']:
                        record['page'] = row['pages'][0]
                    else:
                        record.update(chapter=row['chapter'], epub_href=row['epub_href'])
                    stream.write(json.dumps(record, ensure_ascii=False) + '\n')
                    meta['passages'] += 1
                books.append(meta)
        manifest = dict(format=FORMAT, version=VERSION, name=name, books=books,
                        passages_sha256=sha256(passages))
        (stage / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2)
                                             + '\n', encoding='utf8', newline='\n')
        read_collection(stage)
        stage.rename(output)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--catalog', type=Path, default=ROOT / 'catalog/chat_catalog.json')
    parser.add_argument('--sources', type=Path, default=ROOT / 'book_sources')
    parser.add_argument('--name', default='Tokipona Library')
    parser.add_argument('--verify', action='store_true', help='Check an existing collection only')
    args = parser.parse_args()
    try:
        if args.verify:
            manifest, _, _, digest = read_collection(args.directory)
            print('Manifest SHA-256', digest)
        else:
            manifest = build(args.directory, args.catalog, args.sources, args.name)
        books = manifest['books']
        print(manifest['name'], len(books), 'books,', sum(b['passages'] for b in books), 'passages')
    except (OSError, ValueError, KeyError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
