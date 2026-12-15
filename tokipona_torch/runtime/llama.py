"""Managed, loopback-only llama.cpp inference for the CPU server."""
from contextlib import contextmanager
from http.client import HTTPConnection
import json
import os
import secrets
import socket
import subprocess
import time

from ..shared.collection import sha256


class LlamaInference:
    backend = 'llama.cpp'

    def __init__(self, model, threads, port, key):
        self.model = model.stem
        self.digest = sha256(model)
        self.threads = threads
        self.port = port
        self.key = key

    def models(self):
        return [dict(name=self.model, digest=self.digest)]

    def request(self, route, body=None, timeout=180):
        conn = HTTPConnection('127.0.0.1', self.port, timeout=timeout)
        try:
            conn.request('GET' if body is None else 'POST', route,
                         None if body is None else json.dumps(body).encode(),
                         {'Authorization': 'Bearer ' + self.key, 'Content-Type': 'application/json'})
            response = conn.getresponse()
            if response.status == 503:
                raise ConnectionError('Model loading')
            if response.status != 200:
                raise RuntimeError(f'llama.cpp {route} returned HTTP {response.status}')
            return json.load(response)
        finally:
            conn.close()

    def chat(self, request):
        body = dict(model=self.model, messages=request['messages'], stream=False,
                    temperature=0, seed=42, max_tokens=request['options']['num_predict'],
                    response_format=dict(type='json_schema', json_schema=dict(
                        name='book_answer', strict=True, schema=request['format'])))
        choice = self.request('/v1/chat/completions', body)['choices'][0]
        return dict(done=choice['finish_reason'] == 'stop', done_reason=choice['finish_reason'],
                    message=dict(content=choice['message']['content']))


@contextmanager
def local_server(executable, model, threads):
    if threads < 1 or not executable.is_file() or not model.is_file():
        raise ValueError('Expected llama-server.exe, a GGUF model and a positive CPU thread count')
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
    backend = LlamaInference(model, threads, port, secrets.token_hex(32))
    command = [str(executable), '--model', str(model), '--alias', backend.model,
               '--host', '127.0.0.1', '--port', str(port), '--threads', str(threads),
               '--n-gpu-layers', '0', '--ctx-size', '4096', '--parallel', '1',
               '--no-ui', '--no-slots', '--no-mmproj']
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith('LLAMA_')}
    env['LLAMA_API_KEY'] = backend.key
    process = subprocess.Popen(command, cwd=executable.parent, env=env, stdin=subprocess.DEVNULL,
                               creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    try:
        deadline = time.monotonic() + 120
        while process.poll() is None:
            try:
                models = backend.request('/v1/models', timeout=2)
                if any(m['id'] == backend.model for m in models['data']):
                    break
            except OSError:
                pass
            if time.monotonic() >= deadline:
                raise RuntimeError('Timed out loading llama.cpp')
            time.sleep(0.3)
        else:
            raise RuntimeError(f'llama.cpp exited during startup ({process.returncode})')
        yield backend
    finally:
        if process.poll() is None:
            process.terminate()
        process.wait()
