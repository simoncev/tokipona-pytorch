"""Export the verified knowledge-v2 adapter as a separate local Ollama model."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

# Set these before importing any ML dependencies.
for key in ('HF_HUB_OFFLINE', 'TRANSFORMERS_OFFLINE', 'HF_HUB_DISABLE_TELEMETRY',
            'DO_NOT_TRACK', 'WANDB_DISABLED'):
    os.environ[key] = '1'

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / 'runs/knowledge-sft-v2-001'
BASE = ROOT / 'models/SmolLM2-360M-Instruct'
NAME = 'tokipona-knowledge-v2'
OUT = ROOT / 'models' / NAME
EXPECTED_STEPS = 3000


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2) + '\n', encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--create', action='store_true')
    args = parser.parse_args()
    os.chdir(ROOT)
    completed = read(RUN / 'completed.json')
    if not (completed['status'] == 'completed' and completed['smoke'] is False
            and completed['steps'] == EXPECTED_STEPS and completed['reload_verified'] is True):
        raise ValueError('A verified full training run is required')
    run = read(RUN / 'run.json')
    if run['completed_steps'] != EXPECTED_STEPS or run['protocol']['smoke'] is not False:
        raise ValueError('Run metadata does not confirm the full expected training run')
    verification = read(RUN / 'reload_verification.json')
    adapter_sha = sha(RUN / 'adapter/adapter_model.safetensors')
    if not verification['matches'] or adapter_sha != verification['adapter_sha256']:
        raise ValueError('Saved adapter does not match reload verification')
    if sha(BASE / 'model.safetensors') != run['protocol']['base_sha256']:
        raise ValueError('Base weights changed')
    metadata = OUT / 'export.json'
    if metadata.exists():
        record = read(metadata)
        if record['adapter_sha256'] != adapter_sha or sha(OUT / 'model.safetensors') != record['merged_weights_sha256']:
            raise ValueError('Existing export differs; preserve it')
    else:
        if OUT.exists() and any(item != RUN for item in OUT.iterdir()):
            raise ValueError('Partial export exists; preserve it for inspection')
        import torch
        from tokipona_torch.shared.model import load_adapter
        torch.set_num_threads(2)
        model, tokenizer = load_adapter(RUN / 'adapter', str(BASE), 'cpu')
        model = model.merge_and_unload(safe_merge=True)
        model.eval()
        OUT.mkdir(parents=True, exist_ok=True)
        model.save_pretrained(OUT, safe_serialization=True)
        tokenizer.save_pretrained(OUT)
        record = dict(adapter_sha256=adapter_sha,
                      base_weights_sha256=run['protocol']['base_sha256'],
                      merged_weights_sha256=sha(OUT / 'model.safetensors'),
                      source_run=str(RUN), merged=True)
        save(metadata, record)
    gguf = OUT / (NAME + '-Q8_0.gguf')
    if not gguf.exists():
        temporary = OUT / (NAME + '-Q8_0.partial.gguf')
        subprocess.run([sys.executable, 'tools/llama.cpp/convert_hf_to_gguf.py', str(OUT),
                        '--outtype', 'q8_0', '--outfile', str(temporary)],
                       check=True, env=dict(os.environ, OMP_NUM_THREADS='2'))
        temporary.replace(gguf)
    commit = subprocess.check_output(['git', '-C', 'tools/llama.cpp', 'rev-parse', 'HEAD'], text=True).strip()
    save(OUT / 'gguf_export.json', dict(gguf_sha256=sha(gguf),
         merged_weights_sha256=record['merged_weights_sha256'],
         converter_commit=commit, format='Q8_0', quantized=True))
    template = '{{ range .Messages }}<|im_start|>{{ .Role }}\n{{ .Content }}<|im_end|>\n{{ end }}<|im_start|>assistant\n'
    modelfile = (f'FROM "{gguf.as_posix()}"\nTEMPLATE """{template}"""\n'
                 f'SYSTEM """{run["protocol"]["system"]}"""\n'
                 'PARAMETER temperature 0\nPARAMETER num_ctx 4096\nPARAMETER num_predict 256\n'
                 'PARAMETER num_gpu 0\nPARAMETER num_thread 4\n'
                 'PARAMETER stop "<|im_end|>"\nPARAMETER stop "<|im_start|>"\n')
    # Preserve the LF chat formatting used during training on Windows too.
    (OUT / 'Modelfile').write_bytes(modelfile.encode('utf-8'))
    if args.create:
        subprocess.run(['ollama', 'create', NAME, '-f', str(OUT / 'Modelfile')], check=True)
    print(json.dumps(dict(model=NAME, export=str(OUT), **record), indent=2))


if __name__ == '__main__':
    main()
