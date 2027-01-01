"""Read the installed worker and hash its model files with bounded memory."""
import hashlib
import json
import os
from pathlib import Path
import shutil


def check(root, name, digest):
    tag, version = name.split(':')
    manifest = root / 'manifests-v2/ollama.com/library' / tag / version
    raw = manifest.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError('Unexpected Mellum2 manifest')
    data = json.loads(raw)
    for item in [data['config'], *data['layers']]:
        path = root / 'blobs' / item['digest'].replace(':', '-')
        with path.open('rb') as stream:
            actual = hashlib.file_digest(stream, 'sha256').hexdigest()
        if 'sha256:' + actual != item['digest']:
            raise ValueError(f'Invalid blob {path.name}')
    print('Verified manifest and all blobs for', name)


if __name__ == '__main__':
    import runpod
    import worker
    if not shutil.which('ollama') or not callable(runpod.serverless.start) or not callable(worker.handler):
        raise RuntimeError('Missing Ollama or Runpod worker entry point')
    check(Path(os.environ['OLLAMA_MODELS']), worker.MODEL, worker.DIGEST)
