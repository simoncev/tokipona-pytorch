from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
import json
import smtplib
import ssl
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from unittest.mock import Mock, patch

from applications.end_user.book_chat.main import FILES
from applications.end_user.book_chat.otp import EmailLogin, configure_otp
from applications.shared.web import make_handler


class LoginTests(unittest.TestCase):
    email = 'reader@example.org'

    def setUp(self):
        self.now = 0
        self.mail = Mock()
        self.login = EmailLogin(self.mail, lambda: self.now)

    def issue(self):
        self.assertEqual(self.login.issue(self.email, 'ip'), 200)
        return self.mail.call_args.args[1]

    def test_expiry_and_atomic_use(self):
        code = self.issue()
        self.now = 1799
        self.assertFalse(self.login.verify('other@example.org', code))
        with ThreadPoolExecutor(4) as pool:
            tokens = list(pool.map(lambda _: self.login.verify(self.email, code), range(4)))
        self.assertEqual(sum(map(bool, tokens)), 1)
        code = self.issue()
        self.now += 1800
        self.assertFalse(self.login.verify(self.email, code))

    @patch('secrets.randbelow', side_effect=[1, 2, 3])
    def test_resend_limits_and_failed_delivery(self, random):
        first = self.issue()
        self.assertEqual(first, '00000001')
        self.assertEqual(self.login.issue(self.email, 'ip'), 429)
        self.now += 60
        second = self.issue()
        for _ in range(5):
            self.assertFalse(self.login.verify(self.email, first))
        self.assertFalse(self.login.verify(self.email, second))
        self.now += 60
        self.mail.side_effect = OSError()
        self.assertEqual(self.login.issue(self.email, 'ip'), 503)
        self.assertFalse(self.login.verify(self.email, '00000003'))

    profile = dict(enabled=True, sender='books@example.org', smtp_host='smtp.example.org',
                   smtp_user='test-user', smtp_password='test-secret')

    @patch('smtplib.SMTP')
    def test_starttls(self, connect):
        auth = configure_otp(self.profile)
        connect.assert_not_called()
        smtp = connect.return_value
        smtp.quit.side_effect = smtplib.SMTPServerDisconnected()
        self.assertEqual(auth.issue(self.email, 'ip'), 200)
        connect.assert_called_once_with('smtp.example.org', 587, timeout=15)
        self.assertEqual([c[0] for c in smtp.method_calls],
                         ['starttls', 'login', 'send_message', 'quit', 'close'])
        context = smtp.starttls.call_args.kwargs['context']
        self.assertTrue(context.check_hostname)
        self.assertEqual(context.verify_mode, ssl.CERT_REQUIRED)
        smtp.login.assert_called_once_with('test-user', 'test-secret')
        msg = smtp.send_message.call_args.args[0]
        self.assertEqual(msg['From'], self.profile['sender'])
        self.assertEqual(msg['To'], self.email)
        code = msg.get_content().split()[4].rstrip('.')
        self.assertTrue(auth.verify(self.email, code))

    @patch('smtplib.SMTP_SSL')
    def test_implicit_tls(self, connect):
        auth = configure_otp(dict(self.profile, smtp_port=465))
        self.assertEqual(auth.issue(self.email, 'ip'), 200)
        self.assertTrue(connect.call_args.kwargs['context'].check_hostname)
        connect.return_value.starttls.assert_not_called()
        connect.return_value.login.assert_called_once_with('test-user', 'test-secret')

    def test_invalid_settings(self):
        for change in (dict(smtp_password=''), dict(smtp_port=True), dict(smtp_port=0),
                       dict(smtp_host='https://example.org'), dict(brevo_api_key='obsolete')):
            with self.assertRaises(ValueError):
                configure_otp(dict(self.profile, **change))

    def test_rejected_login_or_tls_invalidates_code(self):
        for stage, error in [('starttls', ssl.SSLError('test-secret')),
                             ('login', smtplib.SMTPAuthenticationError(535, b'test-secret'))]:
            with patch('smtplib.SMTP') as connect, patch('builtins.print') as log:
                smtp = connect.return_value
                getattr(smtp, stage).side_effect = error
                auth = configure_otp(self.profile)
                self.assertEqual(auth.issue(self.email, 'ip'), 503)
                if stage == 'starttls':
                    smtp.login.assert_not_called()
                smtp.send_message.assert_not_called()
                smtp.close.assert_called_once()
                self.assertFalse(auth.codes)
                self.assertNotIn('test-secret', str(log.call_args_list))

    def test_http(self):
        client = Mock()
        client.ask.return_value = dict(answer='OK', trace=[])
        handler = make_handler(client, FILES, 'book_chat', proxy_origin='https://books.example',
                               proxy_key='internal', auth=self.login)
        with TemporaryDirectory() as folder, ThreadingHTTPServer(('127.0.0.1', 0), handler) as server:
            path = Path(folder) / 'sample.pdf'
            path.write_bytes(b'pdf')
            client.index.pdf_files = {'sample': path, 'second': path}
            thread = Thread(target=server.serve_forever, args=(0.02,), daemon=True)
            thread.start()

            def call(route, status, body=None, cookie='', accept='*/*', validator=None):
                conn = HTTPConnection('127.0.0.1', server.server_port, timeout=5)
                try:
                    conn.request('POST' if body is not None else 'GET', route,
                                 json.dumps(body) if body is not None else None,
                                 {'Host': 'books.example', 'Origin': 'https://books.example',
                                  'X-Tokipona-Key': 'internal', 'Content-Type': 'application/json',
                                  'Cookie': cookie, 'Accept': accept,
                                  **({'If-None-Match': validator} if validator else {})})
                    response = conn.getresponse()
                    data = response.read()
                    self.assertEqual(response.status, status, data)
                    if response.getheader('Content-Type') != 'application/pdf' and status != 304:
                        self.assertEqual(response.getheader('Cache-Control'), 'no-store')
                        self.assertIsNone(response.getheader('ETag'))
                    return data, response.headers
                finally:
                    conn.close()
            try:
                self.assertIn(b'Send code', call('/chat', 200)[0])
                call('/api/config', 401)
                call('/books/sample.pdf', 401)
                page, _ = call('/books/sample.pdf', 401, accept='text/html,application/pdf')
                self.assertIn(b'<base href="../">', page)
                self.assertIn(b'Send code', page)
                self.assertFalse(json.loads(call('/api/session', 200)[0])['signed_in'])
                call('/api/ask', 401, {'question': 'Hello'})
                call('/api/request-code', 400, {'email': 'bad@example.org\nBcc:x@example.org'})
                call('/api/request-code', 200, {'email': self.email})
                body = dict(email=self.email, code=self.mail.call_args.args[1])
                _, headers = call('/api/login', 200, body)
                header = headers['Set-Cookie']
                self.assertIn('Max-Age=28800;', header)
                call('/api/login', 401, body)
                for flag in ('Secure', 'HttpOnly', 'SameSite=Lax'):
                    self.assertIn(flag, header)
                cookie = header.split(';')[0]
                self.assertTrue(json.loads(call('/api/session', 200, cookie=cookie)[0])['signed_in'])
                self.now += 3600
                stale, _ = call('/api/request-code', 200, {'email': self.email}, cookie)
                self.assertTrue(json.loads(stale)['signed_in'])
                self.mail.assert_called_once()
                self.assertIn(b'Sign out', call('/chat', 200, cookie=cookie)[0])
                call('/api/ask', 200, {'question': 'Hello'}, cookie)
                url = '/books/sample.pdf'
                data, headers = call(url, 200, cookie=cookie)
                self.assertEqual(data, b'pdf')
                self.assertEqual(headers['Cache-Control'], 'private, no-cache, must-revalidate')
                tag = headers['ETag']
                self.assertTrue(tag)
                for validator in (tag, '"old", W/' + tag, '*'):
                    data, cached = call(url, 304, cookie=cookie, validator=validator)
                    self.assertEqual(data, b'')
                    self.assertEqual(cached['ETag'], tag)
                    self.assertEqual(cached['Cache-Control'], headers['Cache-Control'])
                path.write_bytes(b'new')
                data, updated = call(url, 200, cookie=cookie, validator=tag)
                self.assertEqual(data, b'new')
                self.assertNotEqual(updated['ETag'], tag)
                call('/books/missing.pdf', 404, cookie=cookie, validator='*')
                self.assertEqual(call('/books/second.pdf', 200, cookie=cookie, accept='text/html')[0], b'new')
                call('/api/logout', 200, {}, cookie)
                call(url, 401, cookie=cookie, validator=updated['ETag'])
                call('/api/request-code', 200, {'email': self.email})
                body.update(code=self.mail.call_args.args[1], remember=True)
                _, headers = call('/api/login', 200, body)
                header = headers['Set-Cookie']
                self.assertIn('Max-Age=2592000;', header)
                remembered = header.split(';')[0]
                self.now += 2591999
                call('/books/second.pdf', 200, cookie=remembered)
                self.now += 1
                call('/books/second.pdf', 401, cookie=remembered, validator=updated['ETag'])
            finally:
                server.shutdown()
                thread.join()
