"""Contracts for the independent reading and research launchers."""
from contextlib import contextmanager
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
import json
import re
import subprocess
import sys
from threading import Thread
import unittest
from unittest.mock import Mock
from urllib.parse import urljoin

from applications.end_user.book_chat import main as chat
from applications.research.evidence import main as evidence
from applications.shared.web import make_handler


@contextmanager
def connection(role, files):
    client = Mock()
    client.ask.return_value = {
        'answer': 'Test', 'sources': [], 'question': 'Example?', 'status': 'excerpts_only',
        'trace': [{'stage': 'draft', 'request': {'model': 'private'}},
                  {'stage': 'quote_candidates', 'candidates': [{'quote': 'Example'}]}],
        'claims': [], 'model_digest': 'internal',
    }
    handler = make_handler(client, files, role)
    with ThreadingHTTPServer(('127.0.0.1', 0), handler) as server:
        thread = Thread(target=server.serve_forever, kwargs={'poll_interval': 0.02})
        thread.start()
        conn = HTTPConnection('127.0.0.1', server.server_port, timeout=5)
        try:
            yield conn
        finally:
            conn.close()
            server.shutdown()
            thread.join()


class ApplicationRoles(unittest.TestCase):
    def test_independent_web_assets_and_response_fields(self):
        cases = [
            ('book_chat', chat.FILES, '/chat', ('/', '/app.js', '/app.css')),
            ('evidence', evidence.FILES, '/', ('/chat', '/chat.js', '/chat.css')),
        ]
        for role, files, page, excluded in cases:
            with self.subTest(role=role), connection(role, files) as conn:
                conn.request('GET', page)
                html = conn.getresponse().read().decode()
                assets = [urljoin(page, path) for path in re.findall(r'(?:href|src)="([^"]+)"', html)]
                self.assertIn('/answers.js', assets)
                self.assertEqual(set(assets), set(files) - {page})
                for route in [*assets, *excluded]:
                    conn.request('GET', route)
                    response = conn.getresponse()
                    self.assertEqual(response.status, 404 if route in excluded else 200)
                    response.read()
                conn.request('POST', '/api/ask', '{"question":"Example?"}',
                             {'Content-Type': 'application/json'})
                data = json.load(conn.getresponse())
                if role == 'book_chat':
                    self.assertEqual(data['candidates'], [{'quote': 'Example'}])
                    self.assertFalse({'trace', 'claims', 'model_digest'} & data.keys())
                else:
                    self.assertEqual(data['trace'][0]['stage'], 'draft')

    def test_readers_import_without_research_or_training(self):
        code = """
import sys
from applications.end_user.book_chat import main as chat
from applications.end_user.book_cli import main as cli
assert 'applications.research' not in sys.modules
assert 'applications.research.evidence.index' not in sys.modules
assert 'tokipona_torch.training' not in sys.modules
"""
        subprocess.run([sys.executable, '-S', '-c', code], check=True,
                       cwd=chat.ASSETS.parents[2])

    def test_cli_options_stay_with_their_reader(self):
        for module, required, excluded in [
            ('applications.end_user.book_cli.main', '--book', '--source'),
            ('applications.research.interview_cli.main', '--source', '--book'),
        ]:
            help_text = subprocess.check_output([sys.executable, '-S', '-m', module, '--help'],
                                                text=True, cwd=chat.ASSETS.parents[2])
            self.assertIn(required, help_text)
            self.assertNotIn(excluded, help_text)
