"""Coordinate the private Book Chat listener and the packaged Caddy process."""
from http.server import ThreadingHTTPServer
from ipaddress import IPv4Network, ip_address
import json
import os
from pathlib import Path
import re
import secrets
import subprocess

from applications.shared.web import make_handler
from tokipona_torch.runtime.paths import ROOT

CADDY = ROOT.parent / 'caddy'


def validate_domain(domain):
    label = r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?'
    if (not isinstance(domain, str) or len(domain) > 253
            or not re.fullmatch(rf'(?:{label}\.)+[a-z]{{2,63}}', domain.lower())):
        raise ValueError('Use a DNS hostname without a scheme, port or path')
    return domain.lower()


def tailscale_endpoint():
    cli = Path(os.environ.get('ProgramFiles', r'C:\Program Files')) / 'Tailscale/tailscale.exe'
    try:
        result = subprocess.run([str(cli), 'status', '--json', '--peers=false'],
                                capture_output=True, timeout=10, check=True)
        status = json.loads(result.stdout)
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        raise RuntimeError('Cannot read Tailscale status. Install Tailscale for Windows, sign in '
                           'and check "tailscale status" under this account.') from exc
    if not isinstance(status, dict) or status.get('BackendState') != 'Running':
        raise RuntimeError('Connect Tailscale before starting private HTTPS.')
    node = status.get('Self')
    if not isinstance(node, dict) or not isinstance(node.get('DNSName'), str):
        raise ValueError('Missing Tailscale device name. Enable MagicDNS.')
    domain = validate_domain(node['DNSName'].removesuffix('.'))
    if not domain.endswith('.ts.net'):
        raise ValueError('Enable MagicDNS and HTTPS certificates for this Tailscale network.')
    addresses = node.get('TailscaleIPs') or status.get('TailscaleIPs')
    if isinstance(addresses, list):
        for value in addresses:
            if isinstance(value, str) and ip_address(value) in IPv4Network('100.64.0.0/10'):
                return domain, value
    raise ValueError('No private Tailscale IPv4 address found. Check tailscale ip -4.')


def proxy_environment(domain, port, password, key):
    domain = validate_domain(domain)
    env = dict(os.environ, TOKIPONA_DOMAIN=domain, TOKIPONA_PORT=str(port),
               TOKIPONA_PROXY_KEY=key, TOKIPONA_AUTH='guest')
    env.pop('TOKIPONA_SMTP_PASSWORD', None)
    if password is None:
        env.update(TOKIPONA_AUTH='email', TOKIPONA_HASH='')
        return env
    hashed = subprocess.run([str(CADDY / 'caddy.exe'), 'hash-password', '--algorithm', 'bcrypt'],
                            input=password + '\n', text=True, stdout=subprocess.PIPE,
                            check=True, cwd=CADDY).stdout.strip()
    if not hashed.startswith('$2'):
        raise ValueError('Caddy did not generate a password hash')
    return dict(env, TOKIPONA_HASH=hashed)


def proxy_command(action, env, config):
    cmd = [str(CADDY / 'caddy.exe'), action, '--config', config, '--adapter', 'caddyfile']
    if action == 'adapt':
        subprocess.run(cmd, env=env, cwd=CADDY, check=True, stdout=subprocess.DEVNULL)
    else:
        return subprocess.Popen(cmd, env=env, cwd=CADDY, stdin=subprocess.DEVNULL)


def run_https(args, client, files):
    domain = args.domain.lower()
    password = None if args.otp else secrets.token_urlsafe(12)
    key = secrets.token_hex(32)
    env = proxy_environment(domain, args.port, password, key)
    config = 'Caddyfile'
    if args.tail_ip:
        env['TOKIPONA_TAIL_IP'] = args.tail_ip
        config = 'Caddyfile.tailscale'
    proxy_command('adapt', env, config)
    if args.check:
        return
    handler = make_handler(client, files, 'book_chat', custom_settings=True,
                           proxy_origin='https://' + domain, proxy_key=key, auth=args.otp)
    with ThreadingHTTPServer(('127.0.0.1', args.port), handler) as server:
        server.timeout = 0.5
        env['TOKIPONA_PORT'] = str(server.server_port)
        process = proxy_command('run', env, config)
        try:
            print(f'Starting https://{domain}/tokipona/ on TCP 443', flush=True)
            print('Email login enabled. Any verified email can access all books.' if args.otp
                  else f'Username: guest\nEvent password: {password}', flush=True)
            print('Press Ctrl+C to stop.', flush=True)
            while process.poll() is None:
                server.handle_request()
            raise RuntimeError(f'Caddy stopped (exit {process.returncode}). Check TCP 443 and the Caddy log.')
        except KeyboardInterrupt:
            pass
        finally:
            if process.poll() is None:
                process.terminate()
            process.wait()
