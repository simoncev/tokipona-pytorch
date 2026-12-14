"""Common terminal interaction and inference for book readers."""
import argparse
from functools import partial
from pathlib import Path

from tokipona_torch import __version__
from tokipona_torch.runtime.book_catalog import index_greeting, is_hello
from tokipona_torch.runtime.embeddings import configure_search, full_vectors
from tokipona_torch.runtime.inference import OllamaInference, inference
from tokipona_torch.runtime.ollama_api import LocalAPI
from tokipona_torch.runtime.settings import Settings
from .options import add_backends


def ollama_answer(host, model, messages, max_new_tokens, threads):
    return OllamaInference(LocalAPI(host), model, threads).answer(messages, max_new_tokens)


def cli_parser(description):
    import sys
    if hasattr(sys.stdout,'reconfigure'): sys.stdout.reconfigure(encoding='utf8')
    parser=argparse.ArgumentParser(description=description)
    parser.add_argument('--version', action='version', version=f'Tokipona {__version__}')
    add_backends(parser)
    parser.add_argument('--question',help='One question, then exit; omit for the interactive prompt')
    parser.add_argument('--adapter',type=Path)
    parser.add_argument('--max-new-tokens',type=int,default=256)
    return parser


def run(parser, args, index, adapter, title, make_messages):
    if args.max_new_tokens < 1:
        parser.error('Token limit must be positive')
    try:
        settings = Settings.load(args, web=False)
        if settings.embeddings != 'off' and not hasattr(index, 'books'):
            parser.error('The historical interview reader supports BM25 only')
        configure_search(index, settings, partial(full_vectors, background=False))
        backend = inference(settings, adapter)
    except (ValueError, OSError, ImportError, RuntimeError) as exc:
        parser.error(str(exc))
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
            else:
                print('\nAssistant: ' + backend.answer(messages, args.max_new_tokens))
        if args.question:
            break
