"""Export checkpoint-192 of the correction experiment as a separate Ollama tag."""
import gc
import json
import os
from pathlib import Path
import subprocess
import sys
import urllib.request

for k in ('HF_HUB_OFFLINE','TRANSFORMERS_OFFLINE','HF_HUB_DISABLE_TELEMETRY','DO_NOT_TRACK',
          'WANDB_DISABLED','VSCMD_SKIP_SENDTELEMETRY','DOTNET_CLI_TELEMETRY_OPTOUT'):
    os.environ[k] = '1'
sys.stdout.reconfigure(encoding='utf-8')
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.train_merged_keyword_base import read, rows, save, sha, utc
RUN = ROOT/'runs/corrective-merged-v1-001'
BASE = ROOT/'models/SmolLM2-360M-Instruct'
ADAPTER = RUN/'checkpoint-192'
NAME = 'tokipona-merged-keyword-corrected-v1'
OUT = ROOT/'models'/NAME


def api(endpoint, payload=None):
    body = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request('http://localhost:11434/api/'+endpoint, data=body,
                                 headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req, timeout=300) as response:
        return json.load(response)


def main():
    os.chdir(ROOT)
    completed, protocol = read(RUN/'completed.json'), read(RUN/'run.json')
    assert completed['status']=='completed' and completed['steps']==192
    assert completed['smoke'] is False and completed['reload_verified'] is True
    assert read(RUN/'reload_verification.json')['matches'] is True
    assert read(ADAPTER/'trainer_state.json')['global_step']==192
    assert sha(BASE/'model.safetensors')==protocol['base_sha256']
    parent = Path(protocol['parent'])/'adapter/adapter_model.safetensors'
    assert sha(parent)==protocol['parent_adapter_sha256']
    progress = rows(RUN/'progress.jsonl')
    assert [r['step'] for r in progress]==list(range(1,193))
    assert [[r['kind'],r['row_index']] for r in progress]==protocol['draws']
    adapter_hash = sha(ADAPTER/'adapter_model.safetensors')
    tags_before = api('tags')['models']
    existing = [r for r in tags_before if r['name']==NAME+':latest']
    if existing and not (OUT/'deployment.json').exists():
        raise ValueError('Untracked existing model tag; preserve it')
    if not OUT.exists():
        OUT.mkdir()
    if (OUT/'export.json').exists():
        record = read(OUT/'export.json')
        assert record['adapter_sha256']==adapter_hash
        assert sha(OUT/'model.safetensors')==record['merged_weights_sha256']
    else:
        if any(OUT.iterdir()):
            raise ValueError('Partial export preserved for inspection')
        import torch
        from tokipona_torch.shared.model import load_adapter
        from tokipona_torch.shared.generation import generate_answer
        torch.set_num_threads(2)
        model, tokenizer = load_adapter(ADAPTER, str(BASE), 'cpu')
        probe = rows(RUN/'probes.jsonl')[0]
        answer = generate_answer(model, tokenizer, probe['messages'], 64)
        assert answer==read(RUN/'reload_verification.json')['after']
        # The continued checkpoint contains the parent adapter state already.
        # Apply checkpoint-192 once to the original base; do not apply the parent again.
        model = model.merge_and_unload(safe_merge=True)
        model.save_pretrained(OUT, safe_serialization=True)
        tokenizer.save_pretrained(OUT)
        record = dict(source_run=str(RUN), checkpoint=str(ADAPTER), step=192,
            adapter_sha256=adapter_hash, base_weights_sha256=protocol['base_sha256'],
            merged_weights_sha256=sha(OUT/'model.safetensors'), merged=True,
            reload_answer=answer, utc=utc())
        save(OUT/'export.json', record)
        del model
        gc.collect()
    gguf = OUT/(NAME+'-Q8_0.gguf')
    if not gguf.exists():
        temporary = OUT/(NAME+'-Q8_0.partial.gguf')
        subprocess.run([sys.executable, 'tools/llama.cpp/convert_hf_to_gguf.py', str(OUT),
            '--outtype','q8_0','--outfile',str(temporary)], check=True,
            env=dict(os.environ, OMP_NUM_THREADS='2', PYTHONIOENCODING='utf-8'))
        temporary.replace(gguf)
    save(OUT/'gguf_export.json', dict(format='Q8_0', gguf_sha256=sha(gguf),
        converter_commit=subprocess.check_output(['git','-C','tools/llama.cpp','rev-parse','HEAD'],text=True).strip(),
        merged_weights_sha256=record['merged_weights_sha256']))
    system = rows(RUN/'corrections.jsonl')[0]['messages'][0]['content']
    template = '{{ range .Messages }}<|im_start|>{{ .Role }}\n{{ .Content }}<|im_end|>\n{{ end }}<|im_start|>assistant\n'
    text = (f'FROM "{gguf.as_posix()}"\nTEMPLATE """{template}"""\nSYSTEM """{system}"""\n'
            'PARAMETER temperature 0\nPARAMETER num_ctx 4096\nPARAMETER num_predict 256\n'
            'PARAMETER num_gpu 0\nPARAMETER num_thread 4\n'
            'PARAMETER stop "<|im_end|>"\nPARAMETER stop "<|im_start|>"\n')
    (OUT/'Modelfile').write_bytes(text.encode('utf-8'))
    subprocess.run(['ollama','create',NAME,'-f',str(OUT/'Modelfile')],check=True)
    tags_after = api('tags')['models']
    byname = {r['name']:r for r in tags_after}
    assert all(byname[r['name']]['digest']==r['digest'] for r in tags_before
               if r['name']!=NAME+':latest')
    checks=[]
    prompts = ["Which mathematician's name is the source of the word algorithm?",
               "The word algorithm derives from which person's name?", 'What is algorithm?']
    for q in prompts:
        response = api('chat',dict(model=NAME,stream=False,messages=[dict(role='user',content=q)],
            options=dict(temperature=0,seed=42,num_ctx=4096,num_predict=64,num_gpu=0,num_thread=4)))
        assert response.get('done') and response['message']['content'].strip()
        checks.append(dict(question=q,answer=response['message']['content'],
                           done=response['done'],done_reason=response.get('done_reason')))
    save(OUT/'ollama_smoke.json',dict(utc=utc(),checks=checks,
         caveat='Successful loading and generation; not proof of factual accuracy'))
    save(OUT/'deployment.json',dict(utc=utc(),model=NAME+':latest',
        digest=byname[NAME+':latest']['digest'],size=byname[NAME+':latest']['size'],
        adapter_sha256=adapter_hash, other_model_digests_preserved=True,
        factual_limitations_report=str(RUN/'review.md')))
    print(json.dumps(dict(model=NAME,checks=checks),ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
