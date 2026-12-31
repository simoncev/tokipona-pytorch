"""Phase 4 integration tests. No Ollama server, book downloads or spaCy required."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock

from applications.shared.web import reading_response
from scripts.build_entity_index import build
from tokipona_torch.runtime.book_engine import EvidenceClient
from tokipona_torch.runtime.collection import CollectionIndex
from tokipona_torch.runtime.entity_search import CollectionPeople


class EntitySearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.folder.cleanup)
        cls.path = Path(cls.folder.name) / 'entities.sqlite3'
        cls.books = {'a': 'A biography', 'b': 'Other biographies'}
        entries = [
            ('a', 'Terrence J. Sejnowski is an author.', 'Terrence J. Sejnowski'),
            ('a', 'Terry Sejnowski studied vision.', 'Terry Sejnowski'),
            ('a', 'Unrelated material. ' * 85 + 'T. J. Sejnowski studied vision.', 'T. J. Sejnowski'),
            ('a', 'Vladimir Voevodsky contributed to mathematics.', 'Vladimir Voevodsky'),
            ('a', 'Jane Smith wrote a book.', 'Jane Smith'),
            ('b', 'John Smith wrote a book.', 'John Smith'),
            ('b', 'Deep Learning is a technical subject.', 'Deep Learning'),
            ('b', 'Machine Learning is a technical subject.', 'Machine Learning'),
            ('a', 'A loop invariant remains true.', None),
        ]
        cls.rows = [dict(id=str(n), text=text, book_key=key, page=n+1, pages=[n+1],
                         book=cls.books[key], contributor='', questions=[])
                    for n,(key,text,_) in enumerate(entries)]
        spans = [[(text.index(name), text.index(name)+len(name), 'PERSON', name)] if name else []
                 for _,text,name in entries]
        build(cls.path, cls.books, cls.rows, 'digest', spans, {})

    def setUp(self):
        idx = self.index = CollectionIndex.__new__(CollectionIndex)
        idx.rows, idx.books = self.rows, self.books
        idx.prepare_search()
        idx.people = CollectionPeople(self.path, 'digest')

    def test_entity_and_semantic_ranking_use_the_same_passages(self):
        semantic = self.index.semantic = Mock()
        scores = [(.1, 0), (.2, 0), (.95, 0)] + [(1., 0)] * 6
        semantic.search.return_value = scores
        q = 'What did Terrence J. Sejnowski study?'
        hits = self.index.search(q, k=5)
        self.assertEqual({r['id'] for r in hits}, {'0', '1', '2'})
        self.assertEqual(hits[0]['id'], '2')
        self.assertEqual(hits[0]['cosine'], .95)
        self.assertIn('T. J. Sejnowski', hits[0]['excerpt'])
        self.assertEqual(set(semantic.search.call_args.args[1]), {0, 1, 2})
        for hit in hits:
            self.assertEqual(hit['entity'], 'Terrence J. Sejnowski')
            self.assertEqual(hit['excerpt'], self.rows[int(hit['id'])]['text'][
                hit['source_char_start']:hit['source_char_end']])

    def test_typo_and_ambiguity_stop_before_generation(self):
        backend = Mock(backend='ollama', model='test')
        backend.models.return_value = [{'name': 'test'}]
        client = EvidenceClient(self.index, backend=backend, logs=self.folder.name)
        self.index.semantic = Mock()
        for mode in ('quote', 'contextual'):
            typo = reading_response(client.ask('What did Sejnoswki study?', mode=mode))
            self.assertEqual(typo['suggested_question'], 'What did Sejnowski study?')
            result = reading_response(client.ask('Who is J. Smith?', mode=mode))
            self.assertEqual(result['status'], 'clarification')
            self.assertEqual(result['sources'], [])
            self.assertCountEqual(result['suggested_questions'], ['Who is Jane Smith?', 'Who is John Smith?'])
        backend.chat.assert_not_called()
        self.index.semantic.search.assert_not_called()

    def test_scoped_lookup_and_no_vectors(self):
        for book, expected in [('a', 'Jane Smith'), ('b', 'John Smith')]:
            hits = self.index.search('Who is Smith?', book)
            self.assertEqual([r['entity'] for r in hits], [expected])
            self.assertEqual(hits[0]['book_key'], book)
        self.assertEqual(self.index.search('Who is Sejnowski?', 'b'), [])
        with self.assertRaises(ValueError):
            self.index.search('Who is Smith?', 'unknown')

    def test_technical_questions_and_missing_or_stale_index(self):
        for question in ('What is Deep Learning?', 'What is a loop invariant?'):
            people = self.index.people
            actual = self.index.search(question)
            self.index.people = None
            self.assertEqual(actual, self.index.search(question))
            self.index.people = people
        self.index.people = CollectionPeople(self.path, 'wrong')
        self.assertTrue(self.index.search('What is a loop invariant?'))
        self.assertIsNone(self.index.people.all_names)

    def test_embedding_failure_keeps_entity_hits(self):
        self.index.semantic = Mock()
        self.index.semantic.search.side_effect = RuntimeError('offline')
        hits = self.index.search('Who is Sejnowski?')
        self.assertEqual(hits[0]['id'], '0')
        self.assertTrue(all('Sejnowski' in row['excerpt'] for row in hits))

    def test_contribution_prefers_body_over_matching_title(self):
        self.index.rows = [dict(row) for row in self.rows]
        self.index.rows[0]['text'] = 'A biography of vision. Terrence J. Sejnowski is an author.'
        self.index.prepare_search()
        self.index.semantic = Mock()
        self.index.semantic.search.return_value = [(.96, 0), (.66, 0), (.3, 0)] + [(0., 0)] * 6
        self.assertEqual(self.index.search('Who is Sejnowski?')[0]['id'], '0')
        self.assertEqual(self.index.search('What did Sejnowski study about vision?')[0]['id'], '1')
