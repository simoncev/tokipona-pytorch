"""Build a self-contained Windows x64 reader using the active CPU environment."""
import argparse
from importlib.metadata import distribution
import json
from pathlib import Path
import platform
import shutil
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED

from tokipona_torch import __version__
from tokipona_torch.shared.collection import read_collection, sha256
from tokipona_torch.shared.paths import ROOT

HERE = Path(__file__).resolve().parent
NAME = f'Tokipona-{__version__}-win-x64'
MODEL = 'models/tokipona-decoding-llms-v1'
BOOKS = 'collections/books-v1'
WEIGHTS = ('config.json', 'model.safetensors', 'generation_config.json', 'tokenizer.json',
           'tokenizer_config.json', 'chat_template.jinja', 'special_tokens_map.json',
           'vocab.json', 'merges.txt')


def artifacts(collection, model):
    manifest, sources, _, digest = read_collection(collection)
    files = {f'{BOOKS}/{name}': collection / name for name in ('manifest.json', 'passages.jsonl')}
    for source in sources.values():
        files[f'{BOOKS}/sources/{source.name}'] = source
    for name in WEIGHTS:
        path = model / name
        if not path.is_file() or path.is_symlink() or not path.stat().st_size:
            raise ValueError(f'Missing model artifact: {name}')
        files[f'{MODEL}/{name}'] = path
    return files, dict(name=manifest['name'], books=len(sources), sha256=digest)


def reader_files():
    for folder in ('tokipona_torch', 'applications', 'applications/end_user'):
        yield f'{folder}/__init__.py'
    for folder in ('tokipona_torch/shared', 'tokipona_torch/runtime', 'applications/shared',
                   'applications/end_user/book_cli', 'applications/end_user/book_chat'):
        for path in sorted((ROOT / folder).glob('*.py')):
            yield path.relative_to(ROOT).as_posix()
    yield 'applications/shared/answers.js'
    for ext in ('html', 'css', 'js'):
        yield f'applications/end_user/book_chat/chat.{ext}'
    for profile in ('torch-bm25', 'ollama-minilm'):
        yield f'config/{profile}.toml'


def packages():
    from packaging.requirements import Requirement
    from packaging.utils import canonicalize_name
    todo = ['torch', 'transformers', 'sentencepiece']
    seen = set()
    while todo:
        name = canonicalize_name(todo.pop())
        if name in seen:
            continue
        seen.add(name)
        package = distribution(name)
        if name == 'torch' and '+cpu' not in package.version:
            raise ValueError('Build with a CPU-only PyTorch wheel')
        for raw in package.requires or ():
            requirement = Requirement(raw)
            if not requirement.marker or requirement.marker.evaluate():
                if distribution(requirement.name).version not in requirement.specifier:
                    raise ValueError(f'Unsatisfied dependency: {raw}')
                todo.append(requirement.name)
        if not package.files:
            raise ValueError(f'No installed file list for {name}')
        yield package


def bootstrap(target):
    base = Path(sys.base_prefix)
    tag = f'python{sys.version_info.major}{sys.version_info.minor}'
    target.mkdir()
    for name in ('python.exe', 'python3.dll', tag + '.dll', 'LICENSE.txt'):
        shutil.copyfile(base / name, target / name)
    for dll in base.glob('vcruntime*.dll'):
        shutil.copyfile(dll, target / dll.name)
    shutil.copytree(base / 'DLLs', target / 'DLLs', ignore=shutil.ignore_patterns('*tk*', 'tcl*.dll'))
    shutil.copytree(base / 'Lib', target / 'Lib', ignore=shutil.ignore_patterns(
        'site-packages', '__pycache__', 'test', 'tests', 'idlelib', 'tkinter', 'ensurepip', 'venv'))
    (target / (tag + '._pth')).write_text('Lib\nDLLs\nLib/site-packages\n../app\n', encoding='ascii')


def payload(path, files):
    versions = {}
    with ZipFile(path, 'w', compression=ZIP_DEFLATED, compresslevel=1) as archive:
        for name in reader_files():
            archive.write(ROOT / name, 'app/' + name)
        for name in ('Book Chat.cmd', 'Book CLI.cmd', 'README.txt'):
            archive.write(HERE / name, name)
        for package in packages():
            versions[package.name] = package.version
            for entry in sorted(package.files):
                if ('..' in entry.parts or '__pycache__' in entry.parts or entry.is_absolute()
                        or entry.suffix in ('.pyc', '.lib', '.pdb', '.pth')
                        or entry.as_posix().startswith('torch/include/')):
                    continue
                archive.write(package.locate_file(entry), 'python/Lib/site-packages/' + entry.as_posix())
        print('Packing model and books', flush=True)
        for name, source in files.items():
            method = ZIP_STORED if source.suffix in ('.pdf', '.epub', '.safetensors') else ZIP_DEFLATED
            archive.write(source, 'app/' + name, compress_type=method)
    return versions


def build(output, collection, model):
    if sys.platform != 'win32' or platform.machine().lower() not in ('amd64', 'x86_64') or sys.maxsize < 2**32:
        raise ValueError('Run the builder on Windows x64 with 64-bit CPython')
    if output.exists():
        raise FileExistsError(f'Choose a new output filename: {output}')
    files, catalog = artifacts(collection.resolve(), model.resolve())
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as tmp:
        stage = Path(tmp) / 'setup'
        stage.mkdir()
        bootstrap(stage / 'python')
        for name in ('Install.cmd', 'install.py'):
            shutil.copyfile(HERE / name, stage / name)
        versions = payload(stage / 'reader.zip', files)
        hashes = {p.relative_to(stage).as_posix(): sha256(p)
                  for p in sorted(stage.rglob('*')) if p.is_file()}
        info = dict(format=1, version=__version__, python=platform.python_version(),
                    packages=versions, collection=catalog, files=hashes)
        (stage / 'manifest.json').write_text(json.dumps(info, indent=2), encoding='utf8')
        result = Path(tmp) / 'release.zip'
        with ZipFile(result, 'w', compression=ZIP_DEFLATED, compresslevel=1) as archive:
            for name in [*hashes, 'manifest.json']:
                archive.write(stage / name, name, compress_type=ZIP_STORED if name == 'reader.zip' else ZIP_DEFLATED)
        result.rename(output)
    print(output, sha256(output))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--collection', type=Path, default=ROOT / BOOKS)
    parser.add_argument('--model-dir', type=Path, default=ROOT / MODEL)
    parser.add_argument('--output', type=Path, default=ROOT / 'dist' / (NAME + '.zip'))
    args = parser.parse_args()
    try:
        build(args.output.resolve(), args.collection, args.model_dir)
    except (ValueError, OSError, ImportError) as error:
        parser.error(str(error))
