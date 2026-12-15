"""Serve Book Chat locally or directly to an audience with bundled llama.cpp."""
import argparse
from ipaddress import IPv4Address
import json
from pathlib import Path
import re
import socket
import subprocess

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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=3000)
    parser.add_argument('--threads', type=int, default=4)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--present', action='store_true', help='Allow direct browser access over HTTP')
    modes.add_argument('--https', action='store_true', help='Use the bundled HTTPS reverse proxy')
    parser.add_argument('--domain', default='simoncev.org', help='HTTPS DNS hostname')
    parser.add_argument('--bind', help='Presentation interface IPv4 address, default all interfaces')
    parser.add_argument('--public-host', help='Additional presentation DNS name or public IP')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--engine', type=Path, default=ROOT / 'llama/llama-server.exe')
    parser.add_argument('--gguf', type=Path, default=ROOT / 'models/reader.gguf')
    args = parser.parse_args()
    try:
        if not args.present and (args.bind or args.public_host):
            parser.error('--bind and --public-host require --present')
        args.bind = args.bind or ('0.0.0.0' if args.present else '127.0.0.1')
        if args.present:
            args.audience_hosts = presentation_hosts(args.bind, args.public_host)
        index = reading_index()
        with local_server(args.engine.resolve(), args.gguf.resolve(), args.threads) as backend:
            if args.check:
                check(backend)
                if args.https:
                    from .https_server import run_https
                    run_https(args, None, FILES)
                print(f'CPU inference ready. {len(index.books)} books.')
                return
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
