"""Portable collection round trips and rejection of inconsistent artifacts."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import pymupdf

from scripts.build_collection import build
from tokipona_torch.runtime.book_catalog import index_greeting
from tokipona_torch.runtime.collection import CollectionIndex, reading_index
from tokipona_torch.shared.collection import read_collection, sha256


class CollectionTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.output = self.root / 'published'
        self.sources = self.root / 'originals'
        self.sources.mkdir()
        pdf = self.sources / 'original.pdf'
        with pymupdf.open() as doc:
            for text in ('An invariant holds throughout the loop.', 'Excluded appendix.'):
                doc.new_page().insert_text((30, 40), text)
            doc.save(pdf)
        epub = self.sources / 'other.epub'
        with ZipFile(epub, 'w') as z:
            z.writestr('META-INF/container.xml', '<container><rootfile full-path="p.opf"/></container>')
            z.writestr('p.opf', '<package><item id="x" href="text/ch05.xhtml"/>'
                       '<itemref idref="x"/></package>')
            z.writestr('text/ch05.xhtml', '<html><body>Recurrent networks.</body></html>')
        self.catalog = self.root / 'catalog.json'
        self.catalog.write_text(json.dumps({
            'loops': dict(title='Loops', filename=pdf.name, sha256=sha256(pdf), last_page=1),
            'nets': dict(title='Networks', filename=epub.name, sha256=sha256(epub)),
        }))
        self.manifest = build(self.output, self.catalog, self.sources, 'Examples')

    def save_manifest(self):
        (self.output / 'manifest.json').write_text(json.dumps(self.manifest))

    def test_relocation_and_cache_without_originals(self):
        moved = self.output.rename(self.root / 'new location')
        self.sources.rename(self.root / 'offline')
        self.catalog.rename(self.root / 'offline.json')
        cache = self.root / 'cache'
        with patch('tokipona_torch.runtime.book_catalog.DEFAULT_COLLECTION', self.root / 'absent'):
            idx = CollectionIndex(moved, cache)
            self.assertIn('Examples', index_greeting(idx))
        self.assertFalse(idx.bm25_cache_hit)
        self.assertTrue(CollectionIndex(moved, cache).bm25_cache_hit)
        self.assertEqual(idx.search('invariant')[0]['pages'], [1])
        self.assertEqual(idx.search('recurrent')[0]['chapter'], 5)
        self.assertEqual(idx.search('appendix'), [])
        with pymupdf.open(idx.pdf_files['loops']) as pdf:
            self.assertEqual(len(pdf), 1)
        self.assertEqual({p.name for p in moved.iterdir()}, {'sources', 'manifest.json', 'passages.jsonl'})

    def test_missing_collection_never_uses_default(self):
        with self.assertRaises(ValueError):
            reading_index(self.root / 'missing')

    def test_missing_default_never_opens_source_books(self):
        with patch('tokipona_torch.runtime.collection.DEFAULT_COLLECTION', self.root / 'missing'):
            with self.assertRaisesRegex(ValueError, 'Missing default collection'):
                reading_index()

    def test_reader_only_installation(self):
        """No project data, training code, research apps, base model or site packages."""
        repo = Path(__file__).resolve().parents[1]
        install = self.root / 'standalone'
        for package in ('applications', 'tokipona_torch'):
            (install / package).mkdir(parents=True)
            shutil.copyfile(repo / package / '__init__.py', install / package / '__init__.py')
        for folder in ('applications/end_user', 'applications/shared',
                       'tokipona_torch/runtime', 'tokipona_torch/shared'):
            shutil.copytree(repo / folder, install / folder, ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copytree(self.output, install / 'collections/books-v1')
        probe = """
import sys
from applications.end_user.book_chat.main import reading_index
from applications.end_user.book_cli import main
from tokipona_torch.runtime.book_catalog import greeting, index_greeting
from tokipona_torch.runtime.paths import MERGED_MODEL
idx = reading_index()
assert set(idx.books) == {'loops', 'nets'}
assert idx.search('invariant')[0]['pages'] == [1]
assert idx.search('networks')[0]['chapter'] == 5
assert 'Examples' in index_greeting(idx) == greeting()
assert 'training' not in MERGED_MODEL.parts
assert 'tokipona_torch.training' not in sys.modules
"""
        subprocess.run([sys.executable, '-I', '-S', '-c',
                        'import sys; sys.path.insert(0, sys.argv[1])\n' + probe, str(install)],
                       cwd=install, check=True)

    def test_version_and_path_validation(self):
        self.manifest['version'] = 2
        self.save_manifest()
        with self.assertRaisesRegex(ValueError, 'version'):
            read_collection(self.output)
        self.manifest['version'] = 1
        self.manifest['books'][0]['key'] = '../originals/original'
        self.save_manifest()
        with self.assertRaisesRegex(ValueError, 'book key'):
            read_collection(self.output)

    def test_tampered_source(self):
        (self.output / 'sources/loops.pdf').write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'Source checksum'):
            read_collection(self.output)

    def test_tampered_passages_and_invalid_citations(self):
        path = self.output / 'passages.jsonl'
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        rows[0]['page'] = 2
        path.write_text(''.join(json.dumps(row) + '\n' for row in rows))
        with self.assertRaisesRegex(ValueError, 'Passage checksum'):
            read_collection(self.output)
        self.manifest['passages_sha256'] = sha256(path)
        self.save_manifest()
        with self.assertRaisesRegex(ValueError, 'PDF page'):
            read_collection(self.output)

    def test_builder_preserves_published_collection_on_error(self):
        with self.assertRaises(FileExistsError):
            build(self.output, self.catalog, self.sources, 'Replacement')
        (self.sources / 'other.epub').write_bytes(b'changed')
        destination = self.root / 'broken'
        with self.assertRaisesRegex(ValueError, 'Changed source'):
            build(destination, self.catalog, self.sources, 'Incomplete')
        self.assertFalse(destination.exists())
        self.assertEqual(read_collection(self.output)[0], self.manifest)
