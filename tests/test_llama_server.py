"""Offline contracts for the Windows CPU server."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from distribution.build import add_engine, artifacts
from tokipona_torch.runtime.llama import local_server


class ServerTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.exe = self.root / 'llama-server.exe'
        self.exe.touch()
        self.gguf = self.root / 'reader.gguf'
        self.gguf.write_bytes(b'GGUF')

    def test_rejects_unpinned_engine(self):
        with self.assertRaisesRegex(ValueError, 'verified'):
            add_engine(None, self.exe)

    def test_server_only_packages_verified_gguf(self):
        model = self.root / 'model'
        model.mkdir()
        (model / 'model-Q8_0.gguf').write_bytes(b'GGUF')
        (model / 'model.safetensors').touch()
        from tokipona_torch.shared.collection import sha256
        import json
        (model / 'gguf_export.json').write_text(json.dumps(
            dict(format='Q8_0', gguf_sha256=sha256(self.gguf))))
        with patch('distribution.build.read_collection', return_value=({'name': 'demo'}, {}, [], 'hash')):
            files, _ = artifacts(self.root, model, server=True)
            self.assertIn('models/reader.gguf', files)
            self.assertFalse(any(p.endswith('safetensors') for p in files))
            (model / 'model-Q8_0.gguf').write_bytes(b'corrupted')
            with self.assertRaises(ValueError):
                artifacts(self.root, model, server=True)

    @patch('tokipona_torch.runtime.llama.subprocess.Popen')
    @patch('tokipona_torch.runtime.llama.LlamaInference.request')
    def test_private_cpu_process_and_structured_reply(self, request, launch):
        launch.return_value.poll.return_value = None
        request.side_effect = [
            dict(data=[dict(id='reader')]),
            dict(choices=[dict(finish_reason='stop', message=dict(content='{}'))]),
            dict(choices=[dict(finish_reason='length', message=dict(content='{'))])]
        with local_server(self.exe, self.gguf, 4) as backend:
            args = launch.call_args.args[0]
            self.assertEqual(args[args.index('--host') + 1], '127.0.0.1')
            self.assertEqual(args[args.index('--n-gpu-layers') + 1], '0')
            self.assertEqual(launch.call_args.kwargs['env']['LLAMA_API_KEY'], backend.key)
            self.assertNotIn(backend.key, args)
            data = dict(messages=[], options=dict(num_predict=32), format=dict(type='object'))
            self.assertTrue(backend.chat(data)['done'])
            body = request.call_args.args[1]
            self.assertEqual(body['response_format']['json_schema']['schema'], data['format'])
            self.assertEqual(body['max_tokens'], 32)
            self.assertFalse(backend.chat(data)['done'])
        launch.return_value.terminate.assert_called_once()
        launch.return_value.wait.assert_called_once()

    @patch('tokipona_torch.runtime.llama.subprocess.Popen')
    def test_startup_error(self, launch):
        launch.return_value.poll.return_value = 1
        with self.assertRaisesRegex(RuntimeError, 'exited during startup'):
            with local_server(self.exe, self.gguf, 4):
                self.fail('Server should not start')
        launch.return_value.wait.assert_called_once()
