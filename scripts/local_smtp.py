"""Run Book Chat with email OTP on laptop loopback only."""
from http.server import ThreadingHTTPServer
from io import BytesIO
import sys
from tempfile import TemporaryDirectory
import tomllib
from zipfile import ZipFile

from applications.end_user.book_chat.main import FILES
from applications.end_user.book_chat.otp import configure_otp
from applications.shared.web import make_handler
from distribution.build import LLAMA_RELEASE, MODEL, add_engine
from tokipona_torch.runtime.book_engine import EvidenceClient
from tokipona_torch.runtime.collection import reading_index
from tokipona_torch.runtime.llama import local_server
from tokipona_torch.runtime.paths import ROOT, RUNS


def settings():
    config = tomllib.loads((ROOT / 'distribution/server.toml').read_text(encoding='utf-8-sig'))
    otp = config.get('otp', {})
    if otp.get('enabled') is not True:
        raise ValueError('Enable [otp] in distribution/server.toml.')
    return configure_otp(otp)


def serve(auth):
    # Extract only the pinned CPU runtime, without installing services or certificates.
    package = BytesIO()
    with ZipFile(package, 'w') as archive:
        add_engine(archive, ROOT / 'dist' / f'llama-{LLAMA_RELEASE}-bin-win-cpu-x64.zip')
    model = ROOT / MODEL / 'tokipona-decoding-llms-v1-Q8_0.gguf'
    index = reading_index()
    with TemporaryDirectory() as folder:
        from pathlib import Path
        with ZipFile(package) as archive:
            archive.extractall(folder)
        with local_server(Path(folder) / 'app/llama/llama-server.exe', model, 4) as backend:
            client = EvidenceClient(index, logs=RUNS / 'full-book-logs', backend=backend)
            base = make_handler(client, FILES, 'book_chat', custom_settings=True, auth=auth)

            class LaptopHandler(base):
                def do_GET(self):
                    if self.path == '/':
                        self.path = '/chat'
                    super().do_GET()

            with ThreadingHTTPServer(('127.0.0.1', 3000), LaptopHandler) as server:
                print('Open http://localhost:3000/ in Chrome or Edge. Press Ctrl+C to stop.', flush=True)
                server.serve_forever()


def main():
    try:
        auth = settings()
        print('Starting Book Chat. The SMTP server is contacted only when you request a code.', flush=True)
        serve(auth)
    except (OSError, RuntimeError, ValueError) as exc:
        sys.exit(str(exc))
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
