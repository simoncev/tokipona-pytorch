"""Extract the newly supplied PDF without altering previous books or models."""
import hashlib
import json
from pathlib import Path
import unicodedata
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parents[1]
PDF=ROOT/'book_sources/5_6332311326647393620.pdf'
OUT=ROOT/'data/new_book_20261212/source'


def main():
    reader=PdfReader(PDF)
    pages=[]
    for number,page in enumerate(reader.pages,1):
        text=unicodedata.normalize('NFC',page.extract_text() or '')
        pages.append(dict(pdf_page=number,text=text,
            text_sha256=hashlib.sha256(text.encode('utf-8')).hexdigest()))
    content=''.join(json.dumps(p,ensure_ascii=False)+'\n' for p in pages).encode('utf-8')
    manifest=dict(source_file=str(PDF.relative_to(ROOT)),source_sha256=hashlib.sha256(PDF.read_bytes()).hexdigest(),
        title=str(reader.metadata.title),author=str(reader.metadata.author),pdf_pages=len(pages),
        pages_sha256=hashlib.sha256(content).hexdigest(),extractor='pypdf',
        limitations='Text extraction, no OCR; equations and layout require source review.')
    files={'pages.jsonl':content,'manifest.json':(json.dumps(manifest,indent=2)+'\n').encode()}
    OUT.mkdir(parents=True,exist_ok=True)
    for name,data in files.items():
        path=OUT/name
        if path.exists() and path.read_bytes()!=data:
            raise ValueError('Existing extraction preserved: '+name)
        path.write_bytes(data)
    print(json.dumps(manifest,indent=2))
    for page in pages[:10]:
        print('PDF PAGE',page['pdf_page'])
        print(page['text'][:8000].encode('ascii',errors='backslashreplace').decode())


if __name__=='__main__':
    main()
