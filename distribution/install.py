"""Offline, per-user Windows installer. No project or pip imports."""
import argparse
import getpass
import hashlib
import json
import ntpath
import os
from pathlib import Path, PureWindowsPath
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import BadZipFile, ZipFile


def reserved(part):
    if hasattr(ntpath, 'isreserved'):
        return ntpath.isreserved(part)
    return PureWindowsPath(part).is_reserved()


def safe_name(name):
    path = PureWindowsPath(name)
    if (not path.parts or path.anchor or path.as_posix() != name or '..' in path.parts
            or ':' in name or any(part.endswith(('.', ' ')) or reserved(part) for part in path.parts)):
        raise ValueError(f'Unsafe package path: {name}')
    return name


def verify(source):
    info = json.loads((source / 'manifest.json').read_text(encoding='utf8'))
    files = info['files']
    if info['format'] != 1 or not {'reader.zip', 'python/python.exe', 'install.py'} <= files.keys():
        raise ValueError('Invalid installer manifest')
    for name, expected in files.items():
        path = source / safe_name(name)
        if path.resolve() != path or not path.is_file():
            raise ValueError(f'Missing or redirected file: {name}')
        with path.open('rb') as stream:
            if hashlib.file_digest(stream, 'sha256').hexdigest() != expected:
                raise ValueError(f'Checksum mismatch: {name}')
    return info


def unpack(archive, stage):
    for entry in archive.infolist():
        target = stage / safe_name(entry.filename)
        target.parent.mkdir(parents=True, exist_ok=True)
        with archive.open(entry) as src, target.open('xb') as dst:
            shutil.copyfileobj(src, dst, 1024 * 1024)


def choose_server():
    print('\nChoose the server mode\n  1. Public Server\n  2. Tailscale')
    while True:
        choice = input('Select 1 or 2 > ').strip()
        if choice == '2':
            print('Tailscale will supply this device\'s .ts.net name at each startup.')
            return 'tailscale', 'auto'
        if choice == '1':
            break
        print('Enter 1 for Public Server or 2 for Tailscale.')
    label = r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?'
    while True:
        domain = input('Public domain name (for example books.example.org) > ').strip().lower()
        if len(domain) <= 253 and re.fullmatch(rf'(?:{label}\.)+[a-z]{{2,63}}', domain):
            return 'letsencrypt', domain
        print('Enter a DNS name without https://, a port or a path.')


def configure_server(path, provider, domain, runpod_key=''):
    template = path.read_text(encoding='utf-8-sig')
    for key, value in [('domain', domain), ('provider', provider)]:
        template, count = re.subn(rf'^{key}\s*=\s*"[^"]*"', f'{key} = "{value}"',
                                  template, flags=re.MULTILINE)
        if count != 1:
            raise ValueError(f'Invalid server.toml template for {key}')
    if runpod_key:
        template, count = re.subn(r'^api_key[ \t]*=[ \t]*""[ \t]*$',
                                  lambda _: 'api_key = ' + json.dumps(runpod_key),
                                  template, flags=re.MULTILINE)
        if count != 1:
            raise ValueError('Expected a blank Runpod key in server.toml')
    path.write_text(template, encoding='utf-8')


def install(source, target):
    if target.exists() or target.is_symlink():
        raise FileExistsError(f'Choose an unused installation folder: {target}')
    print('Checking installer files...', flush=True)
    info = verify(source)
    https = info.get('edition') == 'https'
    server = https or info.get('edition') == 'server'
    if https:
        provider, domain = choose_server()
        print('Optional Runpod GPU. Questions and book excerpts go to a paid worker when selected.')
        print('The key is saved in plain text in the installed server.toml. Press Enter to skip.')
        runpod_key = getpass.getpass('Runpod endpoint API key (hidden) > ').strip() if sys.stdin.isatty() else ''
    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target.parent) as temp:
        stage = Path(temp) / 'reader'
        print('Installing the private CPU runtime and books...', flush=True)
        for name in info['files']:
            if name.startswith('python/'):
                path = stage / name
                path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source / name, path)
        with ZipFile(source / 'reader.zip') as archive:
            unpack(archive, stage)
        shutil.copyfile(source / 'manifest.json', stage / 'release.json')
        print('Checking the collection and loading the model...', flush=True)
        probe = (['applications.end_user.book_chat.server', '--check'] if server else
                 ['applications.end_user.book_cli.main', '--config',
                  str(stage / 'app/config/torch-bm25.toml'), '--question', 'hello'])
        if https:
            configure_server(stage / 'server.toml', provider, domain, runpod_key)
            probe.extend(['--config', str(stage / 'server.toml')])
            if provider == 'tailscale':
                probe.append('--offline-check')
        subprocess.run([str(stage / 'python/python.exe'), '-B', '-X', 'utf8', '-m', *probe],
                       cwd=stage, env=dict(os.environ, HF_HUB_OFFLINE='1',
                                           HF_HUB_DISABLE_TELEMETRY='1', DO_NOT_TRACK='1'),
                       check=True, stdout=subprocess.DEVNULL)
        stage.rename(target)
    print(f'Installed Tokipona {info["version"]} with {info["collection"]["books"]} books.')
    if https:
        print(f'Saved {target / "server.toml"}')
        print('Runpod key saved.' if runpod_key else 'You can add a Runpod key later under [runpod].')
        if provider == 'tailscale':
            print('Tailscale selected. Connect Tailscale and enable MagicDNS and HTTPS before startup.')
        else:
            print(f'Public Server selected. Audience URL https://{domain}/tokipona/')
    launcher = 'Start Server.cmd' if https else 'Book Server.cmd' if server else 'Book Chat.cmd'
    print(f'Open {target / launcher}')
    if server and not https:
        print(f'For direct audience access open {target / "Present.cmd"} instead.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--target', type=Path)
    args = parser.parse_args()
    try:
        source = Path(__file__).resolve().parent
        edition = json.loads((source / 'manifest.json').read_text(encoding='utf8')).get('edition')
        folder = {'server': 'TokiponaServer', 'https': 'TokiponaHTTPS'}.get(edition, 'Tokipona')
        target = args.target or Path(os.environ.get('LOCALAPPDATA', Path.home())) / folder
        install(source, target.absolute())
    except (EOFError, KeyboardInterrupt):
        sys.exit('Installation cancelled.')
    except (OSError, ValueError, BadZipFile, subprocess.CalledProcessError, KeyError) as error:
        sys.exit(f'Installation failed: {error}')
