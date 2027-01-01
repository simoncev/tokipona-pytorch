"""Installer checks with a tiny synthetic release and no external services."""
import json
from pathlib import Path
import subprocess
import tomllib
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from distribution.build import artifacts, reader_files, WEIGHTS
from distribution.install import install, safe_name, verify
from tokipona_torch.shared.collection import sha256
from tokipona_torch.shared.paths import ROOT


class DistributionTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.source = Path(tmp.name).resolve()
        self.target = self.source / 'new reader'

    def release(self, name='app/example.txt', https=False):
        (self.source / 'python').mkdir()
        (self.source / 'python/python.exe').write_bytes(b'fixture')
        (self.source / 'install.py').write_text('# fixture')
        with ZipFile(self.source / 'reader.zip', 'w') as archive:
            archive.writestr(name, 'contents')
            if https:
                archive.write(ROOT / 'config/server.toml', 'server.toml')
        files = {name: sha256(self.source / name)
                 for name in ('reader.zip', 'python/python.exe', 'install.py')}
        info = dict(format=1, files=files, version='test', collection=dict(books=1))
        if https:
            info['edition'] = 'https'
        (self.source / 'manifest.json').write_text(json.dumps(info))

    def test_public_install_reprompts_and_writes_domain(self):
        self.release(https=True)
        answers = ['', '3', '1', 'https://bad.example', 'bad.example:443', ' Books.Example.org ']
        with patch('builtins.input', side_effect=answers), patch('distribution.install.subprocess.run') as run, \
                patch('distribution.install.sys.stdin.isatty', return_value=True), \
                patch('distribution.install.getpass.getpass', return_value='test-only-key'):
            install(self.source, self.target)
        settings = tomllib.loads((self.target / 'server.toml').read_text())
        self.assertEqual(settings['runpod'], dict(endpoint_id='d9aiy49ejad3iy', api_key='test-only-key'))
        self.assertNotIn('test-only-key', str(run.call_args.args))
        self.assertEqual(settings['server'], dict(domain='books.example.org', port=3000, threads=4))
        self.assertEqual(settings['https'], dict(enabled=True, provider='letsencrypt'))
        self.assertNotIn('--offline-check', run.call_args.args[0])

    def test_private_install_defers_discovery_without_domain_prompt(self):
        self.release(https=True)
        with patch('builtins.input', side_effect=['2']), patch('distribution.install.subprocess.run') as run, \
                patch('distribution.install.getpass.getpass', return_value=''):
            install(self.source, self.target)
        settings = tomllib.loads((self.target / 'server.toml').read_text())
        self.assertEqual(settings['runpod']['api_key'], '')
        self.assertEqual(settings['server']['domain'], 'auto')
        self.assertEqual(settings['https'], dict(enabled=True, provider='tailscale'))
        self.assertIn('--offline-check', run.call_args.args[0])

    def test_cancelled_public_prompt_leaves_no_installation(self):
        self.release(https=True)
        with patch('builtins.input', side_effect=['1', EOFError]), self.assertRaises(EOFError):
            install(self.source, self.target)
        self.assertFalse(self.target.exists())

    def test_reader_boundary(self):
        files = set(reader_files())
        self.assertIn('applications/end_user/book_chat/chat.js', files)
        self.assertIn('applications/end_user/book_cli/main.py', files)
        self.assertIn('applications/shared/answers.js', files)
        for path in files:
            self.assertTrue((ROOT / path).is_file(), path)
            self.assertNotRegex(path, r'training|research|protocols|archive|\.ts$|\.ps1$')

    def test_artifact_selection(self):
        model = self.source / 'model'
        model.mkdir()
        for name in (*WEIGHTS, 'deployment.json', 'private.txt'):
            (model / name).write_text('fixture')
        source = self.source / 'book.pdf'
        source.write_bytes(b'book')
        with patch('distribution.build.read_collection',
                   return_value=({'name': 'demo'}, {'book': source}, [], 'digest')):
            files, metadata = artifacts(self.source, model)
            self.assertEqual(metadata['books'], 1)
            self.assertEqual(set(p.name for p in files.values()),
                             {*WEIGHTS, 'book.pdf', 'manifest.json', 'passages.jsonl'})
            (model / 'model.safetensors').unlink()
            with self.assertRaisesRegex(ValueError, 'model.safetensors'):
                artifacts(self.source, model)

    def test_windows_paths(self):
        for path in ('../escape', '/root', 'C:relative', 'a\\b', 'b/../c', 'a/CON.txt',
                     'book:stream', 'foo./child', 'dir//alias'):
            with self.subTest(path=path), self.assertRaises(ValueError):
                safe_name(path)

    def test_tamper(self):
        self.release()
        (self.source / 'reader.zip').write_bytes(b'bad')
        with self.assertRaisesRegex(ValueError, 'Checksum mismatch'):
            verify(self.source)

    def test_archive_cannot_escape(self):
        self.release('../../escape')
        with self.assertRaises(ValueError):
            install(self.source, self.target)
        self.assertFalse((self.source / 'escape').exists())
        self.assertFalse(self.target.exists())

    def test_failed_probe_leaves_no_installation(self):
        self.release()
        before = set(self.source.iterdir())
        with patch('distribution.install.subprocess.run', side_effect=subprocess.CalledProcessError(1, 'cli')):
            with self.assertRaises(subprocess.CalledProcessError):
                install(self.source, self.target)
        self.assertEqual(before, set(self.source.iterdir()))

    def test_install_and_refuse_overwrite(self):
        self.release()
        with patch('distribution.install.subprocess.run') as probe:
            install(self.source, self.target)
            probe.assert_called_once()
        installed = self.target / 'app/example.txt'
        self.assertEqual(installed.read_text(), 'contents')
        installed.write_text('local changes')
        with self.assertRaises(FileExistsError):
            install(self.source, self.target)
        self.assertEqual(installed.read_text(), 'local changes')
