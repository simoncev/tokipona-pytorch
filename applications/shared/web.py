"""HTTP transport shared by the reading and research applications."""
import argparse
import hashlib
from tokipona_torch import __version__
import os
for name in ('VSCMD_SKIP_SENDTELEMETRY','DOTNET_CLI_TELEMETRY_OPTOUT','DO_NOT_TRACK'):
    os.environ[name]='1'
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import secrets
import shutil
from pathlib import Path
import threading
from urllib.parse import urlparse

from tokipona_torch.runtime.book_engine import EvidenceClient
from tokipona_torch.runtime.embeddings import configure_search
from tokipona_torch.runtime.inference import inference
from tokipona_torch.runtime.settings import Settings, MINILM
from .options import add_backends
from tokipona_torch.runtime.book_catalog import DEFAULT_MODEL, PREVIOUS_MODEL

from tokipona_torch.runtime.paths import RUNS

ANSWERS = Path(__file__).with_name('answers.js')


def web_parser(description, port):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument('--version', action='version', version=f'Tokipona {__version__}')
    parser.add_argument('--port', type=int, default=port)
    add_backends(parser)
    return parser


def make_handler(client, files, role, *, custom_settings=False, audience_hosts=(),
                 proxy_origin=None, proxy_key=None, auth=None):
    busy=threading.Lock()
    slots = threading.BoundedSemaphore(6) if audience_hosts or proxy_origin else None
    hosts = {'localhost', '127.0.0.1', *audience_hosts}
    class Handler(BaseHTTPRequestHandler):
        timeout = 30

        def send(self,status,value,kind='application/json; charset=utf-8'):
            data=json.dumps(value,ensure_ascii=False).encode('utf-8') if kind.startswith('application/json') else value
            self.send_metadata(status, len(data), kind)
            self.wfile.write(data)

        def send_metadata(self, status, length, kind, *, etag=None):
            self.send_response(status)
            if status != 304:
                self.send_header('Content-Type',kind)
                self.send_header('Content-Length',str(length))
            if etag:
                self.send_header('ETag', etag)
                self.send_header('Cache-Control', 'private, no-cache, must-revalidate')
            else:
                self.send_header('Cache-Control','no-store')
            self.send_header('X-Content-Type-Options','nosniff')
            self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; frame-ancestors 'none'")
            if getattr(self, 'session_cookie', None):
                self.send_header('Set-Cookie', self.session_cookie)
            self.end_headers()

        def allowed_request(self):
            port = self.server.server_port
            authority = self.headers.get('Host', '').lower()
            if len(self.headers.get_all('Host', [])) != 1:
                return False
            origins = self.headers.get_all('Origin', [])
            if proxy_origin:
                key = self.headers.get('X-Tokipona-Key', '')
                return (bool(proxy_key) and key.isascii() and secrets.compare_digest(key, proxy_key)
                        and 'https://' + authority == proxy_origin
                        and (not origins or origins == [proxy_origin]))
            if not any(authority == f'{name}:{port}' or (port == 80 and authority == name)
                       for name in hosts):
                return False
            return not origins or origins == ['http://' + authority]

        def do_GET(self):
            if not self.allowed_request():
                return self.send(403,dict(error='Use the Book Chat server URL'))
            route=urlparse(self.path).path
            if auth and auth.handle_get(self, route):
                return
            if route.startswith('/books/') and route.endswith('.pdf'):
                path = client.index.pdf_files.get(route[7:-4])
                if not path or not path.is_file() or path.is_symlink():
                    return self.send(404, dict(error='PDF unavailable'))
                with path.open('rb') as pdf:
                    # Only authorized requests reach this point. Page fragments
                    # share one URL, and even same-size edits change the validator.
                    etag = '"' + hashlib.file_digest(pdf, 'sha256').hexdigest() + '"'
                    validators = self.headers.get_all('If-None-Match', [])
                    if any(tag.strip() in ('*', etag, 'W/' + etag)
                           for value in validators for tag in value.split(',')):
                        return self.send_metadata(304, None, 'application/pdf', etag=etag)
                    pdf.seek(0)
                    self.send_metadata(200, os.fstat(pdf.fileno()).st_size, 'application/pdf', etag=etag)
                    shutil.copyfileobj(pdf, self.wfile, 128 * 1024)
                return
            if route=='/api/config':
                try:
                    names = [m['name'] for m in client.backend.models()]
                    default = client.backend.model
                    if default == DEFAULT_MODEL and default not in names:
                        default = next((name for name in (PREVIOUS_MODEL, 'tokipona-ai-history-v1:latest',
                            'tokipona-math-foundation-v1:latest', 'tokipona-beyond-vibe-v1:latest')
                            if name in names), default)
                    full = getattr(client.index, 'scope', 'evaluation') == 'full'
                    vectors = client.index.semantic
                    provider = vectors.provider if vectors else None
                    label = 'MiniLM' if provider and provider.model == MINILM else getattr(provider, 'model', '')
                    retrieval = 'BM25'
                    if vectors:
                        retrieval += ' + ' + label
                        if full and vectors.done < len(vectors.parts):
                            retrieval += ' reranking'
                    models = [name for name in names if name == default or (
                        not name.startswith(('all-minilm:', 'embeddinggemma:')) and
                        name != getattr(provider, 'model', None))]
                    people = getattr(client.index, 'people', None)
                    if people and people.all_names is not None:
                        retrieval += ' + NER'
                    self.send(200,dict(version=__version__, application=role, models=models, custom_settings=custom_settings,
                        default_model=default, inference_backend=client.backend.backend,
                        embedding_backend=provider.backend if provider else 'off',
                        embedding_model=provider.model if provider else None,
                        embedding_dimension=provider.dimension if provider else None,
                        scope='full' if full else 'evaluation', answer_modes=['quote','contextual'],
                        vector_progress=dict(done=vectors.done,total=len(vectors.parts),error=vectors.error) if full and vectors else None,
                        retrieval=retrieval,
                        books=client.index.books,sources=len(client.index.rows),
                        collection=getattr(client.index,'collection',None),
                        index_scope='Full books · up to five passages. For reading only.' if full else 'Evaluation · training-referenced passages only.'))
                except (RuntimeError,OSError) as exc:
                    self.send(503,dict(error=str(exc)))
                return
            if route not in files:
                return self.send(404,dict(error='Not found'))
            asset = files[route]
            kind = {'.js':'text/javascript', '.html':'text/html', '.css':'text/css'}[asset.suffix]
            data = asset.read_bytes()
            if asset.suffix == '.html':
                data = data.replace(b'{{version}}', __version__.encode())
                if auth:
                    data = data.replace(b'<!--logout-->', b'<button id="logout">Sign out</button>')
            self.send(200,data,kind+'; charset=utf-8')

        def do_POST(self):
            if not self.allowed_request():
                return self.send(403,dict(error='Only same-origin requests are accepted'))
            login = auth and self.path in ('/api/request-code', '/api/login', '/api/logout')
            if auth and not login and not auth.authorized(self):
                return self.send(401, dict(error='Please sign in'))
            if self.path!='/api/ask' and not login:
                return self.send(404,dict(error='Not found'))
            if self.headers.get('Content-Type','').split(';')[0]!='application/json':
                return self.send(415,dict(error='Send application/json'))
            try:
                length=int(self.headers.get('Content-Length','0'))
                if not 1<=length<=16000:
                    raise ValueError('Request must be 1 to 16000 bytes')
                body=json.loads(self.rfile.read(length))
                if not isinstance(body,dict):
                    raise ValueError('Expected an object')
            except (ValueError,UnicodeError) as exc:
                return self.send(400,dict(error=str(exc)))
            if login:
                return auth.handle_post(self, body)
            if slots and not slots.acquire(blocking=False):
                return self.send(429,dict(error='The question queue is full. Please try again shortly.'))
            try:
                if not busy.acquire(timeout=90 if slots else 0):
                    return self.send(409,dict(error='The reader is busy. Please try again shortly.'))
                try:
                    self.answer_question(body)
                finally:
                    busy.release()
            finally:
                if slots:
                    slots.release()

        def answer_question(self, body):
            try:
                result=client.ask(body.get('question'),body.get('model'),
                                  body.get('checker'),body.get('book',''),body.get('mode','quote'))
                if role == 'book_chat':
                    result = reading_response(result)
                self.send(200,result)
            except ValueError as exc:
                self.send(400,dict(error=str(exc)))
            except (RuntimeError,OSError) as exc:
                self.send(503,dict(error=str(exc)))
    return Handler


