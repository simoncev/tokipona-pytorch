"""Controlled local Ollama chat: python -m tokipona_torch.ollama_console."""
import argparse
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from uuid import uuid4
from .book_catalog import DEFAULT_MODEL, greeting, is_hello

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OPTIONS = dict(temperature=0.0, seed=42, num_ctx=4096, num_predict=256,
                       num_thread=4, num_gpu=0, repeat_penalty=1.0)
HELP = """Enter a one-line prompt, or /paste for multiline input ending with /send.
/compare             Send the last prompt independently to both models
/model NAME          Select model and clear conversation history
/history on|off      Enable conversation or use fresh requests (default: off)
/reset               Clear conversation history
/settings            Show model, history mode, options, and log path
/system              Show the selected model's effective system instruction
/set OPTION VALUE    Change a displayed option (GPU stays 0); clear history
/request             Show the last exact JSON request sent
/exit                Quit
Inside /paste: /send submits; /cancel discards; other lines are literal text.
"""


def validate_options(options):
    for key in ('num_ctx', 'num_predict', 'num_thread'):
        if type(options[key]) is not int or options[key] < 1:
            raise ValueError(f'{key} must be a positive integer')
    if type(options['seed']) is not int:
        raise ValueError('seed must be an integer')
    for key in ('temperature', 'repeat_penalty'):
        value = options[key]
        if not math.isfinite(value) or value < 0:
            raise ValueError(f'{key} must be finite and nonnegative')
    if options['num_gpu'] != 0:
        raise ValueError('This experiment uses CPU only: num_gpu must be 0')


def parameter_map(text):
    """Ignore display ordering/spacing while preserving repeated stop values."""
    result = {}
    for line in (text or '').splitlines():
        parts = line.split(maxsplit=1)
        if parts:
            result.setdefault(parts[0], []).append(parts[1] if len(parts) == 2 else '')
    return result


