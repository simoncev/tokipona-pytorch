"""Import the original SmolLM2 checkpoint with settings matching the trained model."""
import json
import os
from pathlib import Path
import subprocess
import sys

from scripts.train_book_assistant_v1 import sha
from tokipona_torch.training.pilot import dump

BASE=Path('models/SmolLM2-360M-Instruct')
OUT=Path('models/tokipona-base-v1')
TRAINED=Path('models/tokipona-book-v1')


def main():
    run=json.loads(Path('runs/book-assistant-full-001/run.json').read_text(encoding='utf8'))
    weights_sha=sha(BASE/'model.safetensors')
    if weights_sha!=run['model_weights_sha256']:
        raise ValueError('Original base weights differ from the training checkpoint')
    if sha(BASE/'config.json')!=run['model_config_sha256']:
        raise ValueError('Original base configuration differs from the training checkpoint')
    trained=json.loads((TRAINED/'gguf_export.json').read_text(encoding='utf8'))
    commit=subprocess.check_output(['git','-C','tools/llama.cpp','rev-parse','HEAD'],text=True).strip()
    if commit!=trained['converter_commit']:
        raise ValueError('Use the same converter revision as the trained model')
    OUT.mkdir(parents=True,exist_ok=True)
    gguf=OUT/'tokipona-base-v1-Q8_0.gguf'
    manifest_path=OUT/'export.json'
    if manifest_path.exists():
        manifest=json.loads(manifest_path.read_text(encoding='utf8'))
        if manifest['base_weights_sha256']!=weights_sha or manifest['gguf_sha256']!=sha(gguf):
            raise ValueError('Existing baseline export changed; preserve it')
    else:
        if gguf.exists(): raise ValueError('Unverified baseline GGUF exists; preserve it')
        partial=OUT/'tokipona-base-v1-Q8_0.partial.gguf'
        env=dict(os.environ,HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',OMP_NUM_THREADS='2')
        subprocess.run([sys.executable,'tools/llama.cpp/convert_hf_to_gguf.py',str(BASE),
                        '--outtype','q8_0','--outfile',str(partial)],check=True,env=env)
        partial.replace(gguf)
        manifest=dict(source_model='HuggingFaceTB/SmolLM2-360M-Instruct',adapter_applied=False,
                      base_weights_sha256=weights_sha,base_config_sha256=sha(BASE/'config.json'),
                      converter_commit=commit,quantization='Q8_0',gguf_sha256=sha(gguf))
        dump(manifest_path,manifest)
    trained_modelfile=(TRAINED/'Modelfile').read_text(encoding='utf8')
    _,separator,settings=trained_modelfile.partition('\n')
    if not separator: raise ValueError('Trained Modelfile is incomplete')
    modelfile=f'FROM "{gguf.resolve().as_posix()}"\n'+settings
    (OUT/'Modelfile').write_text(modelfile,encoding='utf8')
    manifest.update(ollama_model='tokipona-base-v1',
        matching_settings='Same template, system instruction, context, decoding, stops, and CPU parameters as tokipona-book-v1; only weights differ.',
        modelfile_sha256=sha(OUT/'Modelfile'),reference_trained_modelfile_sha256=sha(TRAINED/'Modelfile'))
    dump(manifest_path,manifest)
    subprocess.run(['ollama','create','tokipona-base-v1','-f',str(OUT/'Modelfile')],check=True)
    print(json.dumps(manifest,indent=2),flush=True)


if __name__=='__main__': main()
