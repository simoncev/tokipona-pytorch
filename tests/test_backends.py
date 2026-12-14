"""Backend selection and retrieval without a running Ollama service."""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from applications.shared.web import web_parser
from applications.shared.cli import cli_parser
from tokipona_torch.runtime.embeddings import configure_search, OllamaEmbeddings, TorchEmbeddings
from tokipona_torch.runtime.inference import complete_fields, inference, response_prefixes
from tokipona_torch.runtime.settings import Settings


def settings(*args, web=True):
    parser = web_parser('test', 0) if web else cli_parser('test')
    return Settings.load(parser.parse_args(args), web=web)


class BackendTests(unittest.TestCase):
    def test_defaults_and_alias(self):
        web, cli = settings(), settings(web=False)
        self.assertEqual((web.backend, web.embeddings), ('ollama', 'auto'))
        self.assertEqual((cli.backend, cli.embeddings), ('torch', 'off'))
        opts = settings('--ollama', 'http://localhost:9999')
        self.assertEqual(opts.embedding_host, 'http://localhost:9999')

    def test_profile_and_overrides(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'reader.toml'
            path.write_text('[inference]\nbackend="torch"\nmodel_dir="weights"\nthreads=2\n'
                            '[embeddings]\nbackend="torch"\nmodel="encoder"\n')
            opts = settings('--config', str(path), '--threads', '3')
            self.assertEqual(opts.model_dir, path.parent.resolve() / 'weights')
            self.assertEqual(opts.threads, 3)
            self.assertEqual(Path(opts.embedding_model), path.parent.resolve() / 'encoder')
            path.write_text('[embeddings]\nmodle="x"')
            with self.assertRaisesRegex(ValueError, 'embeddings'):
                settings('--config', str(path))

    def test_invalid(self):
        for flag, value in [('--embedding-host', 'https://example.org'),
                            ('--threads', '0'), ('--embeddings', 'torch')]:
            with self.subTest(flag=flag), self.assertRaises(ValueError):
                settings(flag, value)

    def test_no_service(self):
        index = SimpleNamespace(semantic=None)
        with patch('tokipona_torch.runtime.ollama_api.LocalAPI.call', side_effect=OSError) as call:
            configure_search(index, settings('--embeddings', 'off'), None)
            call.assert_not_called()
            configure_search(index, settings(), None)
            self.assertIsNone(index.semantic)
            with self.assertRaisesRegex(ValueError, 'initialize embeddings'):
                configure_search(index, settings('--embeddings', 'ollama'), None)

    def test_separate_endpoints(self):
        opts = settings('--embedding-host', 'http://localhost:8080', '--model', 'reader:1',
                        '--embedding-model', 'encoder:1', '--threads', '2')
        index = SimpleNamespace()
        backend = inference(opts)
        with patch('tokipona_torch.runtime.ollama_api.LocalAPI.call', side_effect=[
            {'models': [{'name': 'encoder:1', 'digest': 'abc'}]}, {'embeddings': [[1, 2]]},
            {'message': {'content': 'answer'}}]) as call:
            configure_search(index, opts, lambda _, provider: provider)
            self.assertEqual(index.semantic.api.host, opts.embedding_host)
            self.assertEqual(backend.api.host, opts.host)
            self.assertEqual(backend.answer([], 5), 'answer')
            body = call.call_args.args[1]
            self.assertEqual(body['model'], 'reader:1')
            self.assertEqual(body['options']['num_thread'], 2)
            self.assertEqual(body['options']['num_gpu'], 0)

    def test_quote_choices_include_abstention(self):
        schema = {'properties': {'quote_id': {'enum': ['Q1', 'NONE']}}}
        self.assertEqual(response_prefixes(schema), ['{"quote_id":"Q1"}', '{"quote_id":"NONE"}'])

    def test_contextual_choices(self):
        schema = {'properties': {'citations': {'items': {'enum': ['S1', 'S2']}}}}
        choices = response_prefixes(schema)
        self.assertEqual(len(choices), 4)
        self.assertIn('{"citations":[],"answer":"', choices)
        selected = '{"citations":["S2"],"answer":"'
        self.assertEqual(complete_fields(selected + 'text', choices), selected + 'text"}')
        self.assertEqual(complete_fields(selected + 'text","extra":1}', choices), selected + 'text"}')

    def test_model_flags(self):
        with self.assertRaisesRegex(ValueError, 'model-dir'):
            settings('--backend', 'torch', '--model', 'reader')
        with self.assertRaisesRegex(ValueError, 'Ollama'):
            settings('--backend', 'ollama', '--model-dir', 'weights')

    def test_vector_width_cache_and_shortlist(self):
        from tokipona_torch.runtime.semantic_index import SemanticIndex, FullBookVectors
        index = SimpleNamespace(rows=[dict(text='first'), dict(text='second')], fingerprint='sample')
        with TemporaryDirectory() as tmp:
            for model, width in [('a', 2), ('b', 2), ('c', 3)]:
                api = Mock()
                api.call.side_effect = lambda route, body=None: (
                    {'models': [dict(name=model, digest='same')]} if body is None else
                    {'embeddings': [[1] * width for _ in body['input']]})
                provider = OllamaEmbeddings(api, model)
                vec = SemanticIndex(index, provider, tmp)
                self.assertEqual(vec.vectors.shape, (2, width))
                with patch.object(provider, 'encode', side_effect=AssertionError):
                    SemanticIndex(index, provider, tmp)
                short = FullBookVectors(index, provider, tmp, background=False)
                results = short.search('test', [1])
                self.assertIsNone(results[0][0])
                self.assertAlmostEqual(results[1][0], 1, places=5)
                with self.assertRaises(ValueError):
                    vec.validate([[0] * width], 1)
            self.assertEqual(len(list(Path(tmp).glob('*.npy'))), 3)

    def test_local_encoder(self):
        try:
            from transformers import BertConfig, BertModel, BertTokenizerFast
        except ImportError:
            self.skipTest('Optional PyTorch encoder dependencies unavailable')
        with TemporaryDirectory() as tmp:
            vocab = Path(tmp) / 'vocab.txt'
            vocab.write_text('[PAD]\n[UNK]\n[CLS]\n[SEP]\n[MASK]\none\ntwo\n')
            tokenizer = BertTokenizerFast(vocab_file=str(vocab))
            tokenizer.save_pretrained(tmp)
            BertModel(BertConfig(vocab_size=len(tokenizer), hidden_size=12, num_hidden_layers=1,
                                 num_attention_heads=2, intermediate_size=24,
                                 max_position_embeddings=32)).save_pretrained(tmp)
            encoder = TorchEmbeddings(tmp, 1)
            vectors = encoder.encode(['one', 'two one'])
            self.assertEqual(vectors.shape, (2, 12))
            self.assertFalse((vectors[0] == vectors[1]).all())
            self.assertLess(abs(vectors[0] - encoder.encode(['one'])[0]).max(), 1e-5)
