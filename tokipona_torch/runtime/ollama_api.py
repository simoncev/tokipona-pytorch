"""Local Ollama transport shared by the clients."""
import json
import time
from urllib.error import HTTPError
from urllib.parse import urlparse
from urllib.request import Request, urlopen


class LocalAPI:
    def __init__(self, host, timeout=300):
        parsed = urlparse(host)
        if (parsed.scheme != 'http' or parsed.hostname not in ('localhost', '127.0.0.1', '::1')
                or parsed.port == 0 or parsed.username is not None or parsed.password is not None or parsed.path not in ('', '/')
                or parsed.query or parsed.fragment):
            raise ValueError('Use a local HTTP origin, e.g. http://localhost:11434')
        self.host = host.rstrip('/')
        self.timeout = timeout

    def call(self, path, body=None):
        data = None if body is None else json.dumps(body, ensure_ascii=False).encode('utf-8')
        request = Request(self.host + path, data=data,
                          headers={'Content-Type': 'application/json; charset=utf-8'})
        started = time.perf_counter()
        try:
            with urlopen(request, timeout=self.timeout) as response:
                if path == '/api/chat' and body and body.get('stream'):
                    return read_chat(response, started)
                result = json.load(response)
        except HTTPError as exc:
            detail = exc.read().decode('utf-8', errors='replace')
            raise RuntimeError(f'Ollama HTTP {exc.code}: {detail}') from exc
        if result.get('error'):
            raise RuntimeError(result['error'])
        return result


def read_chat(response, started):
    parts = []
    first = None
    for line in response:
        if not line.strip():
            continue
        chunk = json.loads(line)
        if chunk.get('error'):
            raise RuntimeError(chunk['error'])
        content = chunk['message'].get('content', '')
        if content:
            if first is None:
                first = time.perf_counter() - started
            parts.append(content)
        if chunk.get('done'):
            chunk['message']['content'] = ''.join(parts)
            chunk['first_token_seconds'] = first
            return chunk
    raise RuntimeError('Ollama stream ended before completion')
