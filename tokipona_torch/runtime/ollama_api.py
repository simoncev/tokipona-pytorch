"""Local Ollama transport shared by the clients."""
import json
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
        try:
            with urlopen(request, timeout=self.timeout) as response:
                result = json.load(response)
        except HTTPError as exc:
            detail = exc.read().decode('utf-8', errors='replace')
            raise RuntimeError(f'Ollama HTTP {exc.code}: {detail}') from exc
        if result.get('error'):
            raise RuntimeError(result['error'])
        return result
