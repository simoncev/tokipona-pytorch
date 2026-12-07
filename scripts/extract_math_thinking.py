"""Extract page-referenced source text; does not generate training data or train."""
import hashlib
import json
from pathlib import Path
import unicodedata

import logging
logging.getLogger("pypdf").setLevel(logging.ERROR)
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / 'book_sources/Essentials_of_Mathematical_Thinking_2017,_Chapman_and_Hall_CRC_libgen.pdf'
OUT = ROOT / 'data/math_thinking_v1/source'


def main():
    source_sha = hashlib.sha256(PDF.read_bytes()).hexdigest()
    reader = PdfReader(PDF)
    rows = []
    for number, page in enumerate(reader.pages, 1):
        text = unicodedata.normalize('NFC', page.extract_text() or '')
        rows.append(dict(pdf_page=number, text=text,
                         text_sha256=hashlib.sha256(text.encode('utf-8')).hexdigest(),
                         extraction_status='text_extracted' if text.strip() else 'no_text',
                         semantic_reviewed=False))
    pages = ''.join(json.dumps(row, ensure_ascii=False) + '\n' for row in rows).encode('utf-8')
    manifest = dict(title=str(reader.metadata.title), author=str(reader.metadata.author),
        source_file=str(PDF.relative_to(ROOT)), source_sha256=source_sha,
        pdf_pages=len(rows), pages_with_text=sum(bool(r['text'].strip()) for r in rows),
        empty_pages=[r['pdf_page'] for r in rows if not r['text'].strip()],
        extracted_characters=sum(len(r['text']) for r in rows),
        extractor='pypdf ' + __import__('pypdf').__version__,
        offset_basis='One-based PDF page index; NFC-normalized extracted text, no OCR.',
        pages_sha256=hashlib.sha256(pages).hexdigest(),
        status='source_extraction_only', training_started=False,
        limitations=['Not yet checked for reading order, OCR needs, tables, equations, or code fidelity.',
                     'No train/development/test split or question dataset has been created.'])
    files = {'pages.jsonl': pages,
             'manifest.json': (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode('utf-8')}
    for name, data in files.items():
        if (OUT / name).exists() and (OUT / name).read_bytes() != data:
            raise ValueError('Preserve differing prior extraction: ' + name)
    OUT.mkdir(parents=True, exist_ok=True)
    for name, data in files.items():
        (OUT / name).write_bytes(data)
    print(json.dumps(manifest, ensure_ascii=True, indent=2))
    for row in rows[:9]:
        print('PDF PAGE', row['pdf_page'])
        print(row['text'][:3500].encode('ascii', errors='backslashreplace').decode('ascii'))


if __name__ == '__main__':
    main()