def reading_response(result):
    """Keep the excerpt display data without exposing model requests or review traces."""
    public = {key: result[key] for key in (
        'question', 'answer', 'mode', 'status', 'index_scope', 'sources', 'warning', 'suggested_question',
        'suggested_questions', 'timing'
    ) if key in result}
    public['candidates'] = next((event['candidates'] for event in result['trace']
                                 if event['stage'] == 'quote_candidates'), [])
    return public


def serve(args, index, vectors, log_folder, files, role):
    settings = Settings.load(args, web=True)
    endpoint = os.environ.pop('TOKIPONA_RUNPOD_ENDPOINT', '')
    key = os.environ.pop('TOKIPONA_RUNPOD_KEY', '')
    if getattr(args, 'runpod', False) and not key:
        import getpass
        import sys
        if not sys.stdin.isatty():
            raise ValueError('Set TOKIPONA_RUNPOD_KEY or run from an interactive terminal')
        key = getpass.getpass('Runpod API key (hidden, this session only): ').strip()
        if not key:
            raise ValueError('A Runpod API key is required')
    try:
        backend = inference(settings)
        if settings.backend == 'ollama' and settings.model:
            if settings.model not in {m['name'] for m in backend.models()}:
                raise ValueError(f'Unavailable Ollama model: {settings.model}')
        configure_search(index, settings, vectors)
        if (endpoint or key) and role in ('book_chat', 'legacy') and log_folder == 'full-book-logs':
            if getattr(args, 'audience_hosts', ()) or getattr(args, 'bind', None) not in (None, '127.0.0.1', 'localhost'):
                raise ValueError('Runpod requires local access or the authenticated server')
            from tokipona_torch.runtime.runpod_inference import BOOK_ENDPOINT, RunpodInference
            backend = RunpodInference(backend, endpoint or BOOK_ENDPOINT, key, separate_local=True)
            print('Runpod available. Selecting it sends questions and selected passages to the GPU worker.', flush=True)
    except (ImportError, RuntimeError) as exc:
        raise ValueError(str(exc)) from exc
    client = EvidenceClient(index, logs=RUNS / log_folder, backend=backend)
    custom = any(getattr(args, key) is not None for key in (
        'config', 'backend', 'model', 'host', 'model_dir', 'threads',
        'embeddings', 'embedding_host', 'embedding_model'))
    serve_client(args, client, files, role, custom)


def serve_client(args, client, files, role, custom):
    index = client.index
    audience = getattr(args, 'audience_hosts', ())
    handler = make_handler(client, files, role, custom_settings=custom, audience_hosts=audience)
    with ThreadingHTTPServer((getattr(args, 'bind', None) or '127.0.0.1', args.port), handler) as server:
        if audience:
            print('Presentation mode. Anyone who can connect can read the books and download PDFs over HTTP.')
            for host in audience:
                print(f'Audience URL: http://{host}:{server.server_port}/chat', flush=True)
        else:
            print(f'{role}: http://127.0.0.1:{server.server_port} ({len(index.rows)} sources)', flush=True)
        if getattr(args, 'open_browser', False):
            import webbrowser
            threading.Thread(target=webbrowser.open,
                             args=(f'http://127.0.0.1:{server.server_port}/chat',), daemon=True).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
