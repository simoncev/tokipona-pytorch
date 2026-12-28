"""Build a private allowlisted transfer archive after checking the full dataset."""
from pathlib import Path
import zipfile
from scripts.train_mellum2 import DEFAULT_DATA, load_data


def build():
    print({k:len(v) for k,v in load_data(DEFAULT_DATA).items()})
    target = Path('runs/tokipona-runpod.zip')
    with zipfile.ZipFile(target.with_suffix('.tmp'),'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('scripts/__init__.py',b'')
        for name in ('scripts/train_mellum2.py','runpod/pod.py'):
            z.writestr(name,Path(name).read_bytes().replace(b'\r\n',b'\n'))
        for name in ('manifest.json','train.jsonl','validation.jsonl','test.jsonl'):
            z.write(DEFAULT_DATA/name)
    target.with_suffix('.tmp').replace(target)
    print(target)


if __name__ == '__main__':
    build()

