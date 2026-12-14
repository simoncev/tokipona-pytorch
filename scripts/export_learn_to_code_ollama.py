"""Deploy the verified Learn to Code adapter to local Ollama."""
import gc
import json
import os
from pathlib import Path
import subprocess
import sys

from scripts.export_corrective_ollama import api
from scripts.train_merged_keyword_base import read, save, sha, utc

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / 'runs/learn-to-code-incremental-v1-001'
BASE = ROOT / 'models/SmolLM2-360M-Instruct'
ADAPTER = RUN / 'adapter'
NAME = 'tokipona-learn-to-code-v1'
TAG = NAME + ':latest'
OUT = ROOT / 'models' / NAME


def main():
    os.chdir(ROOT)
    completed = read(RUN / 'completed.json')
    run = read(RUN / 'run.json')
    protocol = run['protocol']
    verification = read(RUN / 'reload_verification.json')
    adapter_hash = sha(ADAPTER / 'adapter_model.safetensors')
    if not (completed['status'] == 'completed' and completed['smoke'] is False
            and completed['steps'] == run['completed_steps'] == 638
            and completed['reload_verified'] is True and verification['matches'] is True
            and verification['adapter_sha256'] == adapter_hash):
        raise ValueError('Verified completed adapter required')
    if sha(BASE / 'model.safetensors') != protocol['base_sha256']:
        raise ValueError('Original base weights differ from training')
    tags_before = {row['name']: row['digest'] for row in api('tags')['models']}

    metadata = OUT / 'export.json'
    if metadata.exists():
        record = read(metadata)
        if (record['adapter_sha256'] != adapter_hash
                or record['merged_weights_sha256'] != sha(OUT / 'model.safetensors')):
            raise ValueError('Existing export differs from the verified inputs')
    else:
        if OUT.exists() and any(OUT.iterdir()):
            raise ValueError('Incomplete earlier merge requires inspection')
        import torch
        from tokipona_torch.shared.model import load_adapter

        torch.set_num_threads(2)
        model, tokenizer = load_adapter(ADAPTER, str(BASE), 'cpu')
        # The saved adapter already includes all earlier incremental updates.
        merged = model.merge_and_unload(safe_merge=True)
        OUT.mkdir(parents=True, exist_ok=True)
        merged.save_pretrained(OUT, safe_serialization=True)
        tokenizer.save_pretrained(OUT)
        record = dict(source_run=str(RUN), steps=638, adapter_sha256=adapter_hash,
                      base_weights_sha256=protocol['base_sha256'],
                      merged_weights_sha256=sha(OUT / 'model.safetensors'))
        save(metadata, record)
        del merged, model
        gc.collect()

    gguf = OUT / (NAME + '-Q8_0.gguf')
    gguf_metadata = OUT / 'gguf_export.json'
    if gguf.exists() and gguf_metadata.exists():
        prior = read(gguf_metadata)
        if (prior['gguf_sha256'] != sha(gguf)
                or prior['merged_weights_sha256'] != record['merged_weights_sha256']):
            raise ValueError('Existing GGUF does not match its export record')
    else:
        temporary = OUT / (NAME + '-Q8_0.partial.gguf')
        subprocess.run([sys.executable, 'tools/llama.cpp/convert_hf_to_gguf.py', str(OUT),
                        '--outtype', 'q8_0', '--outfile', str(temporary)], check=True,
                       env=dict(os.environ, OMP_NUM_THREADS='2', PYTHONIOENCODING='utf-8'))
        temporary.replace(gguf)
        save(gguf_metadata, dict(format='Q8_0', gguf_sha256=sha(gguf),
             merged_weights_sha256=record['merged_weights_sha256'],
             converter_commit=subprocess.check_output(
                 ['git', '-C', 'tools/llama.cpp', 'rev-parse', 'HEAD'], text=True).strip()))

    template = ('{{ range .Messages }}<|im_start|>{{ .Role }}\n{{ .Content }}<|im_end|>\n'
                '{{ end }}<|im_start|>assistant\n')
    modelfile = (f'FROM "{gguf.as_posix()}"\nTEMPLATE """{template}"""\n'
                 f'SYSTEM """{protocol["system"]}"""\n'
                 'PARAMETER temperature 0\nPARAMETER num_ctx 4096\nPARAMETER num_predict 256\n'
                 'PARAMETER num_gpu 0\nPARAMETER num_thread 4\n'
                 'PARAMETER stop "<|im_end|>"\nPARAMETER stop "<|im_start|>"\n')
    (OUT / 'Modelfile').write_bytes(modelfile.encode('utf-8'))
    if TAG in tags_before:
        shown = api('show', dict(model=TAG))
        if 'sha256-' + sha(gguf) not in shown.get('modelfile', ''):
            raise ValueError('Existing Ollama tag references different weights')
    else:
        subprocess.run(['ollama', 'create', NAME, '-f', str(OUT / 'Modelfile')], check=True)

    tags_after = {row['name']: row for row in api('tags')['models']}
    checks = []
    prompts = ['What does Python input() return?',
               'In Learn to Code by Solving Problems: What does binary search require of its input list?']
    for question in prompts:
        response = api('chat', dict(model=TAG, stream=False,
            messages=[dict(role='user', content=question)],
            options=dict(temperature=0, seed=42, num_predict=96)))
        answer = response['message']['content'].strip()
        if not response.get('done') or not answer:
            raise RuntimeError('Ollama did not return a complete nonempty response')
        checks.append(dict(question=question, answer=answer, done_reason=response.get('done_reason')))

    save(OUT / 'ollama_smoke.json', dict(utc=utc(), checks=checks))
    save(OUT / 'deployment.json', dict(utc=utc(), model=TAG, digest=tags_after[TAG]['digest'],
        size=tags_after[TAG]['size'], adapter_sha256=adapter_hash, source_run=str(RUN),
        smoke_verified=True))
    print(json.dumps(dict(model=TAG, digest=tags_after[TAG]['digest'], checks=checks), indent=2))


if __name__ == '__main__':
    main()
