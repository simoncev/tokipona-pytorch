"""Serve Book Chat locally or directly to an audience with bundled llama.cpp."""
import argparse
from ipaddress import IPv4Address
import json
import os
from pathlib import Path
import re
import socket
import subprocess
import tomllib

from applications.shared.web import serve_client
from tokipona_torch.runtime.book_engine import EvidenceClient, draft_schema
from tokipona_torch.runtime.collection import reading_index
from tokipona_torch.runtime.llama import local_server
from tokipona_torch.runtime.paths import ROOT, RUNS
from .main import FILES


def check(backend):
    result = backend.chat(dict(messages=[dict(role='user', content='Return quote_id Q1 as JSON.')],
                               options=dict(num_predict=64), format=draft_schema(['Q1'], 'quote')))
    if not result['done'] or json.loads(result['message']['content']).get('quote_id') not in ('Q1', 'none'):
        raise ValueError('Unexpected structured answer from llama.cpp')


def presentation_hosts(bind, public_host):
    address = IPv4Address(bind)
    hosts = {socket.gethostname().lower()}
    if address.is_unspecified:
        hosts.update(item[4][0] for item in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET))
    else:
        hosts.add(str(address))
    if public_host:
        if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9.-]*', public_host):
            raise ValueError('Supply a hostname or IPv4 address without a scheme, port or path')
        hosts.add(public_host.lower())
    return sorted(hosts)


def configure(args):
    server = {}
    args.otp = None
    runpod = {}
    tailscale = getattr(args, 'tailscale', False)
    if tailscale and (args.present or args.https):
        raise ValueError('--tailscale is a separate HTTPS mode')
    args.https = args.https or tailscale
    if args.config:
        data = tomllib.loads(args.config.read_text(encoding='utf-8-sig'))
        server = data.get('server')
        https = data.get('https')
        if (set(data) - {'server', 'https', 'otp', 'runpod'} or not isinstance(server, dict)
                or not isinstance(https, dict) or server.keys() - {'domain', 'port', 'threads'}
                or https.keys() - {'enabled', 'provider'}):
            raise ValueError('Expected [server] domain, port, threads and [https] enabled, provider')
        if type(https.get('enabled')) is not bool:
            raise ValueError('https.enabled must be true or false')
        if https.get('provider') not in ('letsencrypt', 'tailscale'):
            raise ValueError('Choose https.provider = "letsencrypt" or "tailscale"')
        args.https = https['enabled'] or tailscale
        runpod = data.get('runpod', {})
        if (not isinstance(runpod, dict) or runpod.keys() - {'api_key', 'endpoint_id'}
                or any(not isinstance(value, str) for value in runpod.values())):
            raise ValueError('Expected strings for [runpod] endpoint_id and api_key')
        if 'otp' in data:
            from .otp import configure_otp
            args.otp = configure_otp(data['otp'])
            if args.otp and not args.https:
                raise ValueError('Email login requires HTTPS')
        tailscale = tailscale or https['provider'] == 'tailscale'
        if not tailscale and args.domain is None:
            args.domain = server.get('domain')
    if args.port is None:
        args.port = server.get('port', 3000)
    if args.threads is None:
        args.threads = server.get('threads', 4)
    if type(args.port) is not int or not 1 <= args.port <= 65535:
        raise ValueError('server.port must be an integer from 1 to 65535')
    if type(args.threads) is not int or args.threads < 1:
        raise ValueError('server.threads must be a positive integer')
    args.tail_ip = None
    if args.https:
        from .https_server import tailscale_endpoint, validate_domain
        if args.port in (80, 443):
            raise ValueError('Choose a private reader port other than 80 or 443')
        if tailscale:
            if args.domain is not None:
                raise ValueError('Tailscale discovers its own hostname. Omit --domain.')
            if getattr(args, 'offline_check', False):
                # Only parse the Caddy template during installation, before Tailscale sign-in.
                args.domain, args.tail_ip = 'offline.example.ts.net', '100.64.0.1'
            else:
                args.domain, args.tail_ip = tailscale_endpoint()
        else:
            args.domain = validate_domain(args.domain)
    if not args.present and (args.bind or args.public_host):
        raise ValueError('--bind and --public-host require --present')
    args.bind = args.bind or ('0.0.0.0' if args.present else '127.0.0.1')
    if args.present:
        args.audience_hosts = presentation_hosts(args.bind, args.public_host)
    return runpod


