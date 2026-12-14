"""Merge the completed full-book adapter and prepare/import a local Ollama model."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import torch

from scripts.train_book_assistant_v1 import sha
from tokipona_torch.shared.model import load_adapter
from applications.research.interview_cli.main import SYSTEM
from tokipona_torch.training.pilot import dump

RUN=Path('runs/book-assistant-full-001')
EXPORT=Path('models/tokipona-book-v1')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--create',action='store_true',help='Also register tokipona-book-v1 in local Ollama')
    args=parser.parse_args()
    os.environ['HF_HUB_OFFLINE']='1'
    os.environ['TRANSFORMERS_OFFLINE']='1'
    if not (RUN/'completed.json').exists(): raise ValueError('Full training must finish before export')
    import msvcrt
    lease=(RUN/'export.lock').open('a+b')
    if lease.tell()==0:
        lease.write(b'0');lease.flush()
    lease.seek(0)
    for attempt in range(120):
        try:
            msvcrt.locking(lease.fileno(),msvcrt.LK_NBLCK,1)
            break
        except OSError:
            if attempt==119: raise ValueError('Another exporter still holds the model lease')
            time.sleep(.5)
    torch.set_num_threads(2)
    checksum=sha(RUN/'adapter/adapter_model.safetensors')
    metadata=EXPORT/'export.json'
    if metadata.exists():
        record=json.loads(metadata.read_text())
        if record['adapter_sha256']!=checksum: raise ValueError('Adapter changed; version the export')
        if sha(EXPORT/'model.safetensors')!=record['merged_weights_sha256']:
            raise ValueError('Merged model changed')
    else:
        if EXPORT.exists() and any(EXPORT.iterdir()): raise ValueError('Preserve partial export; choose a new path')
        model,tokenizer=load_adapter(RUN/'adapter','models/SmolLM2-360M-Instruct','cpu')
        model=model.merge_and_unload()
        model.eval()
        EXPORT.mkdir(parents=True,exist_ok=True)
        model.save_pretrained(EXPORT,safe_serialization=True)
        tokenizer.save_pretrained(EXPORT)
        record=dict(adapter_sha256=checksum,merged_weights_sha256=sha(EXPORT/'model.safetensors'),
                    base_model='HuggingFaceTB/SmolLM2-360M-Instruct',merged=True,quantized=False)
        dump(metadata,record)
    gguf=EXPORT/'tokipona-book-v1-Q8_0.gguf'
    converter=Path('tools/llama.cpp/convert_hf_to_gguf.py')
    if not converter.exists(): raise ValueError('Set up the documented local llama.cpp converter first')
    if not gguf.exists():
        env=dict(os.environ,OMP_NUM_THREADS='2')
        temporary_gguf=EXPORT/'tokipona-book-v1-Q8_0.partial.gguf'
        subprocess.run([sys.executable,str(converter),str(EXPORT),'--outtype','q8_0',
                        '--outfile',str(temporary_gguf)],check=True,env=env)
        temporary_gguf.replace(gguf)
    commit=subprocess.check_output(['git','-C','tools/llama.cpp','rev-parse','HEAD'],text=True).strip()
    dump(EXPORT/'gguf_export.json',dict(gguf_sha256=sha(gguf),merged_weights_sha256=record['merged_weights_sha256'],
         converter_commit=commit,format='Q8_0',quantized=True))
    # Explicit ChatML template matches SmolLM2 training; never use a Llama 3 template.
    template='{{ range .Messages }}<|im_start|>{{ .Role }}\n{{ .Content }}<|im_end|>\n{{ end }}<|im_start|>assistant\n'
    modelfile=(f'FROM "{gguf.resolve().as_posix()}"\n'
               f'TEMPLATE """{template}"""\nSYSTEM """{SYSTEM}"""\n'
               'PARAMETER temperature 0\nPARAMETER num_ctx 4096\nPARAMETER num_predict 256\n'
               'PARAMETER num_gpu 0\nPARAMETER num_thread 4\nPARAMETER stop "<|im_end|>"\nPARAMETER stop "<|im_start|>"\n')
    (EXPORT/'Modelfile').write_text(modelfile,encoding='utf8')
    if args.create:
        subprocess.run(['ollama','create','tokipona-book-v1','-f',str(EXPORT/'Modelfile')],check=True)
    print(json.dumps(record,indent=2))


if __name__=='__main__': main()
