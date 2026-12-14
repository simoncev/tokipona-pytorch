"""Common terminal interaction and inference for book readers."""
import argparse
import json
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlparse

from tokipona_torch import __version__
from tokipona_torch.runtime.book_catalog import DEFAULT_MODEL, index_greeting, is_hello
from tokipona_torch.shared.paths import ROOT
from tokipona_torch.runtime.paths import MERGED_MODEL


def ollama_answer(host,model,messages,max_new_tokens,threads):
    parsed=urlparse(host)
    if parsed.scheme!='http' or parsed.hostname not in ('localhost','127.0.0.1','::1'):
        raise ValueError('Use a local Ollama HTTP endpoint')
    body=dict(model=model,messages=messages,stream=False,keep_alive='5m',
              options=dict(temperature=0,num_predict=max_new_tokens,num_ctx=4096,num_gpu=0,num_thread=threads,seed=42))
    request=Request(host.rstrip('/')+'/api/chat',data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
    with urlopen(request,timeout=300) as response: result=json.load(response)
    if result.get('error'): raise RuntimeError(result['error'])
    return result['message']['content']


def cli_parser(description):
    import sys
    if hasattr(sys.stdout,'reconfigure'): sys.stdout.reconfigure(encoding='utf8')
    parser=argparse.ArgumentParser(description=description)
    parser.add_argument('--version', action='version', version=f'Tokipona {__version__}')
    parser.add_argument('--backend',choices=('torch','ollama'),default='torch')
    parser.add_argument('--question',help='One question, then exit; omit for the interactive prompt')
    parser.add_argument('--adapter',type=Path)
    parser.add_argument('--model',default=DEFAULT_MODEL)
    parser.add_argument('--host',default='http://localhost:11434')
    parser.add_argument('--max-new-tokens',type=int,default=256)
    parser.add_argument('--threads',type=int,default=4)
    return parser


def run(parser, args, index, adapter, title, make_messages):
    if min(args.max_new_tokens,args.threads)<1: parser.error('Token limit and threads must be positive')
    if args.backend=='torch':
        import os
        os.environ['HF_HUB_OFFLINE']='1'
        import torch
        from tokipona_torch.shared.model import load_adapter, load_base
        from tokipona_torch.shared.generation import generate_answer
        torch.set_num_threads(args.threads)
        if adapter is None:
            if not (MERGED_MODEL / 'model.safetensors').is_file():
                parser.error(f'Missing merged model at {MERGED_MODEL}. Install it or use --backend ollama.')
            model, tokenizer, _ = load_base(MERGED_MODEL, 'cpu')
        else:
            model, tokenizer = load_adapter(adapter, str(ROOT / 'models/SmolLM2-360M-Instruct'), 'cpu')
        model.eval()
    if not args.question:
        print(title, '- local book chat. Enter /exit to finish.')
    while True:
        try:
            question = args.question or input('\nYou: ').strip()
        except (EOFError, KeyboardInterrupt):
            break
        if question.lower() in ('/exit', '/quit'):
            break
        if is_hello(question) and hasattr(index, 'books'):
            print(index_greeting(index))
        elif question:
            messages = make_messages(index, question)
            if not messages:
                print('No matching passage was found in the available book sources.')
            elif args.backend == 'torch':
                print('\nAssistant: ' + generate_answer(model, tokenizer, messages, args.max_new_tokens))
            else:
                answer = ollama_answer(args.host, args.model, messages, args.max_new_tokens, args.threads)
                print('\nAssistant: ' + answer)
        if args.question:
            break
