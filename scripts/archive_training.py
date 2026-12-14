"""Snapshot finished experiments without overwriting a different archived result."""
from hashlib import file_digest
from pathlib import Path
from shutil import copy2

from tokipona_torch.paths import ARCHIVE, FINAL_RUN, FINAL_TRAINING, RUNS


def digest(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').digest()


def snapshot(source: Path, destination: Path):
    files = [p for p in source.iterdir() if p.is_file()
             and p.suffix in ('.json', '.jsonl', '.md')
             and p.name not in ('heartbeat.json', 'process.json')]
    files.extend(p for p in (source/'adapter').rglob('*') if p.is_file())
    for path in files:
        target = destination / path.relative_to(source)
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            copy2(path, target)
        if digest(path) != digest(target):
            raise ValueError(f'Archive differs from working copy at {target}')
    return len(files)


def main():
    for run in sorted(RUNS.iterdir()):
        if 'smoke' in run.name or not (run/'completed.json').is_file():
            continue
        destination = FINAL_TRAINING if run.name == FINAL_RUN else ARCHIVE/run.name
        print(run.name, snapshot(run, destination), 'files verified')


if __name__ == '__main__':
    main()
