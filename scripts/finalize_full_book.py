"""Wait for the full training checkpoint, verify reload, export, and test local Ollama."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from urllib.request import urlopen

from scripts.train_book_assistant_v1 import sha
from tokipona_torch.training.pilot import dump

RUN=Path('runs/book-assistant-full-001')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--wait',action='store_true',help='Wait for training to finish before finalizing')
    args=parser.parse_args()
    while not (RUN/'completed.json').exists():
        if not args.wait: raise ValueError('Training is not complete')
        time.sleep(10)
    os.environ['HF_HUB_OFFLINE']='1'
    os.environ['TRANSFORMERS_OFFLINE']='1'
    import torch
    from tokipona_torch.shared.model import load_adapter
    from tokipona_torch.shared.generation import generate_answer
    from applications.research.interview_cli.main import BookIndex, prompt
    from applications.shared.cli import ollama_answer
    torch.set_num_threads(4)
    model,tokenizer=load_adapter(RUN/'adapter','models/SmolLM2-360M-Instruct','cpu')
    model.eval()
    comparisons=json.loads((RUN/'before_after.json').read_text(encoding='utf8'))
    sample=comparisons[0]
    reloaded=generate_answer(model,tokenizer,sample['prompt'],128,True)
    if reloaded!=sample['after']: raise ValueError('Reloaded adapter does not reproduce the recorded generation')
    dump(RUN/'reload_verification.json',dict(generation_id=sample['id'],generation_matches=True,
         generation=reloaded,adapter_sha256=sha(RUN/'adapter/adapter_model.safetensors'),device='cpu',final_test_used=False))
    query='What advice does Hadi Hariri give about starting public speaking?'
    index=BookIndex('data/book_assistant_v1/sources/train.passages.jsonl','data/book_assistant_v1/full_v1/train.jsonl')
    sources=index.search(query,k=1)
    messages=prompt(query,sources)
    torch_answer=generate_answer(model,tokenizer,messages,256,True)
    del model
    import gc
    gc.collect()
    with (RUN/'ollama_export.log').open('w',encoding='utf8') as output:
        subprocess.run([sys.executable,'-u','-m','scripts.export_book_ollama','--create'],stdout=output,stderr=subprocess.STDOUT,check=True)
    ollama=ollama_answer('http://localhost:11434','tokipona-book-v1',messages,256,4)
    if not torch_answer['text'].strip() or not ollama.strip():
        raise ValueError('A local chat engine returned an empty answer')
    with urlopen('http://localhost:11434/api/ps',timeout=30) as response: loaded=json.load(response)
    matches=[r for r in loaded.get('models',[]) if r['name'].split(':')[0]=='tokipona-book-v1']
    if not matches or any(r.get('size_vram',0)!=0 for r in matches):
        raise ValueError('Cannot confirm CPU-only Ollama inference')
    result=dict(status='completed',question=query,source_ids=[r['id'] for r in sources],
                torch_generation=torch_answer,ollama_answer=ollama,ollama_cpu_verified=True,
                ollama_model='tokipona-book-v1',final_test_used=False,
                merged_export='models/tokipona-book-v1',
                note='Q8_0 quantization and different inference kernels can change generated wording; exact cross-engine parity is not asserted.')
    dump(RUN/'delivery.json',result)
    print(json.dumps(result,indent=2,ensure_ascii=True),flush=True)


if __name__=='__main__': main()
