"""Reverse proxy boundary and HTTPS packaging contracts."""
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from unittest.mock import Mock

from applications.end_user.book_chat.https_server import proxy_environment
from applications.shared.web import make_handler
from distribution.build import add_caddy, build


class HttpsTests(unittest.TestCase):
    def test_domain_and_package_validation(self):
        for domain in ('http://example.org', 'example.org:443', 'bad\nsite.org', '127.0.0.1'):
            with self.subTest(domain=domain), self.assertRaises(ValueError):
                proxy_environment(domain, 3000, 'unused', 'unused')
        with TemporaryDirectory() as tmp:
            file = Path(tmp) / 'wrong.zip'
            file.write_bytes(b'invalid')
            with self.assertRaisesRegex(ValueError, 'verified Caddy'):
                add_caddy(None, file)
            with self.assertRaisesRegex(ValueError, 'llama-zip'):
                build(None, None, None, caddy_zip=file)

    def test_only_authenticated_proxy_can_reach_reader(self):
        client = Mock()
        client.ask.return_value = dict(answer='OK', trace=[])
        handler = make_handler(client, {}, 'book_chat', proxy_origin='https://books.example',
                               proxy_key='internal')
        with ThreadingHTTPServer(('127.0.0.1', 0), handler) as server:
            thread = Thread(target=server.serve_forever, args=(0.02,), daemon=True)
            thread.start()
            try:
                for host, origin, key, status in (
                    ('books.example', 'https://books.example', 'internal', 200),
                    ('books.example', 'https://books.example', '', 403),
                    ('books.example', 'http://books.example', 'internal', 403),
                    ('books.example', 'https://other.example', 'internal', 403),
                    ('localhost:3000', 'http://localhost:3000', '', 403),
                    ('other.example', 'https://books.example', 'internal', 403),
                ):
                    with self.subTest(host=host, origin=origin, key=key):
                        conn = HTTPConnection('127.0.0.1', server.server_port, timeout=5)
                        try:
                            conn.request('POST', '/api/ask', '{"question":"Hello"}', headers={
                                'Host': host, 'Origin': origin, 'Content-Type': 'application/json',
                                'X-Tokipona-Key': key})
                            response = conn.getresponse()
                            response.read()
                            self.assertEqual(response.status, status)
                        finally:
                            conn.close()
                client.ask.assert_called_once()
            finally:
                server.shutdown()
                thread.join()
