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
LLAMA_RELEASE = 'b13304'
CADDY_RELEASE = '2.11.9'
CADDY_SHA256 = 'ad93112d335ee687100c4c9f11bced16ca590377976b7fe7883882b9e797e472'
LLAMA_SHA256 = '8faafd3b3c02daf102bfcfba21714a6299b1d71511fea34f28cf6c262e90dead'
WEIGHTS = ('config.json', 'model.safetensors', 'generation_config.json', 'tokenizer.json',
           'tokenizer_config.json', 'chat_template.jinja', 'special_tokens_map.json',
           'vocab.json', 'merges.txt')


def artifacts(collection, model, *, server=False):
    manifest, sources, _, digest = read_collection(collection)
    files = {f'{BOOKS}/{name}': collection / name for name in ('manifest.json', 'passages.jsonl')}
    for source in sources.values():
        files[f'{BOOKS}/sources/{source.name}'] = source
    catalog = dict(name=manifest['name'], books=len(sources), sha256=digest)
    if server:
        gguf = model / (model.name + '-Q8_0.gguf')
        export = json.loads((model / 'gguf_export.json').read_text(encoding='utf8'))
        if gguf.is_symlink() or sha256(gguf) != export.get('gguf_sha256') or export.get('format') != 'Q8_0':
            raise ValueError('Invalid Q8_0 model export')
        files['models/reader.gguf'] = gguf
        return files, catalog
    for name in WEIGHTS:
        path = model / name
        if not path.is_file() or path.is_symlink() or not path.stat().st_size:
            raise ValueError(f'Missing model artifact: {name}')
        files[f'{MODEL}/{name}'] = path
    return files, catalog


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


def add_engine(archive, llama_zip):
    if sha256(llama_zip) != LLAMA_SHA256:
        raise ValueError(f'Expected the verified llama.cpp {LLAMA_RELEASE} Windows CPU x64 ZIP')
    with ZipFile(llama_zip) as engine:
        names = ['llama-server.exe', 'llama-server-impl.dll', 'llama-common.dll', 'llama.dll',
                 'ggml.dll', 'ggml-base.dll', 'mtmd.dll', 'libomp.dll', 'LICENSE-LLVM-OpenMP']
        names.extend(n for n in engine.namelist() if n.startswith('ggml-cpu-') and n.endswith('.dll'))
        for name in names:
            archive.writestr('app/llama/' + name, engine.read(name))
    archive.write(HERE / 'llama-LICENSE.txt', 'app/llama/LICENSE')


def add_caddy(archive, caddy_zip):
    if sha256(caddy_zip) != CADDY_SHA256:
        raise ValueError(f'Expected the verified Caddy {CADDY_RELEASE} Windows amd64 ZIP')
    with ZipFile(caddy_zip) as proxy:
        for name in ('caddy.exe', 'LICENSE', 'README.md'):
            archive.writestr('caddy/' + name, proxy.read(name))
    for name in ('Caddyfile', 'Caddyfile.tailscale', 'book-chat.caddy', 'guest.caddy', 'email.caddy'):
        archive.write(HERE / name, 'caddy/' + name)
    for name in ('Start Server.cmd', 'Start Tailscale.cmd'):
        archive.write(HERE / name, name)
    for asset in ('login.html', 'login.js'):
        name = 'applications/end_user/book_chat/' + asset
        archive.write(ROOT / name, 'app/' + name)
    template = ROOT / 'config/server.toml'
    import tomllib
    content = template.read_text(encoding='utf-8-sig')
    settings = tomllib.loads(content)
    runpod = settings.get('runpod')
    if (not isinstance(runpod, dict) or runpod.keys() != {'endpoint_id', 'api_key'}
            or runpod['api_key'] != ''):
        raise ValueError('The distribution template requires [runpod] endpoint_id and a blank api_key')
    otp = settings.get('otp', {})
    if (otp.get('smtp_password') or otp.get('smtp_user') or
            otp.keys() - {'enabled', 'sender', 'smtp_host', 'smtp_port', 'smtp_user', 'smtp_password'}):
        raise ValueError('Remove credentials or unsupported OTP fields from the distribution template before building')
    archive.writestr('server.toml', content)
    archive.write(HERE / 'https.txt', 'README.txt')


