"""Regression checks for isolation between reading and evaluation."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

import pymupdf

from tokipona_torch.full_books import FullBookIndex
from tokipona_torch.evidence_client import EvidenceIndex


class SplitTests(unittest.TestCase):
    def test_reading_uses_original_book_even_when_training_omits_a_page(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            books = root/'book_sources'
            books.mkdir()
            pdf = books/'example.pdf'
            with pymupdf.open() as doc:
                doc.new_page().insert_text((30,40),'Dropout in general.')
                doc.new_page().insert_text((30,40),'Recurrent dropout acts on recurrent values.')
                doc.save(pdf)
            catalog = {'example':dict(filename=pdf.name,title='Example',
                        sha256=hashlib.sha256(pdf.read_bytes()).hexdigest())}
            (books/'chat_catalog.json').write_text(json.dumps(catalog))
            data = root/'data/merged_keyword_qa_v1'
            data.mkdir(parents=True)
            row = dict(split='train', approved_for_training=True, book='Example',
                       book_key='example', evidence_ids=['approved'],
                       messages=[dict(content='Training hint'),dict(content='Answer')])
            (data/'train.jsonl').write_text(json.dumps(row))
            (data/'evidence.jsonl').write_text(json.dumps(dict(evidence_id='approved',
                         source_text='Dropout in general.',pdf_page=1)))
            restricted = EvidenceIndex(data)
            full = FullBookIndex(books,root/'cache')
            self.assertEqual(full.search('recurrent dropout')[0]['pages'],[2])
            self.assertEqual([r['pages'] for r in restricted.search('recurrent dropout')],[[1]])
            self.assertFalse(any(r['questions'] for r in full.rows))
            self.assertNotEqual(restricted.fingerprint,full.fingerprint)
            pdf.write_bytes(b'changed edition')
            with self.assertRaises(ValueError):
                FullBookIndex(books,root/'cache')
