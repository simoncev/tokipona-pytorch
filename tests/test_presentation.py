from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
import threading
import unittest
from unittest.mock import Mock

from applications.end_user.book_chat.server import presentation_hosts
from applications.shared.web import make_handler


class PresentationTests(unittest.TestCase):
    def server(self, audience=()):
        self.client = Mock()
        self.client.ask.return_value = dict(answer='OK', trace=[])
        handler = make_handler(self.client, {}, 'book_chat', audience_hosts=audience)
        server = ThreadingHTTPServer(('127.0.0.1', 0), handler)
        self.port = server.server_port
        threading.Thread(target=server.serve_forever, args=(0.02,), daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)

    def ask(self, host, origin=None):
        conn = HTTPConnection('127.0.0.1', self.port, timeout=5)
        try:
            conn.request('POST', '/api/ask', '{"question":"Hello"}', headers={
                'Host': f'{host}:{self.port}', 'Content-Type': 'application/json',
                'Origin': origin or f'http://{host}:{self.port}'})
            response = conn.getresponse()
            response.read()
            return response.status
        finally:
            conn.close()

    def test_local_default(self):
        self.server()
        self.assertEqual(self.ask('192.0.2.5'), 403)
        self.assertEqual(self.ask('localhost'), 200)

    def test_direct_address_and_origin(self):
        self.server(presentation_hosts('192.0.2.5', 'Books.Example'))
        self.assertEqual(self.ask('192.0.2.5'), 200)
        self.assertEqual(self.ask('books.example'), 200)
        self.assertEqual(self.ask('other.example'), 403)
        self.assertEqual(self.ask('books.example', 'http://other.example'), 403)
        self.assertEqual(self.ask('books.example', f'http://192.0.2.5:{self.port}'), 403)
        with self.assertRaises(ValueError):
            presentation_hosts('192.0.2.5', 'http://host/chat')

    def test_waiting_questions_are_serialized(self):
        self.server(['books.example'])
        started, release = threading.Event(), threading.Event()

        def answer(*args):
            started.set()
            release.wait(3)
            return dict(answer='OK', trace=[])

        self.client.ask.side_effect = answer
        with ThreadPoolExecutor(2) as pool:
            first = pool.submit(self.ask, 'books.example')
            self.assertTrue(started.wait(2))
            second = pool.submit(self.ask, 'books.example')
            try:
                with self.assertRaises(TimeoutError):
                    second.result(timeout=0.2)
                self.assertEqual(self.client.ask.call_count, 1)
            finally:
                release.set()
            self.assertEqual((first.result(), second.result()), (200, 200))
