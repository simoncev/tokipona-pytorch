import json
from pathlib import Path
import tempfile
import threading
import unittest
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer

from applications.research.evidence.index import EvidenceIndex
from tokipona_torch.runtime.book_engine import EvidenceClient, validate_claims, quote_candidates, unpack_draft
from applications.server import make_handler
from tokipona_torch.runtime.collection import CollectionIndex
from tokipona_torch.runtime.entity_search import CollectionPeople
from scripts.build_entity_index import build as build_entities

QUOTE='This name gave us the word algorithm.'
SOURCE=dict(id='origin',book='Example',book_key='example',pages=[8],contributor='',excerpt=QUOTE,score=3)


class QuoteBoundaryTests(unittest.TestCase):
    def test_curly_quoted_sentence_can_be_selected_independently(self):
        sentence = '\u201cAn invariant holds before every iteration.\u201d'
        source = dict(SOURCE, excerpt='We begin with a definition. ' + sentence)
        candidates = quote_candidates([source], 'What is an invariant?')
        self.assertEqual(candidates[0]['quote'], sentence)


class FakeIndex:
    fingerprint='test'
    def search(self,question,book='',k=3):
        return [SOURCE]


class IdentityTests(unittest.TestCase):
    def setUp(self):
        self.index = CollectionIndex.__new__(CollectionIndex)
        self.index.books = {'a': 'Book A', 'b': 'Book B'}
        self.index.rows = [
            dict(id=str(i), book_key=key, book=self.index.books[key], text=text,
                 questions=[], contributor='', pages=[i+1], page=i+1)
            for i,(key,text) in enumerate([
                ('a', 'Vladimir Voevodsky was a mathematician.'),
                ('a', 'Notes 15. Sejnowski and colleagues. Sejnowski, T.'),
                ('a', 'Names: Sejnowski, Terrence J. (Terrence Joseph), author.'),
                ('b', 'Another name is Anna Sejnowska.'),
                ('a', 'Terrence J. Sejnowski studies neuroscience.'),
                ('a', 'Terry Sejnowski studies vision.'),
                ('a', 'The editor is responsible for the book.'),
                ('a', 'The editor is speaking.'),
            ])]
        self.index.prepare_search()
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / 'index.sqlite3'
        names = [None, 'Sejnowski', None, 'Anna Sejnowska', 'Terrence J. Sejnowski',
                 'Terry Sejnowski', None, None]
        spans = []
        for row, name in zip(self.index.rows, names, strict=True):
            start = row['text'].index(name) if name else 0
            spans.append([(start, start + len(name), 'PERSON', name)] if name else [])
        build_entities(path, self.index.books, self.index.rows, 'test', spans, {})
        self.index.people = CollectionPeople(path, 'test')

    def ask(self, question, replies, mode='contextual'):
        api = FakeAPI(replies)
        with tempfile.TemporaryDirectory() as temp:
            result = EvidenceClient(self.index, api, temp).ask(question, 'test:latest', book='a', mode=mode)
        return result, api.calls

    def test_typo_suggests_only_within_selected_book(self):
        for mode in ('quote', 'contextual'):
            result, calls = self.ask('Who is Sejnowsky?', [], mode)
            self.assertEqual(calls, [])
            self.assertEqual(result['sources'], [])
            self.assertEqual(result['suggested_question'], 'Who is Sejnowski?')
        _, choices = self.index.retrieve('Who is Sejnowsky?')
        self.assertCountEqual(choices['suggested_questions'], ['Who is Sejnowski?', 'Who is Sejnowska?'])

    def test_no_name_obligation_for_ordinary_questions(self):
        for question in ('Who is responsible?', 'Who is speaking?', 'Who is the author?'):
            result, calls = self.ask(question, [dict(answer='The editor.', citations=['S1'])])
            self.assertEqual(result['status'], 'contextual')
            self.assertNotIn('Include the requested name', calls[0]['messages'][0]['content'])

    def test_no_heuristic_when_index_is_missing(self):
        self.index.people = None
        result, calls = self.ask('Who is Sejnowsky?', [])
        self.assertEqual(calls, [])
        self.assertEqual(result['status'], 'excerpts_only')
        self.assertNotIn('suggested_question', result)
        result, calls = self.ask('Who is responsible?', [dict(answer='The editor.', citations=['S1'])])
        self.assertEqual(result['status'], 'contextual')

    def test_full_name_validation_accepts_alias_and_rejects_unrelated_name(self):
        for question in ('Who was Terrence J. Sejnowski?', 'who is terrence j. sejnowski?'):
            result, _ = self.ask(question, [dict(answer='Vladimir Voevodsky.', citations=['S1'])])
            self.assertEqual(result['status'], 'excerpts_only')
            result, _ = self.ask(question, [dict(answer='Terry Sejnowski studies vision.', citations=['S1'])])
            self.assertEqual(result['status'], 'contextual')

    def test_name_requires_matching_evidence_and_response(self):
        result, _ = self.ask('Who is Sejnowski?', [dict(answer='Vladimir Voevodsky', citations=['S1'])])
        self.assertEqual(result['status'], 'excerpts_only')
        self.assertNotIn('Voevodsky', result['answer'])
        self.assertEqual(result['sources'][0]['id'], '2')
        self.assertTrue(all('Sejnowski' in s['excerpt'] for s in result['sources']))
        result, _ = self.ask('Who is Sejnowski?', [dict(answer='Terrence J. Sejnowski is the author.', citations=['S1'])])
        self.assertEqual(result['status'], 'contextual')


