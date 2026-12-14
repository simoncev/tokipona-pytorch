"""Legacy evaluation reader limited to approved training references."""
import hashlib
import json
from pathlib import Path
import re
import unicodedata
from xml.etree import ElementTree
from zipfile import ZipFile

from tokipona_torch.shared.paths import ROOT
from tokipona_torch.runtime.bm25_cache import read_cache, write_cache
from tokipona_torch.runtime.paths import BM25_DIR
from tokipona_torch.runtime import search
from tokipona_torch.runtime.search import PassageIndex, normalized

ENGINE_VERSION = hashlib.sha256(Path(__file__).read_bytes()).hexdigest() + hashlib.sha256(
    Path(search.__file__).read_bytes()).hexdigest()

# Original 520-page edition. Legacy interview spans stored only per-page hashes.
DOCUMENT_HASHES = {
    'living-by-the-code-2019': '0fc5740db3bb6c9077647af36f4ffc45832ba8040b5ffb56a90a9472c9171728',
}


def load_rows(path):
    return [json.loads(s) for s in path.read_text(encoding='utf-8-sig').splitlines() if s.strip()]


def latest_book_datasets(directory):
    """Choose one complete version per incremental book for retrieval and evaluation."""
    latest = {}
    for path in directory.glob('*_sft_v*/train_new.jsonl'):
        book, _, version = path.parent.name.rpartition('_sft_v')
        if not version.isdigit() or not path.with_name('manifest.json').exists():
            continue
        if book not in latest or int(version) > latest[book][0]:
            latest[book] = (int(version), path.parent)
    return sorted(folder for _, folder in latest.values())


def incremental_passages(directory, cache_dir=None):
    """Read only locations cited by approved new-book examples, excluding replay."""
    from pypdf import PdfReader

    for folder in latest_book_datasets(directory):
        training = folder/'train_new.jsonl'
        manifest = json.loads(training.with_name('manifest.json').read_text(encoding='utf-8-sig'))
        if hashlib.sha256(training.read_bytes()).hexdigest() != manifest['output_sha256'][training.name]:
            raise ValueError(f'Training references changed in {training}')
        locations = {}
        for row in load_rows(training):
            if row['split'] != 'train' or row['approved_for_training'] is not True:
                raise ValueError(f'Invalid training reference in {training}')
            locations.setdefault(row['group_id'], []).append(row)
        for name, digest in manifest['input_sha256'].items():
            path = directory.parent / name.replace('\\', '/')
            if path.suffix.lower() not in ('.pdf', '.epub'):
                continue
            if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                raise ValueError(f'Book differs from training source: {path.name}')
            break
        else:
            raise ValueError(f'Missing book reference in {training}')
        cache = cache_dir / (folder.name + '.json.gz') if cache_dir else None
        key = ENGINE_VERSION + folder.name + json.dumps(manifest)
        passages = read_cache(cache, key)
        if passages is not None and [p['id'] for p in passages] == list(locations):
            yield from passages
            continue
        passages = []
        with path.open('rb') as stream:
            epub = path.suffix.lower() == '.epub'
            # Use the same text extraction as the edition's training references.
            use_mupdf = folder.name == 'think_algorithms_sft_v1'
            if use_mupdf:
                import pymupdf
                with pymupdf.open(path) as pdf:
                    page_numbers = {examples[0]['pdf_page'] for examples in locations.values()}
                    extracted = {n: unicodedata.normalize('NFKC', pdf[n-1].get_text()).replace(chr(173),'')
                                 for n in page_numbers}
            else:
                reader = ZipFile(stream) if epub else PdfReader(stream)
            chapters = {}
            for group, examples in locations.items():
                row = examples[0]
                ref = row.get('provenance', row)
                pages = []
                if epub:
                    href = ref['epub_href'].partition('#')[0]
                    if href not in chapters:
                        root = ElementTree.fromstring(reader.read(href))
                        paragraphs = normalized(' '.join(''.join(p.itertext()) for p in root.findall('.//{*}p')))
                        chapters[href] = (paragraphs, normalized(' '.join(root.itertext())))
                    text, chapter_text = chapters[href]
                else:
                    pages = ref.get('supporting_pdf_pages') or [ref['pdf_page']]
                    text = normalized(' '.join(extracted[n] if use_mupdf else reader.pages[n-1].extract_text() for n in pages))
                anchor = normalized(ref['evidence_anchor'])
                if epub and anchor not in text:
                    # Some EPUB references start at a heading or span inline markup.
                    text = chapter_text
                if anchor not in text:
                    text = re.sub(r'(\w)- (\w)', r'\1\2', text)
                offset = text.casefold().find(anchor.casefold())
                if offset < 0:
                    raise ValueError(f'Missing source anchor for {group}: {anchor}')
                if epub:
                    # Keep the cited passage, avoiding unrelated parts of a long chapter.
                    start = text.rfind('. ', 0, max(0, offset-350))
                    end = text.find('. ', offset+650)
                    text = text[start+2 if start >= 0 else 0:end+1 if end >= 0 else None]
                passages.append(dict(id=group, book=manifest['title'], book_key=row['book_key'],
                           source_sha256=digest,
                           contributor=ref.get('author',''), pages=pages, chapter=ref.get('chapter', ref.get('chapter_number') if epub else None),
                           text=text, questions=[e['messages'][-2]['content'] for e in examples]))
        write_cache(cache, key, passages)
        yield from passages


