"""Catalog messages for the active index and the standalone console."""
from ..shared.collection import read_collection
from .paths import DEFAULT_COLLECTION

DEFAULT_MODEL = 'tokipona-decoding-llms-v1:latest'
PREVIOUS_MODEL = 'tokipona-think-algorithms-v1:latest'


def is_hello(question):
    return question.strip().casefold().rstrip('!.?') == 'hello'


def index_greeting(index):
    collection = getattr(index, 'collection', None)
    return greeting(index.books.values(), name=collection['name'] if collection else 'Searchable books')


def greeting(indexed_titles=None, *, name='Searchable books'):
    if indexed_titles is None:
        if not (DEFAULT_COLLECTION / 'manifest.json').is_file():
            return 'Hello! No default book collection is installed.'
        manifest, _, _, _ = read_collection(DEFAULT_COLLECTION)
        name = manifest['name']
        indexed_titles = (book['title'] for book in manifest['books'])
    titles = sorted(indexed_titles)
    heading = f'Hello! {name} ({len(titles)} books)'
    return '\n'.join([heading, ''] + [f'{i}. {title}' for i, title in enumerate(titles, 1)])
