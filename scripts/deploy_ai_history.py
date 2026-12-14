"""Install the verified Book 28 export and smoke-test the local Ollama service."""
import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

from scripts.export_knowledge_ollama import ROOT, read, save, sha
from tokipona_torch.runtime.book_catalog import DEFAULT_MODEL

NAME = 'tokipona-ai-history-v1'
OUT = ROOT / 'models' / NAME
RUN = ROOT / 'runs/ai-history-incremental-v1-001'


def deploy(port=11434, project=False):
    host = f'http://127.0.0.1:{port}'
    def api(route, body=None):
        data = json.dumps(body).encode() if body else None
        with urlopen(Request(host + '/api/' + route, data, {'Content-Type':'application/json'}), timeout=120) as response:
            return json.load(response)

    digest = sha(OUT / (NAME + '-Q8_0.gguf'))
    adapter = sha(RUN / 'adapter/adapter_model.safetensors')
    if (digest != read(OUT/'gguf_export.json')['gguf_sha256']
            or adapter != read(OUT/'export.json')['adapter_sha256']
            or adapter != read(RUN/'reload_verification.json')['adapter_sha256']):
        raise ValueError('Export verification failed')
    tag = NAME + ':latest'
    if tag not in {m['name'] for m in api('tags')['models']}:
        subprocess.run(['ollama','create',NAME,'-f',str(OUT/'Modelfile')],
                       check=True,env=dict(os.environ,OLLAMA_HOST=host))
    model = next(m for m in api('tags')['models'] if m['name']==tag)
    if digest not in api('show', {'model':tag})['modelfile']:
        raise ValueError('Installed model differs from exported GGUF')
    checks = []
    for q in ('What is the Turing test?', 'Who guarded Crete in Greek mythology?'):
        reply = api('chat',dict(model=tag,stream=False,messages=[dict(role='user',content=q)],
                                 options=dict(num_gpu=0,num_thread=4,num_predict=96)))
        answer = reply['message']['content'].strip()
        if not answer or not reply['done']:
            raise RuntimeError('Incomplete Ollama response')
        checks.append(dict(question=q,answer=answer,done_reason=reply.get('done_reason')))
    now = datetime.now(timezone.utc).isoformat()
    prefix = 'project_' if project else ''
    save(OUT/(prefix+'ollama_smoke.json'),dict(utc=now,checks=checks))
    save(OUT/(prefix+'deployment.json'),dict(utc=now,model=tag,digest=model['digest'],size=model['size'],
         adapter_sha256=adapter,source_run=str(RUN),smoke_verified=True,store='project' if project else 'desktop'))
    print(tag, model['digest'], checks)
    if not project and DEFAULT_MODEL == tag:
        note = ROOT/'doc/incremental_training_lineage.md'
        line = '| 28 | Artificial Intelligence: An Illustrated History from Medieval Robots to Neural Networks | '
        text = note.read_text(encoding='utf8')
        note.write_text(text.replace(line+'Project Ollama only',line+chr(96)+NAME+chr(96)),encoding='utf8')


if __name__ == '__main__':
    deploy()