class EvidenceIndex(PassageIndex):
    """Only source IDs referenced by training rows are eligible, across all books."""
    def __init__(self, data=ROOT/'data/merged_keyword_qa_v1'):
        train = load_rows(data/'train.jsonl')
        hints, meta = {}, {}
        for row in train:
            if row.get('split') != 'train' or row.get('approved_for_training') is not True:
                raise ValueError('Only approved training references are eligible')
            for eid in row['evidence_ids']:
                hints.setdefault(eid, set()).add(row['messages'][-2]['content'])
                meta[eid] = dict(book=row['book'], book_key=row['book_key'])
        self.books = dict(sorted({r['book_key']:r['book'] for r in train}.items()))
        self.rows = []
        files_by_hash = {}
        for path in (data.parent.parent/'book_sources').glob('*.pdf'):
            if path.is_file() and not path.is_symlink():
                with path.open('rb') as stream:
                    files_by_hash[hashlib.file_digest(stream, 'sha256').hexdigest()] = path
        for e in load_rows(data/'evidence.jsonl'):
            eid = e['evidence_id']
            if eid not in meta:
                continue
            text = normalized(e.get('source_text') or e.get('text') or '')
            if not text:
                continue
            pages = sorted({s['pdf_page'] for s in e.get('source_spans', [])})
            if e.get('pdf_page'):
                pages = [e['pdf_page']]
            self.rows.append(dict(id=eid, **meta[eid], contributor=e.get('contributor',''),
                pages=pages, text=text, questions=sorted(hints[eid]),
                source_sha256=e.get('source_sha256') or DOCUMENT_HASHES.get(e.get('document_id'))))
        cache_dir = None
        if data == ROOT/'data/merged_keyword_qa_v1':
            cache_dir = BM25_DIR
            self.rows.extend(incremental_passages(data.parent, cache_dir/'passages'))
            titles = {row['book_key']: row['book'] for row in self.rows}
            self.books = dict(sorted(titles.items(), key=lambda item: item[1]))
        self.pdf_files = {}
        for row in self.rows:
            digest = row['source_sha256']
            if row['pages'] and digest in files_by_hash:
                self.pdf_files[row['book_key']] = files_by_hash[digest]
        for row in self.rows:
            digest = row.pop('source_sha256')
            if row['pages'] and row['book_key'] in self.pdf_files and (not digest or digest in files_by_hash):
                row['pdf_url'] = '/books/' + row['book_key'] + '.pdf'
        self.prepare_search(cache_dir)
