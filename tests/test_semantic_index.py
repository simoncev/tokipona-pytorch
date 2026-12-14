import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from tokipona_torch.runtime.semantic_index import SemanticIndex, MODEL


class FakeEmbeddings:
    def __init__(self):
        self.inputs = []
        self.digest = 'first'

    def call(self, path, body=None):
        if path == '/api/tags':
            return {'models': [{'name': MODEL, 'digest': self.digest}]}
        assert path == '/api/embed' and body['model'] == MODEL
        self.inputs.extend(body['input'])
        return {'embeddings': [([0, 2] if 'answer' in s else [3, 0]) + [0]*382
                               for s in body['input']]}


class RetrievalTests(unittest.TestCase):
    def test_cache_scope_and_late_match(self):
        index = SimpleNamespace(fingerprint='book', rows=[
            dict(text='filler ' * 210 + 'answer', questions=['excluded']),
            dict(text='unrelated')])
        api = FakeEmbeddings()
        with TemporaryDirectory() as tmp:
            SemanticIndex(index, api, tmp)
            self.assertNotIn('excluded', ' '.join(api.inputs))
            api.inputs.clear()
            cached = SemanticIndex(index, api, tmp)
            best, other = cached.search('answer')
            self.assertEqual(api.inputs, ['answer'])
            self.assertEqual(best[0], 1)
            self.assertGreater(best[1], 0)
            self.assertEqual(other[0], 0)
            api.digest = 'replacement'
            SemanticIndex(index, api, tmp)
            index.fingerprint = 'changed'
            SemanticIndex(index, api, tmp)
            self.assertEqual(len(list(Path(tmp).glob('*.npy'))), 3)