def runpod_settings(settings, endpoint, key):
    from tokipona_torch.runtime.runpod_inference import BOOK_ENDPOINT
    key = (key or settings.get('api_key', '')).strip()
    if not key:
        if endpoint:
            raise ValueError('Set [runpod] api_key or TOKIPONA_RUNPOD_KEY for the configured endpoint')
        return '', ''
    endpoint = (endpoint or settings.get('endpoint_id') or BOOK_ENDPOINT).strip()
    if not re.fullmatch(r'[A-Za-z0-9_-]{5,80}', endpoint):
        raise ValueError('Use only the Runpod endpoint ID in [runpod] endpoint_id')
    if not re.fullmatch(r'[!-~]+', key):
        raise ValueError('Invalid Runpod API key format. Check [runpod] api_key')
    return endpoint, key


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int)
    parser.add_argument('--threads', type=int)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--present', action='store_true', help='Allow direct browser access over HTTP')
    modes.add_argument('--https', action='store_true', help='Use the bundled HTTPS reverse proxy')
    modes.add_argument('--config', type=Path, help='Deployment settings in server.toml')
    parser.add_argument('--tailscale', action='store_true', help='Use private Tailscale HTTPS for this launch')
    parser.add_argument('--domain', help='Override the HTTPS DNS hostname')
    parser.add_argument('--bind', help='Presentation interface IPv4 address, default all interfaces')
    parser.add_argument('--public-host', help='Additional presentation DNS name or public IP')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--offline-check', action='store_true', help=argparse.SUPPRESS)
    parser.add_argument('--engine', type=Path, default=ROOT / 'llama/llama-server.exe')
    parser.add_argument('--gguf', type=Path, default=ROOT / 'models/reader.gguf')
    args = parser.parse_args()
    if args.offline_check and not args.check:
        parser.error('--offline-check requires --check')
    try:
        # Do not pass the Runpod credential to llama.cpp or Caddy.
        endpoint = os.environ.pop('TOKIPONA_RUNPOD_ENDPOINT', '')
        runpod_key = os.environ.pop('TOKIPONA_RUNPOD_KEY', '')
        endpoint, runpod_key = runpod_settings(configure(args), endpoint, runpod_key)
        if (endpoint or runpod_key) and args.present:
            raise ValueError('Runpod is disabled for unauthenticated presentation mode')
        # Keep mail credentials out of the inference subprocess.
        os.environ.pop("TOKIPONA_SMTP_PASSWORD", None)
        if args.config:
            print(f'Configuration: {args.config.resolve()}', flush=True)
            print('Runpod configured. Select Mellum2 - Runpod GPU for paid inference.'
                  if runpod_key else 'Local CPU only. Add [runpod] api_key to enable GPU inference.', flush=True)
        if args.tail_ip and not args.offline_check:
            print(f'Private Tailscale listener: {args.tail_ip}:443', flush=True)
        if args.offline_check:
            print('Offline installer check. Live endpoint discovery skipped.', flush=True)
        elif args.https:
            print(f'HTTPS: https://{args.domain}/tokipona/ -> 127.0.0.1:{args.port}', flush=True)
        elif args.config:
            print(f'HTTPS disabled. Local access only: http://127.0.0.1:{args.port}/chat', flush=True)
        index = reading_index()
        with local_server(args.engine.resolve(), args.gguf.resolve(), args.threads) as backend:
            if args.check:
                check(backend)
                if args.https:
                    from .https_server import run_https
                    run_https(args, None, FILES)
                print(f'CPU inference ready. {len(index.books)} books.')
                return
            if runpod_key:
                from tokipona_torch.runtime.runpod_inference import RunpodInference
                backend = RunpodInference(backend, endpoint, runpod_key, separate_local=True)
                print('Mellum2 uses Runpod. Selected passages and questions go to the GPU worker.', flush=True)
            client = EvidenceClient(index, logs=RUNS / 'full-book-logs', backend=backend)
            if args.https:
                from .https_server import run_https
                run_https(args, client, FILES)
            else:
                serve_client(args, client, FILES, 'book_chat', True)
    except (OSError, RuntimeError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
