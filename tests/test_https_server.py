"""Reverse proxy boundary and HTTPS packaging contracts."""
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from pathlib import Path
from argparse import Namespace
import json
import subprocess
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from unittest.mock import Mock, patch

from applications.end_user.book_chat.https_server import proxy_environment
from applications.end_user.book_chat.server import configure, runpod_settings
from applications.shared.web import make_handler
from distribution.build import add_caddy, build


class HttpsTests(unittest.TestCase):
    def settings(self, text, **overrides):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'server.toml'
            path.write_text(text, encoding='utf-8-sig')
            args = Namespace(config=path, port=None, domain=None, threads=None,
                             https=False, present=False, bind=None, public_host=None)
            vars(args).update(overrides)
            configure(args)
            return args

    profile = ('[server]\ndomain="Books.Example"\nport=3012\nthreads=2\n'
               '[https]\nenabled=true\nprovider="letsencrypt"\n')

    def test_config_and_overrides(self):
        args = self.settings(self.profile)
        self.assertTrue(args.https)
        self.assertEqual((args.domain, args.port, args.threads), ('books.example', 3012, 2))
        args = self.settings(self.profile, domain='reader.example', port=3013, threads=3)
        self.assertEqual((args.domain, args.port, args.threads), ('reader.example', 3013, 3))

    def test_email_config(self):
        profile = self.profile + '[otp]\nenabled=true\nsmtp_host="mail.example.org"\nsmtp_user="reader"\nsmtp_password="test"\nsender="reader@example.org"\n'
        self.assertIsNone(self.settings(self.profile).otp)
        self.assertIsNotNone(self.settings(profile).otp)
        with self.assertRaises(ValueError):
            self.settings(profile.replace('true', 'false', 1))
        with self.assertRaises(ValueError):
            self.settings(profile.replace('smtp_password', 'unknown_key'))
        env = proxy_environment('books.example', 3000, None, 'proxy')
        self.assertEqual(env['TOKIPONA_AUTH'], 'email')
        self.assertNotIn('TOKIPONA_SMTP_PASSWORD', env)

    def test_runpod_configuration(self):
        self.assertEqual(runpod_settings({}, '', ''), ('', ''))
        config = dict(api_key='test-key', endpoint_id='my-endpoint')
        self.assertEqual(runpod_settings(config, '', ''), ('my-endpoint', 'test-key'))
        self.assertEqual(runpod_settings(config, 'env-id', 'env-key'), ('env-id', 'env-key'))
        for field in ('api_key=123', 'unknown="bad"'):
            with self.assertRaises(ValueError):
                self.settings(self.profile + '[runpod]\n' + field)
        with self.assertRaises(ValueError):
            runpod_settings(dict(config, endpoint_id='https://bad.example'), '', '')

    def test_disabled_is_local_only(self):
        args = self.settings(self.profile.replace('true', 'false'))
        self.assertFalse(args.https)
        self.assertEqual(args.bind, '127.0.0.1')

    @patch('applications.end_user.book_chat.https_server.subprocess.run')
    def test_tailscale_provider_and_launcher(self, run):
        run.return_value.stdout = json.dumps(dict(BackendState='Running', Self=dict(
            DNSName='Reader.Example.ts.net.', TailscaleIPs=['fd7a:115c:a1e0::1', '100.80.1.2'])))
        private = self.profile.replace('letsencrypt', 'tailscale')
        for args in (self.settings(private), self.settings(private.replace('domain="Books.Example"', '')),
                     self.settings(self.profile, tailscale=True),
                     self.settings(self.profile.replace('true', 'false'), tailscale=True)):
            self.assertTrue(args.https)
            self.assertEqual((args.domain, args.tail_ip), ('reader.example.ts.net', '100.80.1.2'))
            self.assertEqual(args.bind, '127.0.0.1')
        with self.assertRaises(ValueError):
            self.settings(private, domain='other.example')
        run.reset_mock()
        self.assertFalse(self.settings(private.replace('true', 'false')).https)
        run.assert_not_called()

    @patch('applications.end_user.book_chat.https_server.subprocess.run')
    def test_tailscale_refuses_unavailable_or_nonprivate_endpoint(self, run):
        for state, host, ip in [('Stopped', 'pc.demo.ts.net', '100.80.1.2'),
                                ('Running', 'pc.example.org', '100.80.1.2'),
                                ('Running', 'pc.demo.ts.net', '0.0.0.0'),
                                ('Running', 'pc.demo.ts.net', '192.168.1.1')]:
            run.return_value.stdout = json.dumps(dict(BackendState=state, Self=dict(
                DNSName=host, TailscaleIPs=[ip])))
            with self.subTest(ip=ip, host=host), self.assertRaises((ValueError, RuntimeError)):
                self.settings(self.profile, tailscale=True)
        for problem in (FileNotFoundError(), subprocess.TimeoutExpired('tailscale', 10)):
            run.side_effect = problem
            with self.assertRaisesRegex(RuntimeError, 'Tailscale status'):
                self.settings(self.profile, tailscale=True)

    def test_reject_bad_deployment_settings(self):
        for old, new in [('domain=', 'typo='), ('domain="Books.Example"', ''),
                         ('Books.Example', 'bad-.example'), ('true', '"false"'),
                         ('letsencrypt', 'other'), ('3012', '443'), ('3012', '65536'),
                         ('threads=2', 'threads=false')]:
            with self.subTest(new=new), self.assertRaises(ValueError):
                self.settings(self.profile.replace(old, new))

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
