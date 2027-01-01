"""Runpod queue worker. Only the bundled local model is accessible."""
import json
import subprocess
import sys
import time
from urllib.request import Request, urlopen

MODEL = 'tokipona-mellum2-gpu-v1:latest'
DIGEST = 'dda12688d40f4da9513aaae08f33d27a5b7ecb5174d2128de2ca6bd58aeff2e2'


def api(route, body=None):
    data = None if body is None else json.dumps(body).encode()
    req = Request('http://127.0.0.1:11434/api/' + route, data, {'Content-Type': 'application/json'})
    with urlopen(req, timeout=180 if data else 5) as response:
        return json.load(response)


def verify():
    if not any(m['name'] == MODEL and m['digest'] == DIGEST for m in api('tags')['models']):
        raise RuntimeError('Expected GPU-trained model is missing')


def generate(payload, *, local_test=False):
    messages = payload['messages']
    if not isinstance(messages, list) or not 1 <= len(messages) <= 4 or len(json.dumps(messages)) > 100000:
        raise ValueError('Invalid messages')
    for msg in messages:
        if (set(msg) != {'role', 'content'} or msg['role'] not in ('system', 'user', 'assistant')
                or not isinstance(msg['content'], str)):
            raise ValueError('Invalid message')
    options = dict(num_ctx=4096, num_predict=384, seed=42, temperature=0)
    if local_test:
        options.update(num_gpu=0, num_thread=4)
    result = api('chat', dict(model=MODEL, messages=messages, format=payload['format'],
                              options=options, keep_alive='5m', stream=False))
    vram = next((m['size_vram'] for m in api('ps')['models'] if m['digest'] == DIGEST), 0)
    if not local_test and not vram:
        raise RuntimeError('No GPU model allocation')
    return dict(digest=DIGEST, vram=vram, response=result)


def handler(job):
    return generate(job['input'])


def smoke():
    verify()
    output = generate(dict(messages=[dict(role='user', content='Reply with status OK in JSON.')],
                           format={'type': 'object', 'properties': {'status': {'type': 'string', 'enum': ['OK']}},
                                   'required': ['status']}), local_test=True)
    if json.loads(output['response']['message']['content']) != {'status': 'OK'}:
        raise RuntimeError('Unexpected output')
    print('CPU smoke OK', output['digest'])


if __name__ == '__main__':
    with subprocess.Popen(['ollama', 'serve']) as server:
        try:
            for _ in range(120):
                if server.poll() is not None:
                    raise RuntimeError('Ollama exited')
                try:
                    verify()
                    break
                except OSError:
                    time.sleep(0.5)
            else:
                raise RuntimeError('Ollama startup timed out')
            if sys.argv[1:] == ['--smoke']:
                smoke()
            else:
                import runpod
                runpod.serverless.start({'handler': handler})
        finally:
            server.terminate()