class LocalAPI:
    def __init__(self, host, timeout=300):
        parsed = urlparse(host)
        if (parsed.scheme != 'http' or parsed.hostname not in ('localhost', '127.0.0.1', '::1')
                or parsed.username or parsed.password or parsed.path not in ('', '/')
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


class Journal:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        # Exclusive creation protects earlier test records.
        self.file = self.path.open('x', encoding='utf-8', newline='\n')

    def write(self, event, **fields):
        record = dict(event=event, utc=datetime.now(timezone.utc).isoformat(), **fields)
        self.file.write(json.dumps(record, ensure_ascii=False) + '\n')
        self.file.flush()

    def close(self):
        self.file.close()


class Console:
    def __init__(self, api, journal, model, compare_model, options, history=False, system=None):
        validate_options(options)
        self.api, self.journal = api, journal
        self.model, self.compare_model = model, compare_model
        self.options = dict(options)
        self.history_enabled = history
        self.history = []
        self.system_override = system
        self.snapshots = {}
        self.last_prompt = None
        self.last_request = None

    def snapshot(self, model):
        if model not in self.snapshots:
            show = self.api.call('/api/show', {'model': model})
            tags = self.api.call('/api/tags').get('models', [])
            aliases = {model, model if ':' in model else model + ':latest'}
            digest = next((r.get('digest') for r in tags
                           if r.get('name') in aliases or r.get('model') in aliases), None)
            effective_system = self.system_override if self.system_override is not None else show.get('system', '')
            # Pin a nonempty system instruction explicitly in every request.
            # With an empty inherited system, omit the system message.
            snapshot = dict(model=model, digest=digest, show=show, effective_system=effective_system,
                            system_source='override' if self.system_override is not None else 'model')
            snapshot['configuration_sha256'] = hashlib.sha256(
                json.dumps(snapshot, sort_keys=True, ensure_ascii=False).encode('utf-8')).hexdigest()
            self.snapshots[model] = snapshot
            self.journal.write('model_snapshot', **snapshot)
        return self.snapshots[model]

    def build_request(self, model, prompt, independent=False):
        snapshot = self.snapshot(model)
        messages = []
        if snapshot['effective_system']:
            messages.append(dict(role='system', content=snapshot['effective_system']))
        if self.history_enabled and not independent:
            messages.extend(deepcopy(self.history))
        messages.append(dict(role='user', content=prompt))
        return dict(model=model, messages=messages, stream=False, keep_alive='5m',
                    options=dict(self.options))

    def ask(self, model, prompt, independent=False, comparison_id=None):
        if comparison_id is None and not independent and is_hello(prompt):
            answer = greeting()
            self.journal.write('catalog', model=model, prompt=prompt, answer=answer)
            print('\nAssistant: ' + answer)
            return dict(message=dict(role='assistant', content=answer), done=True)
        body = self.build_request(model, prompt, independent)
        self.last_request = deepcopy(body)
        request_id = uuid4().hex
        self.journal.write('request', request_id=request_id, comparison_id=comparison_id,
                           independent=independent or not self.history_enabled, body=body)
        print(f'\n[{model}; {len(body["messages"])} messages; CPU; generating...]', flush=True)
        started = time.perf_counter()
        try:
            result = self.api.call('/api/chat', body)
            message = result.get('message', {})
            if result.get('done') is not True or not isinstance(message.get('content'), str):
                raise RuntimeError('Ollama returned an incomplete or malformed chat response')
        except (RuntimeError, OSError, ValueError, KeyboardInterrupt) as exc:
            self.journal.write('error', request_id=request_id, error=str(exc) or type(exc).__name__)
            raise
        elapsed = time.perf_counter() - started
        self.journal.write('response', request_id=request_id, elapsed_seconds=elapsed, body=result)
        answer = message['content']
        print('\nAssistant: ' + answer)
        print(f'[{elapsed:.2f}s; input tokens={result.get("prompt_eval_count", "?")}; '
              f'output tokens={result.get("eval_count", "?")}; stop={result.get("done_reason", "?")}]')
        if result.get('done_reason') == 'length':
            print('Output reached the token limit; the answer may be incomplete.')
        if self.history_enabled and not independent:
            self.history.extend([dict(role='user', content=prompt), deepcopy(message)])
        return result

    def compare(self, prompt):
        # Comparison always starts fresh; neither answer enters conversation history.
        snapshots = [self.snapshot(m) for m in (self.model, self.compare_model)]
        for key, label in (('effective_system', 'system instructions'),):
            if snapshots[0][key] != snapshots[1][key]:
                print(f'Comparison notice: model {label} differ (see /system and log).')
        if snapshots[0]['show'].get('template') != snapshots[1]['show'].get('template'):
            print('Comparison notice: model chat templates differ (recorded in log).')
        if parameter_map(snapshots[0]['show'].get('parameters')) != parameter_map(snapshots[1]['show'].get('parameters')):
            print('Comparison notice: stored model parameters differ (recorded in log).')
        comparison_id = uuid4().hex
        for model in (self.model, self.compare_model):
            self.ask(model, prompt, independent=True, comparison_id=comparison_id)

    def settings(self):
        print(json.dumps(dict(model=self.model, compare_model=self.compare_model,
                              history='on' if self.history_enabled else 'off (fresh requests)',
                              options=self.options, log=str(self.journal.path)), indent=2))

    def interact(self):
        print(HELP)
        while True:
            try:
                text = input('\nYou> ')
                if not text.strip():
                    continue
                command, _, value = text.strip().partition(' ')
                value = value.strip()
                if command in ('/exit', '/quit'):
                    break
                if command == '/help':
                    print(HELP)
                elif command == '/settings':
                    self.settings()
                elif command == '/system':
                    print(self.snapshot(self.model)['effective_system'] or '(No stored system instruction)')
                elif command == '/request':
                    print(json.dumps(self.last_request, ensure_ascii=False, indent=2))
                elif command == '/reset':
                    self.history.clear()
                    print('Conversation history cleared.')
                elif command == '/model':
                    if not value:
                        raise ValueError('Usage: /model MODEL_NAME')
                    self.snapshot(value)  # Validate before changing state.
                    self.model = value
                    self.history.clear()
                    self.settings()
                    print('System instruction: ' + (self.snapshot(value)['effective_system'] or '(empty)'))
                elif command == '/history':
                    if value not in ('on', 'off'):
                        raise ValueError('Usage: /history on|off')
                    self.history_enabled = value == 'on'
                    self.history.clear()
                    self.settings()
                elif command == '/set':
                    parts = value.split()
                    if len(parts) != 2 or parts[0] not in self.options:
                        raise ValueError('Usage: /set OPTION VALUE; see /settings for options')
                    key, raw = parts
                    candidate = dict(self.options)
                    candidate[key] = float(raw) if key in ('temperature', 'repeat_penalty') else int(raw)
                    validate_options(candidate)
                    self.options = candidate
                    self.history.clear()
                    self.settings()
                elif command == '/compare':
                    if self.last_prompt is None:
                        raise ValueError('Send a prompt first; /compare reuses that exact prompt.')
                    self.compare(self.last_prompt)
                elif command == '/paste':
                    print('Paste your prompt. Finish with /send on its own line; /cancel discards.')
                    lines = []
                    while True:
                        line = input('... ')
                        if line == '/cancel':
                            break
                        if line == '/send':
                            prompt = '\n'.join(lines)
                            if prompt.strip():
                                self.last_prompt = prompt
                                self.ask(self.model, prompt)
                            break
                        lines.append(line)
                elif command.startswith('/'):
                    print('Unknown command. Use /help; use /paste for literal slash-prefixed text.')
                else:
                    self.last_prompt = text
                    self.ask(self.model, text)
            except EOFError:
                break
            except KeyboardInterrupt:
                print('\nInterrupted; exiting. The server may still finish its request.')
                break
            except (OSError, RuntimeError, ValueError) as exc:
                print(f'Error: {exc}')


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--host', default='http://localhost:11434')
    parser.add_argument('--model', default=DEFAULT_MODEL)
    parser.add_argument('--compare-model', default='tokipona-base-v1')
    parser.add_argument('--compare', action='store_true', help='Compare one supplied prompt, then exit')
    prompt_group = parser.add_mutually_exclusive_group()
    prompt_group.add_argument('--prompt')
    prompt_group.add_argument('--prompt-file', type=Path, help='Read one exact UTF-8 prompt')
    parser.add_argument('--system-file', type=Path, help='Override stored system instruction with nonempty UTF-8 text')
    parser.add_argument('--history', action='store_true', help='Include earlier successful exchanges')
    parser.add_argument('--temperature', type=float, default=0.0)
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--context', type=int, default=4096)
    parser.add_argument('--max-new-tokens', type=int, default=256)
    parser.add_argument('--threads', type=int, default=4)
    parser.add_argument('--repeat-penalty', type=float, default=1.0)
    parser.add_argument('--timeout', type=float, default=300)
    parser.add_argument('--log', type=Path, help='New JSONL file; existing files are never overwritten')
    args = parser.parse_args()
    if args.compare and args.prompt is None and args.prompt_file is None:
        parser.error('--compare requires --prompt or --prompt-file')
    journal = None
    try:
        if not math.isfinite(args.timeout) or args.timeout <= 0:
            raise ValueError('timeout must be finite and positive')
        api = LocalAPI(args.host, args.timeout)
        options = dict(DEFAULT_OPTIONS, temperature=args.temperature, seed=args.seed,
                       num_ctx=args.context, num_predict=args.max_new_tokens,
                       num_thread=args.threads, repeat_penalty=args.repeat_penalty)
        validate_options(options)
        # newline='' preserves a prompt file's exact CRLF/LF characters.
        prompt = args.prompt
        if args.prompt_file:
            with args.prompt_file.open(encoding='utf-8-sig', newline='') as handle:
                prompt = handle.read()
        if prompt is not None and not prompt.strip():
            raise ValueError('Prompt cannot be empty')
        system = None
        if args.system_file:
            with args.system_file.open(encoding='utf-8-sig', newline='') as handle:
                system = handle.read()
            if not system.strip():
                raise ValueError('System override must be nonempty')
        stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
        log_path = args.log or ROOT / 'runs' / 'ollama-console' / f'{stamp}-{uuid4().hex[:8]}.jsonl'
        journal = Journal(log_path.resolve())
        journal.write('session', host=api.host, options=options, history=args.history,
                      server_version=api.call('/api/version'), python=sys.version,
                      client='tokipona_torch.ollama_console', retrieval=False)
        console = Console(api, journal, args.model, args.compare_model, options, args.history, system)
        console.settings()
        print('System instruction: ' + (console.snapshot(args.model)['effective_system'] or '(empty)'))
        if prompt is not None:
            console.last_prompt = prompt
            if args.compare:
                console.compare(prompt)
            else:
                console.ask(args.model, prompt)
        else:
            console.interact()
        return 0
    except (OSError, RuntimeError, ValueError) as exc:
        print(f'Error: {exc}', file=sys.stderr)
        if isinstance(exc, URLError):
            print('Ensure the local Ollama server is running.', file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print('\nInterrupted.', file=sys.stderr)
        return 130
    finally:
        if journal is not None:
            journal.close()


if __name__ == '__main__':
    raise SystemExit(main())
