"""Regression checks for isolation between reading and evaluation."""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

import pymupdf

from tokipona_torch.book_index import FullBookIndex
from tokipona_torch.book_engine import EvidenceIndex, incremental_passages


class SplitTests(unittest.TestCase):
    def test_full_search_does_not_load_evaluation_or_training(self):
        probe = """
import sys
from applications import server
from tokipona_torch.runtime.collection import CollectionIndex
from tokipona_torch.runtime.search import PassageIndex
assert issubclass(CollectionIndex, PassageIndex)
assert 'tokipona_torch.training' not in sys.modules
assert not {'applications.research.evidence.index', 'tokipona_torch.pilot',
            'tokipona_torch.data', 'tokipona_torch.model', 'torch',
            'peft', 'transformers'}.intersection(sys.modules)
"""
        subprocess.run([sys.executable, '-S', '-c', probe], check=True,
                       cwd=Path(__file__).resolve().parents[1])

    def test_legacy_imports_point_to_independent_readers(self):
        from scripts import collection_sources as book_index
        from applications.research.evidence import index as evaluation
        self.assertIs(FullBookIndex, book_index.FullBookIndex)
        self.assertIs(EvidenceIndex, evaluation.EvidenceIndex)
        self.assertFalse(issubclass(FullBookIndex, EvidenceIndex))

    def test_epub_fragment_and_chapter_number(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            folder = root/'data/example_sft_v1'
            folder.mkdir(parents=True)
            source = root/'example.epub'
            href = 'OEBPS/B21242_05.xhtml'
            with ZipFile(source, 'w') as epub:
                epub.writestr(href, '<html><body><p id="lora">Low-rank updates</p></body></html>')
            row = dict(group_id='example-1', book_key='example',
                       approved_for_training=True, split='train', chapter_number=5,
                       epub_href=href+'#lora', evidence_anchor='Low-rank updates',
                       messages=[dict(content='What is LoRA?'), dict(content='Do not index this.')])
            train = folder/'train_new.jsonl'
            train.write_text(json.dumps(row))
            (folder/'manifest.json').write_text(json.dumps(dict(
                title='Example', input_sha256={source.name:hashlib.sha256(source.read_bytes()).hexdigest()},
                output_sha256={train.name:hashlib.sha256(train.read_bytes()).hexdigest()})))
            passage, = incremental_passages(root/'data', root/'cache')
            self.assertEqual(passage['chapter'],5)
            self.assertEqual(passage['text'],'Low-rank updates')
            self.assertEqual(passage['questions'],['What is LoRA?'])
            with patch('applications.research.evidence.index.ZipFile', side_effect=AssertionError):
                self.assertEqual(list(incremental_passages(root/'data', root/'cache')), [passage])
            source.write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError, 'Book differs'):
                list(incremental_passages(root/'data', root/'cache'))

    def test_bm25_cache_reuse_and_recovery(self):
        with tempfile.TemporaryDirectory() as temp:
            cache = Path(temp)
            index = EvidenceIndex.__new__(EvidenceIndex)
            index.rows = [dict(text='recurrent dropout', questions=[], contributor='')]
            index.prepare_search(cache)
            self.assertFalse(index.bm25_cache_hit)
            with patch('tokipona_torch.runtime.search.terms', side_effect=AssertionError):
                index.prepare_search(cache)
                self.assertTrue(index.bm25_cache_hit)
            self.assertEqual(index.counts[0]['missing'], 0)
            index.rows[0]['questions'].append('What is regularization?')
            index.prepare_search(cache)
            self.assertFalse(index.bm25_cache_hit)
            self.assertEqual(index.df['regularization'], 1)
            target = cache/'evaluation.json.gz'
            target.write_bytes(target.read_bytes()[:-5])
            index.prepare_search(cache)
            self.assertFalse(index.bm25_cache_hit)
            index.prepare_search(cache)
            self.assertTrue(index.bm25_cache_hit)
            with self.assertWarns(UserWarning):
                index.prepare_search(target)
            self.assertEqual(index.df['regularization'], 1)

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
            (root/'catalog').mkdir()
            (root/'catalog/chat_catalog.json').write_text(json.dumps(catalog))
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
            self.assertFalse(full.bm25_cache_hit)
            full = FullBookIndex(books,root/'cache')
            self.assertTrue(full.bm25_cache_hit)
            self.assertEqual(full.search('recurrent dropout')[0]['pages'],[2])
            self.assertEqual([r['pages'] for r in restricted.search('recurrent dropout')],[[1]])
            self.assertFalse(any(r['questions'] for r in full.rows))
            self.assertNotEqual(restricted.fingerprint,full.fingerprint)
            pdf.write_bytes(b'changed edition')
            with self.assertRaises(ValueError):
                FullBookIndex(books,root/'cache')
