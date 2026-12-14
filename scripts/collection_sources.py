"""PDF and EPUB extraction for collection builds and the legacy raw-source reader."""
import hashlib
import json
import posixpath
import re
import unicodedata
from urllib.parse import unquote
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from tokipona_torch.shared.paths import ROOT
from tokipona_torch.runtime.paths import BM25_DIR, FULL_CACHE as CACHE
from tokipona_torch.runtime.search import PassageIndex, normalized


def contents(path):
    if path.suffix.lower() == '.pdf':
        import pymupdf
        with pymupdf.open(path) as pdf:
            for i, page in enumerate(pdf, 1):
                yield [i], None, None, page.get_text()
        return
    with ZipFile(path) as z:
        container = ET.fromstring(z.read('META-INF/container.xml'))
        opf = container.find('.//{*}rootfile').attrib['full-path']
        package = ET.fromstring(z.read(opf))
        files = {item.get('id'):item.get('href') for item in package.findall('.//{*}item')}
        for ref in package.findall('.//{*}itemref'):
            name = unquote(files[ref.get('idref')].split('#')[0])
            href = posixpath.normpath(posixpath.join(posixpath.dirname(opf), name))
            body = ET.fromstring(z.read(href)).find('.//{*}body')
            if body is None:
                continue
            number = re.search(r'/(?:ch|B21242_)(\d+)', href)
            chapter = int(number[1]) if number else posixpath.basename(name).split('.')[0]
            yield [], chapter, href, ' '.join(body.itertext())


def extract(key, title, path):
    for n,(pages,chapter,href,raw) in enumerate(contents(path)):
        text = normalized(unicodedata.normalize('NFKC', raw).replace('\u00ad',''))
        if not text:
            continue
        for start in range(0, len(text), 3000):
            row = dict(id=f'full-{key}-{n}-{start}', book=title, book_key=key,
                       pages=pages, chapter=chapter, contributor='', questions=[],
                       text=text[start:start+3300])
            if pages:
                row['pdf_url'] = f'/books/{key}.pdf'
            else:
                row['epub_href'] = href
            yield row
            if start+3300 >= len(text):
                break


class FullBookIndex(PassageIndex):
    scope = 'full'
    source_limit = 5

    def __init__(self, directory=ROOT/'book_sources', cache=CACHE, *, catalog_path=None):
        if catalog_path is None:
            catalog_path = directory.parent/'catalog/chat_catalog.json'
        catalog = json.loads(catalog_path.read_text(encoding='utf8'))
        self.books, self.pdf_files, self.rows = {}, {}, []
        cache.mkdir(parents=True, exist_ok=True)
        for key, item in catalog.items():
            path = directory / item['filename']
            if path.is_symlink() or path.resolve().parent != directory.resolve():
                raise ValueError('Invalid book path')
            with path.open('rb') as stream:
                digest = hashlib.file_digest(stream, 'sha256').hexdigest()
            if digest != item['sha256']:
                raise ValueError(f'Changed source: {path.name}')
            self.books[key] = item['title']
            if path.suffix.lower() == '.pdf':
                self.pdf_files[key] = path
            # Some source PDFs contain a second, unrelated book.
            if 'last_page' in item:
                import pymupdf
                last = item['last_page']
                if type(last) is not int or last < 1 or key not in self.pdf_files:
                    raise ValueError('Invalid PDF page limit')
                digest = f'{digest}-p{last}'
                clipped = cache / f'{key}-{digest}.pdf'
                if not clipped.exists():
                    with pymupdf.open(path) as source, pymupdf.open() as book:
                        if last > len(source):
                            raise ValueError('PDF page limit exceeds source')
                        book.insert_pdf(source, to_page=last-1)
                        tmp = clipped.with_suffix('.tmp.pdf')
                        book.save(tmp)
                        tmp.replace(clipped)
                path = self.pdf_files[key] = clipped
            target = cache / f'{key}-{digest}-v1.json'
            if not target.exists():
                rows = list(extract(key, item['title'], path))
                if not rows:
                    raise ValueError(f'No text in {path.name}')
                tmp = target.with_suffix('.tmp')
                tmp.write_text(json.dumps(rows,ensure_ascii=False), encoding='utf8')
                tmp.replace(target)
                print(key,len(rows),flush=True)
            self.rows.extend(json.loads(target.read_text(encoding='utf8')))
        self.prepare_search(BM25_DIR if cache == CACHE else cache/'bm25')