class FakeAPI:
    def __init__(self, replies):
        self.replies=iter(replies)
        self.calls=[]
    def call(self,path,body=None):
        if path=='/api/tags':
            return dict(models=[dict(name='test:latest',digest='abc')])
        self.calls.append(body)
        return dict(done=True,done_reason='stop',message=dict(content=json.dumps(next(self.replies))))


def draft(quote=QUOTE):
    return dict(answerable=True,claims=[dict(text='This name gave us the word algorithm.',source_id='origin',quote=quote)])


class EvidenceTests(unittest.TestCase):
    def test_context_focus_uses_definition_with_its_actual_label(self):
        index = FakeIndex()
        definition = 'Assembly language is a symbolic representation of machine code.'
        index.search = lambda *args, **kwargs: [
            dict(SOURCE, excerpt='Assembly language is then run through an assembler.'),
            dict(SOURCE, id='definition', excerpt='2.3 Assembly Language ' + definition)]
        api = FakeAPI([dict(answer=definition, citations=['S2'])])
        with tempfile.TemporaryDirectory() as temp:
            result = EvidenceClient(index, api, temp).ask(
                'What is assembly language?', model='test:latest', mode='contextual')
        self.assertIn('Relevant wording from [S2]: ' + definition, api.calls[0]['messages'][1]['content'])
        self.assertEqual(result['citations'], {'S2': 'definition'})

    def test_context_rejects_repeated_sentences_and_partial_loops(self):
        phrase = 'The language can be used to generate machine code for a particular target machine'
        for answer in ('It represents machine code. It represents machine code.',
                       phrase + '. Another sentence. ' + phrase + ' and the resulting'):
            api = FakeAPI([dict(answer=answer, citations=['S1'])])
            with tempfile.TemporaryDirectory() as temp:
                result = EvidenceClient(FakeIndex(), api, temp).ask(
                    'What is assembly language?', model='test:latest', mode='contextual')
            self.assertEqual(result['status'], 'excerpts_only')
            self.assertNotIn(answer, result['answer'])
            self.assertEqual(result['sources'], [SOURCE])

    def test_context_uses_every_excerpt_and_maps_citations(self):
        index=FakeIndex()
        index.source_limit=5
        sources=[dict(SOURCE,id=f'book-{i}',excerpt=f'Passage {i}. '+QUOTE) for i in range(5)]
        index.search=lambda question,book,k: sources[:k]
        api=FakeAPI([dict(answer='Combined explanation.',citations=['S2','S5'])])
        with tempfile.TemporaryDirectory() as temp:
            r=EvidenceClient(index,api,temp).ask('Origin?',model='test:latest',mode='contextual')
        self.assertEqual(r['status'],'contextual')
        self.assertEqual(r['citations'],{'S2':'book-1','S5':'book-4'})
        self.assertEqual(len(api.calls),1)
        for source in sources:
            self.assertIn(source['excerpt'],api.calls[0]['messages'][1]['content'])

    def test_context_rejects_missing_and_unknown_citations(self):
        for ids in ([],['S9']):
            api=FakeAPI([dict(answer='Unsupported text',citations=ids)])
            with tempfile.TemporaryDirectory() as temp:
                r=EvidenceClient(FakeIndex(),api,temp).ask('Origin?',model='test:latest',mode='contextual')
            self.assertEqual(r['status'],'excerpts_only')
            self.assertNotIn('Unsupported text',r['answer'])

    def test_selection_copies_quote_from_source_not_generated_text(self):
        selected=unpack_draft(dict(quote_id='Q1'),[dict(quote_id='Q1',source_id='origin',quote=QUOTE)])
        self.assertEqual(selected['claims'][0]['text'],QUOTE)
        self.assertEqual(selected['claims'][0]['quote'],QUOTE)

    def test_question_sentences_are_not_answer_candidates(self):
        source=dict(SOURCE,excerpt='Who named it? Al-Khwarizmi supplied the name algorithm.')
        candidates=quote_candidates([source],'Who named the algorithm?')
        self.assertTrue(candidates)
        self.assertTrue(all('?' not in c['quote'] for c in candidates))

    def test_math_notation_dots_do_not_break_a_definition(self):
        source=dict(SOURCE,excerpt='Definition 3.4 For a and b, gcd.a;b/ is the largest number dividing both. We use it to reduce fractions.')
        candidates=quote_candidates([source],'What is gcd?')
        self.assertTrue(any('gcd.a;b/ is the largest number dividing both.' in c['quote'] for c in candidates))

    def test_new_numbers_and_unrelated_content_are_rejected(self):
        for answer in ('This name gave us the word algorithm in 1900.', 'Alan Turing invented a computer in England.'):
            value=draft()
            value['claims'][0]['text']=answer
            with self.assertRaises(ValueError):
                validate_claims(value,[SOURCE])

    def test_fabricated_quote_and_unknown_source_are_rejected(self):
        for value in [draft('Alan Turing invented this word.'),
                      dict(answerable=True,claims=[dict(text='Answer',source_id='fake',quote=QUOTE)])]:
            with self.assertRaises(ValueError):
                validate_claims(value,[SOURCE])

    def test_valid_quote_does_not_bypass_semantic_rejection(self):
        api=FakeAPI([draft(),dict(verdict='unsupported',reason='Wrong name'),
                     draft(),dict(verdict='uncertain',reason='Not enough evidence')])
        with tempfile.TemporaryDirectory() as temp:
            r=EvidenceClient(FakeIndex(),api,temp).ask('Origin?',model='test:latest')
            self.assertEqual(r['status'],'unverified')
            self.assertEqual(r['answer'],QUOTE)
            self.assertEqual(len(api.calls),4)
            self.assertFalse(r['claims'])
            self.assertEqual(len(list(Path(temp).glob('*.json'))),1)

    def test_success_preserves_exact_prompts_and_uses_fresh_contexts(self):
        api=FakeAPI([draft(),dict(verdict='supported',reason='Matches')])
        with tempfile.TemporaryDirectory() as temp:
            r=EvidenceClient(FakeIndex(),api,temp).ask('Origin?',model='test:latest')
        self.assertEqual(r['status'],'source_selected')
        self.assertEqual(len(api.calls),2)
        self.assertTrue(all(len(c['messages'])==2 for c in api.calls))
        self.assertEqual(r['model_digest'],'abc')

    def test_attribution_reaches_draft_revision_and_both_reviews(self):
        for mode in ('quote','explain'):
            with self.subTest(mode=mode):
                index=FakeIndex()
                index.search=lambda *args,**kwargs: [dict(SOURCE,
                    book='Living by the Code',contributor='Britt Barak')]
                api=FakeAPI([draft(),dict(verdict='unsupported',reason='Revise'),
                             draft(),dict(verdict='supported',reason='Supported')])
                with tempfile.TemporaryDirectory() as temp:
                    result=EvidenceClient(index,api,temp).ask('Origin?',model='test:latest',mode=mode)
                self.assertEqual(len(api.calls),4)
                for call in api.calls:
                    prompt=call['messages'][1]['content']
                    self.assertIn('Book: Living by the Code',prompt)
                    self.assertIn('Contributor: Britt Barak',prompt)
                    self.assertIn('PDF pages: 8',prompt)
                    self.assertIn('SOURCE origin',prompt)
                self.assertIn('Q1 (SOURCE origin):',api.calls[0]['messages'][1]['content'])
                self.assertEqual(result['status'],'source_selected' if mode=='quote' else 'model_checked')

    def test_missing_quote_revises_once_then_returns_excerpts(self):
        api=FakeAPI([draft('Fabricated quotation about Turing.'),draft('Another fabricated quotation.')])
        with tempfile.TemporaryDirectory() as temp:
            r=EvidenceClient(FakeIndex(),api,temp).ask('Origin?',model='test:latest')
        self.assertEqual(r['status'],'excerpts_only')
        self.assertEqual(len(api.calls),2)

    def test_no_retrieval_never_calls_generation(self):
        index=FakeIndex()
        index.search=lambda *args,**kwargs: []
        api=FakeAPI([])
        with tempfile.TemporaryDirectory() as temp:
            r=EvidenceClient(index,api,temp).ask('xyz',model='test:latest')
        self.assertEqual(r['status'],'excerpts_only')
        self.assertFalse(api.calls)

    def test_index_excludes_unreferenced_reserved_sources(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)
            row=dict(split='train',approved_for_training=True,evidence_ids=['allowed'],
                     book='Example',book_key='example',messages=[dict(content='What is algorithm?'),dict(content='TARGET NEVER INDEXED')])
            (p/'train.jsonl').write_text(json.dumps(row)+'\n',encoding='utf-8')
            evidence=[dict(evidence_id='allowed',source_text='An algorithm is a finite procedure.',pdf_page=3),
                      dict(evidence_id='reserved',source_text='SECRET HELDOUT PASSAGE',split='test')]
            (p/'evidence.jsonl').write_text('\n'.join(map(json.dumps,evidence)),encoding='utf-8')
            index=EvidenceIndex(p)
            self.assertEqual([r['id'] for r in index.rows],['allowed'])
            self.assertNotIn('target',index.counts[0])
            self.assertTrue(index.search('algorithm',book='example'))
            from unittest.mock import Mock
            index.semantic=Mock()
            index.semantic.search.return_value=[(.81, 0)]
            hit=index.search('recipe', book='example')[0]
            self.assertEqual(hit['cosine'], .81)
            self.assertEqual(hit['bm25'], 0)
            index.semantic.search.side_effect=RuntimeError('offline')
            self.assertIsNone(index.search('algorithm')[0]['cosine'])
            self.assertEqual(index.search('recipe'), [])
            with self.assertRaises(ValueError):
                index.search('algorithm',book='fake')

    def test_both_frontends_are_served_from_their_application_folders(self):
        from applications.server import ASSETS, __version__
        with ThreadingHTTPServer(('127.0.0.1', 0), make_handler(object())) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            conn = HTTPConnection('127.0.0.1', server.server_port)
            try:
                for prefix, folder, stem in [('/chat', 'book_chat', 'chat'), ('/app', 'evidence', 'evidence')]:
                    for suffix in ['.html', '.css', '.js']:
                        route = ('/' if folder == 'evidence' else '/chat') if suffix == '.html' else prefix + suffix
                        conn.request('GET', route)
                        response = conn.getresponse()
                        self.assertEqual(response.status, 200)
                        group = 'research' if folder == 'evidence' else 'end_user'
                        expected = (ASSETS/group/folder/(stem+suffix)).read_bytes()
                        if suffix == '.html':
                            self.assertIn(b'{{version}}', expected)
                            expected = expected.replace(b'{{version}}', __version__.encode())
                        self.assertEqual(response.read(), expected)
            finally:
                conn.close()
                server.shutdown()

    def test_http_rejects_cross_origin_and_non_json_posts(self):
        server=ThreadingHTTPServer(('127.0.0.1',0),make_handler(object()))
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        try:
            conn=HTTPConnection('127.0.0.1',server.server_port)
            conn.request('POST','/api/ask',body='{}',headers={
                'Content-Type':'application/json','Origin':'https://untrusted.example'})
            response=conn.getresponse()
            self.assertEqual(response.status,403)
            response.read()
            conn.request('POST','/api/ask',body='{}',headers={'Content-Type':'text/plain'})
            response=conn.getresponse()
            self.assertEqual(response.status,415)
            response.read()
            conn.request('GET','/../../README.md')
            response=conn.getresponse()
            self.assertEqual(response.status,404)
            response.read()
            conn.close()
        finally:
            server.shutdown()
            server.server_close()


if __name__=='__main__':
    unittest.main()