def payload(path, files, llama_zip=None, caddy_zip=None):
    versions = {}
    with ZipFile(path, 'w', compression=ZIP_DEFLATED, compresslevel=1) as archive:
        for name in reader_files():
            if llama_zip and name.startswith(('config/', 'applications/end_user/book_cli/')):
                continue
            if not caddy_zip and name.endswith('book_chat/https_server.py'):
                continue
            if not llama_zip and name.endswith('book_chat/server.py'):
                continue
            archive.write(ROOT / name, 'app/' + name)
        if llama_zip:
            add_engine(archive, llama_zip)
            if caddy_zip:
                add_caddy(archive, caddy_zip)
            else:
                archive.write(HERE / 'Book Server.cmd', 'Book Server.cmd')
                archive.write(HERE / 'Present.cmd', 'Present.cmd')
                archive.write(HERE / 'server.txt', 'README.txt')
        else:
            for name in ('Book Chat.cmd', 'Book CLI.cmd', 'README.txt'):
                archive.write(HERE / name, name)
        for package in (() if llama_zip else packages()):
            versions[package.name] = package.version
            for entry in sorted(package.files):
                if ('..' in entry.parts or '__pycache__' in entry.parts or entry.is_absolute()
                        or entry.suffix in ('.pyc', '.lib', '.pdb', '.pth')
                        or entry.as_posix().startswith('torch/include/')):
                    continue
                archive.write(package.locate_file(entry), 'python/Lib/site-packages/' + entry.as_posix())
        print('Packing model and books', flush=True)
        for name, source in files.items():
            method = ZIP_STORED if source.suffix in ('.pdf', '.epub', '.safetensors', '.gguf') else ZIP_DEFLATED
            archive.write(source, 'app/' + name, compress_type=method)
    return versions


def build(output, collection, model, llama_zip=None, caddy_zip=None):
    if caddy_zip and not llama_zip:
        raise ValueError('--caddy-zip requires --llama-zip')
    if sys.platform != 'win32' or platform.machine().lower() not in ('amd64', 'x86_64') or sys.maxsize < 2**32:
        raise ValueError('Run the builder on Windows x64 with 64-bit CPython')
    if output.exists():
        raise FileExistsError(f'Choose a new output filename: {output}')
    files, catalog = artifacts(collection.resolve(), model.resolve(), server=bool(llama_zip))
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as tmp:
        stage = Path(tmp) / 'setup'
        stage.mkdir()
        bootstrap(stage / 'python')
        for name in ('Install.cmd', 'install.py'):
            shutil.copyfile(HERE / name, stage / name)
        versions = payload(stage / 'reader.zip', files, llama_zip, caddy_zip)
        hashes = {p.relative_to(stage).as_posix(): sha256(p)
                  for p in sorted(stage.rglob('*')) if p.is_file()}
        info = dict(format=1, version=__version__, python=platform.python_version(),
                    packages=versions, collection=catalog, files=hashes)
        if llama_zip:
            info.update(edition='server', engine='llama.cpp ' + LLAMA_RELEASE,
                        model_sha256=sha256(files['models/reader.gguf']))
        if caddy_zip:
            info.update(edition='https', caddy=CADDY_RELEASE)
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
    parser.add_argument('--llama-zip', type=Path, help='Build the CPU server with a pinned llama.cpp archive')
    parser.add_argument('--caddy-zip', type=Path, help='Bundle the pinned Caddy ZIP for HTTPS')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    try:
        name = NAME + ('-https' if args.caddy_zip else '-server' if args.llama_zip else '') + '.zip'
        build((args.output or ROOT / 'dist' / name).resolve(), args.collection, args.model_dir,
              args.llama_zip, args.caddy_zip)
    except (ValueError, OSError, ImportError) as error:
        parser.error(str(error))
