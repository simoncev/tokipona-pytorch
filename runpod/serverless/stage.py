"""Stage only the pinned model manifest and referenced blobs for Docker."""
from hashlib import file_digest
import json
import os
from pathlib import Path
import re
import shutil

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'runs' / 'mellum-worker'
TAG = 'tokipona-mellum2-gpu-v1'
DIGEST = 'dda12688d40f4da9513aaae08f33d27a5b7ecb5174d2128de2ca6bd58aeff2e2'


def matches(path, digest):
    if not path.is_file():
        return False
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest() == digest


def stage():
    source = Path(os.getenv('OLLAMA_MODELS') or Path.home() / '.ollama/models')
    manifest = Path('manifests-v2/ollama.com/library') / TAG / 'latest'
    if not matches(source / manifest, DIGEST):
        raise ValueError('Expected the GPU-trained Mellum2 manifest dda12688d40f')
    data = json.loads((source / manifest).read_bytes())
    files = {manifest: DIGEST}
    for item in [data['config'], *data['layers']]:
        if not re.fullmatch('sha256:[a-f0-9]{64}', item['digest']):
            raise ValueError('Invalid blob ID')
        files[Path('blobs') / item['digest'].replace(':', '-')] = item['digest'][7:]
    for rel, digest in files.items():
        target = OUT / 'models' / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        if not matches(target, digest):
            print('Staging', rel, flush=True)
            shutil.copyfile(source / rel, target)
            if not matches(target, digest):
                raise ValueError(f'Checksum failed for {rel}')
    for name in ['Dockerfile', 'worker.py']:
        shutil.copyfile(Path(__file__).with_name(name), OUT / name)
    allowed = ['Dockerfile', 'worker.py', *('models/' + p.as_posix() for p in files)]
    (OUT / '.dockerignore').write_text('**\n' + ''.join('!' + f + '\n' for f in allowed))
    print('Verified', len(files), 'model files in', OUT)


if __name__ == '__main__':
    stage()
