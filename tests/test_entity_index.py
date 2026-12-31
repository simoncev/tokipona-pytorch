"""Entity index tests run without spaCy, model downloads or the book collection."""
from contextlib import closing, redirect_stdout
from io import StringIO
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from scripts.build_entity_index import build, lookup, verify
from tokipona_torch.runtime.person_names import PersonNames


class EntityIndexTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / 'entities.sqlite3'
        self.books = {'a': 'First', 'b': 'Second'}
        self.rows = [
            dict(id='p1', book_key='a', text='Ada met ADA.', page=4),
            dict(id='p2', book_key='b', text='Ada and Ada', chapter='intro', epub_href='title.html'),
            dict(id='p3', book_key='a', text='No matches', page=5),
        ]
        self.spans = [[(0, 3, 'PERSON', 'Ada'), (8, 11, 'PERSON', 'ADA')],
                      [(0, 3, 'PERSON', 'Ada'), (8, 11, 'ORG', 'Ada')], []]
        build(self.path, self.books, self.rows, 'abc', self.spans, {})

    def test_counts_labels_and_citations(self):
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute(
                'SELECT label,occurrences,passages,books FROM entity_counts WHERE normalized=? ORDER BY label',
                ('ada',)).fetchall(), [('ORG', 1, 1, 1), ('PERSON', 3, 2, 2)])
            self.assertEqual(db.execute(
                'SELECT title,chapter,epub_href FROM citations WHERE label=?', ('ORG',)
            ).fetchone(), ('Second', 'intro', 'title.html'))
            self.assertEqual(db.execute('SELECT page,start_char FROM citations WHERE surface=?',
                                        ('ADA',)).fetchone(), (4, 8))
            self.assertEqual(db.execute('SELECT count(*) FROM passages').fetchone()[0], 3)

    def test_exact_lookup_keeps_categories_separate(self):
        with redirect_stdout(StringIO()) as output:
            lookup(self.path, 'abc', ' ADA ')
        self.assertIn('PERSON | mentions 3', output.getvalue())
        self.assertIn('ORG | mentions 1', output.getvalue())
        self.assertIn('PDF page 4', output.getvalue())
        self.assertIn('EPUB chapter intro', output.getvalue())
        with redirect_stdout(StringIO()) as output:
            lookup(self.path, 'abc', 'Ad')
        self.assertIn('No exact entity match', output.getvalue())

    def test_resolution_reads_only_people_in_selected_book(self):
        before = self.path.read_bytes()
        self.assertCountEqual(PersonNames.load(self.path, 'abc', 'a').resolve('ada').aliases,
                              ('ADA', 'Ada'))
        self.assertEqual(PersonNames.load(self.path, 'abc', 'b').resolve('ada').aliases, ('Ada',))
        with self.assertRaisesRegex(ValueError, 'Unknown book'):
            PersonNames.load(self.path, 'abc', 'missing')
        with self.assertRaisesRegex(ValueError, 'different collection'):
            PersonNames.load(self.path, 'wrong')
        self.assertEqual(self.path.read_bytes(), before)

    def test_rejects_wrong_collection_and_invalid_citations(self):
        with self.assertRaisesRegex(ValueError, 'different collection'):
            verify(self.path, self.books, self.rows, 'other')
        self.rows[0]['page'] = 7
        with self.assertRaisesRegex(ValueError, 'Passage references'):
            verify(self.path, self.books, self.rows, 'abc')

    def test_incomplete_or_incorrect_build_preserves_index(self):
        before = self.path.read_bytes()
        with self.assertRaises(ValueError):
            build(self.path, self.books, self.rows, 'abc', self.spans[:-1], {})
        self.spans[0][0] = (0, 3, 'PERSON', 'Bob')
        with self.assertRaisesRegex(ValueError, 'Invalid mention'):
            build(self.path, self.books, self.rows, 'abc', self.spans, {})
        self.assertEqual(before, self.path.read_bytes())
