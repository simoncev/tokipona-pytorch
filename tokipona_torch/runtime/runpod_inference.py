"""Optional Runpod queue endpoint alongside the packaged CPU model."""
from http.client import HTTPSConnection
import json
import re
import time

MODEL = 'tokipona-mellum2-gpu-v1:latest'
DIGEST = 'dda12688d40f4da9513aaae08f33d27a5b7ecb5174d2128de2ca6bd58aeff2e2'


JOB_TTL_SECONDS = 600  # Includes GPU queueing and cold image download.
REMOTE_MODEL = 'runpod/' + MODEL
BOOK_ENDPOINT = 'd9aiy49ejad3iy'


class RunpodInference:
    backend = 'llama.cpp + Runpod'

    def __init__(self, local, endpoint, key, *, separate_local=False):
        if not re.fullmatch(r'[A-Za-z0-9_-]{5,80}', endpoint) or not key.strip():
            raise ValueError('Set TOKIPONA_RUNPOD_ENDPOINT to the endpoint ID and TOKIPONA_RUNPOD_KEY to its API key')
        self.local = local
        self.remote_model = REMOTE_MODEL if separate_local else MODEL
        if separate_local:
            self.backend = f'{local.backend} + Runpod'
        self.model, self.threads = local.model, local.threads
        self.endpoint, self.key = endpoint, key

    def models(self):
        return [*self.local.models(), dict(name=self.remote_model, digest=DIGEST)]

    def request(self, route, body=None):
        conn = HTTPSConnection('api.runpod.ai', timeout=30)
        try:
            data = None if body is None else json.dumps(body).encode()
            conn.request('GET' if data is None else 'POST', f'/v2/{self.endpoint}/{route}', data,
                         {'Authorization': 'Bearer ' + self.key, 'Content-Type': 'application/json'})
            response = conn.getresponse()
            if response.status != 200:
                raise RuntimeError(f'Runpod HTTP {response.status}')
            return json.load(response)
        finally:
            conn.close()

    def chat(self, request):
        if request['model'] != self.remote_model:
            if request['model'] == self.local.model or self.remote_model == REMOTE_MODEL:
                return self.local.chat(request)
            raise ValueError('Unknown model')
        payload = dict(messages=request['messages'], format=request['format'])
        deadline = time.monotonic() + JOB_TTL_SECONDS
        job = self.request('run', {'input': payload, 'policy': {'executionTimeout': 180000, 'ttl': JOB_TTL_SECONDS * 1000}})
        job_id = job.get('id', '')
        if not re.fullmatch('[a-zA-Z0-9_-]+', job_id):
            raise RuntimeError('Invalid Runpod job ID')
        while job.get('status') in ('IN_QUEUE', 'IN_PROGRESS'):
            if time.monotonic() >= deadline:
                raise RuntimeError('Runpod timed out')
            time.sleep(1)
            job = self.request('status/' + job_id)
        if job.get('status') != 'COMPLETED':
            raise RuntimeError('Runpod generation failed')
        output = job['output']
        if output['digest'] != DIGEST or output['vram'] <= 0:
            raise RuntimeError('Unexpected model or GPU allocation')
        response = output['response']
        if isinstance(response, dict):
            if 'delayTime' in job:
                response['queue_seconds'] = job['delayTime'] / 1000
            if ('first_token_seconds' not in response and response.get('eval_count', 0) > 0
                    and 'load_duration' in response and 'prompt_eval_duration' in response):
                response['first_token_seconds'] = (response['load_duration'] + response['prompt_eval_duration']) / 1e9
                response['first_token_estimated'] = True
        return response
