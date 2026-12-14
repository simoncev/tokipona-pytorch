"""Disposable local search caches, published atomically for concurrent readers."""
import gzip
import hashlib
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
import warnings
import zlib


def checksum(key, payload):
    digest = hashlib.sha256(key.encode())
    digest.update(payload)
    return digest.hexdigest().encode()


def read_cache(path, key):
    if path is None:
        return None
    try:
        with gzip.open(path, 'rb') as stream:
            expected = stream.read(64)
            payload = stream.read()
        if expected == checksum(key, payload):
            return json.loads(payload)
    except (OSError, EOFError, ValueError, zlib.error):
        pass
    return None


def write_cache(path, key, value):
    if path is None:
        return
    temp = None
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(value, ensure_ascii=False, separators=(',', ':')).encode()
        with NamedTemporaryFile(dir=path.parent, delete=False) as output:
            temp = Path(output.name)
            with gzip.GzipFile(fileobj=output, mode='wb', compresslevel=1) as stream:
                stream.write(checksum(key, payload))
                stream.write(payload)
        temp.replace(path)
    except OSError as exc:
        warnings.warn(f'Using in-memory search because writing {path} failed: {exc}')
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)
