"""HTTP transport shared by the reading and research applications."""
import argparse
from tokipona_torch import __version__
import os
for name in ('VSCMD_SKIP_SENDTELEMETRY','DOTNET_CLI_TELEMETRY_OPTOUT','DO_NOT_TRACK'):
    os.environ[name]='1'
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import threading
from urllib.parse import urlparse

from tokipona_torch.runtime.book_engine import EvidenceClient
from tokipona_torch.runtime.ollama_api import LocalAPI
from tokipona_torch.runtime.book_catalog import DEFAULT_MODEL, PREVIOUS_MODEL

from tokipona_torch.runtime.paths import RUNS

ANSWERS = Path(__file__).with_name('answers.js')


def web_parser(description, port):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument('--version', action='version', version=f'Tokipona {__version__}')
    parser.add_argument('--port', type=int, default=port)
    parser.add_argument('--ollama', default='http://localhost:11434')
    return parser


def make_handler(client, files, role):
    busy=threading.Lock()
    class Handler(BaseHTTPRequestHandler):
        def send(self,status,value,kind='application/json; charset=utf-8'):
            data=json.dumps(value,ensure_ascii=False).encode('utf-8') if kind.startswith('application/json') else value
            self.send_response(status)
            self.send_header('Content-Type',kind)
            self.send_header('Content-Length',str(len(data)))
            self.send_header('Cache-Control','no-store')
            self.send_header('X-Content-Type-Options','nosniff')
            self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write(data)

        def local_request(self):
            expected=f'127.0.0.1:{self.server.server_port}'
            host=self.headers.get('Host','')
            return host in (expected,f'localhost:{self.server.server_port}')

        def do_GET(self):
            if not self.local_request():
                return self.send(403,dict(error='Use the local client URL'))
            route=urlparse(self.path).path
            if route.startswith('/books/') and route.endswith('.pdf'):
                path = client.index.pdf_files.get(route[7:-4])
                if not path or not path.is_file() or path.is_symlink():
                    return self.send(404, dict(error='PDF unavailable'))
                return self.send(200, path.read_bytes(), 'application/pdf')
            if route=='/api/config':
                try:
                    models=client.api.call('/api/tags').get('models',[])
                    names = {m['name'] for m in models}
                    default = next((name for name in (DEFAULT_MODEL, PREVIOUS_MODEL, 'tokipona-ai-history-v1:latest', 'tokipona-math-foundation-v1:latest', 'tokipona-beyond-vibe-v1:latest') if name in names), DEFAULT_MODEL)
                    full=getattr(client.index,'scope','evaluation')=='full'
                    vectors=client.index.semantic
                    building=full and vectors and vectors.done<len(vectors.parts)
                    self.send(200,dict(version=__version__,application=role,models=[m['name'] for m in models if not m['name'].startswith(('all-minilm:', 'embeddinggemma:'))],default_model=default,
                        scope='full' if full else 'evaluation', answer_modes=['quote','contextual'],
                        vector_progress=dict(done=vectors.done,total=len(vectors.parts),error=vectors.error) if full and vectors else None,
                        retrieval='BM25 + MiniLM reranking' if building else 'BM25 + MiniLM' if vectors else 'BM25',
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
            self.send(200,data,kind+'; charset=utf-8')

        def do_POST(self):
            origin=self.headers.get('Origin')
            if not self.local_request() or (origin and origin not in
                (f'http://127.0.0.1:{self.server.server_port}',f'http://localhost:{self.server.server_port}')):
                return self.send(403,dict(error='Only same-origin local requests are accepted'))
            if self.path!='/api/ask':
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
            if not busy.acquire(blocking=False):
                return self.send(409,dict(error='A question is already running; wait for its result'))
            try:
                result=client.ask(body.get('question'),body.get('model',DEFAULT_MODEL),
                                  body.get('checker'),body.get('book',''),body.get('mode','quote'))
                if role == 'book_chat':
                    result = reading_response(result)
                self.send(200,result)
            except ValueError as exc:
                self.send(400,dict(error=str(exc)))
            except (RuntimeError,OSError) as exc:
                self.send(503,dict(error=str(exc)))
            finally:
                busy.release()
    return Handler


def reading_response(result):
    """Keep the excerpt display data without exposing model requests or review traces."""
    public = {key: result[key] for key in (
        'question', 'answer', 'mode', 'status', 'index_scope', 'sources', 'warning'
    ) if key in result}
    public['candidates'] = next((event['candidates'] for event in result['trace']
                                 if event['stage'] == 'quote_candidates'), [])
    return public


def serve(args, index, vectors, log_folder, files, role):
    api = LocalAPI(args.ollama, timeout=120)
    try:
        index.semantic = vectors(index, api)
    except (ImportError, RuntimeError, OSError, ValueError, KeyError, StopIteration) as exc:
        print(f'MiniLM unavailable, using BM25: {exc}', flush=True)
    client = EvidenceClient(index, api, RUNS / log_folder)
    handler = make_handler(client, files, role)
    with ThreadingHTTPServer(('127.0.0.1', args.port), handler) as server:
        print(f'{role}: http://127.0.0.1:{server.server_port} ({len(index.rows)} sources)', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
