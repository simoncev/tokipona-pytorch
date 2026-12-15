"""Coordinate the private Book Chat listener and the packaged Caddy process."""
from http.server import ThreadingHTTPServer
import os
import re
import secrets
import subprocess

from applications.shared.web import make_handler
from tokipona_torch.runtime.paths import ROOT

CADDY = ROOT.parent / 'caddy'


def proxy_environment(domain, port, password, key):
    if not re.fullmatch(r'(?:[a-z0-9-]+\.)+[a-z]{2,63}', domain):
        raise ValueError('Use a DNS hostname without a scheme, port or path')
    hashed = subprocess.run([str(CADDY / 'caddy.exe'), 'hash-password', '--algorithm', 'bcrypt'],
                            input=password + '\n', text=True, stdout=subprocess.PIPE,
                            check=True, cwd=CADDY).stdout.strip()
    if not hashed.startswith('$2'):
        raise ValueError('Caddy did not generate a password hash')
    return dict(os.environ, TOKIPONA_DOMAIN=domain, TOKIPONA_PORT=str(port),
                TOKIPONA_PROXY_KEY=key, TOKIPONA_HASH=hashed)


def proxy_command(action, env):
    cmd = [str(CADDY / 'caddy.exe'), action, '--config', 'Caddyfile', '--adapter', 'caddyfile']
    if action == 'adapt':
        subprocess.run(cmd, env=env, cwd=CADDY, check=True, stdout=subprocess.DEVNULL)
    else:
        return subprocess.Popen(cmd, env=env, cwd=CADDY, stdin=subprocess.DEVNULL)


def run_https(args, client, files):
    domain = args.domain.lower()
    password = secrets.token_urlsafe(12)
    key = secrets.token_hex(32)
    env = proxy_environment(domain, args.port, password, key)
    proxy_command('adapt', env)
    if args.check:
        return
    handler = make_handler(client, files, 'book_chat', custom_settings=True,
                           proxy_origin='https://' + domain, proxy_key=key)
    with ThreadingHTTPServer(('127.0.0.1', args.port), handler) as server:
        server.timeout = 0.5
        env['TOKIPONA_PORT'] = str(server.server_port)
        process = proxy_command('run', env)
        try:
            print(f'Starting https://{domain}/tokipona/ on TCP 443', flush=True)
            print(f'Username: guest\nEvent password: {password}\nPress Ctrl+C to stop.', flush=True)
            while process.poll() is None:
                server.handle_request()
            raise RuntimeError(f'Caddy stopped (exit {process.returncode}). Check TCP 443 and the Caddy log.')
        except KeyboardInterrupt:
            pass
        finally:
            if process.poll() is None:
                process.terminate()
            process.wait()
