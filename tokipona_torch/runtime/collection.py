"""Read prepared books without opening the project catalog or parsing source text."""
from .paths import BM25_DIR, DEFAULT_COLLECTION
from .search import PassageIndex
from ..shared.collection import read_collection


class CollectionIndex(PassageIndex):
    scope = 'full'
    source_limit = 5

    def __init__(self, directory, cache=BM25_DIR):
        manifest, sources, records, digest = read_collection(directory)
        self.collection = dict(name=manifest['name'], version=manifest['version'], sha256=digest)
        self.books = {b['key']: b['title'] for b in manifest['books']}
        self.pdf_files = {k: path for k, path in sources.items() if path.suffix == '.pdf'}
        self.rows = []
        for record in records:
            key = record['book_key']
            row = dict(id=record['id'], book_key=key, book=self.books[key], text=record['text'],
                       contributor='', questions=[], pages=[], chapter=None)
            if key in self.pdf_files:
                row.update(pages=[record['page']], pdf_url=f'/books/{key}.pdf')
            else:
                row.update(chapter=record['chapter'], epub_href=record['epub_href'])
            self.rows.append(row)
        self.prepare_search(cache / 'collections' / digest if cache is not None else None)


def reading_index(directory=None):
    """Open only published artifacts, never regenerate a missing collection."""
    if directory is None:
        directory = DEFAULT_COLLECTION
        if not (directory / 'manifest.json').is_file():
            raise ValueError(f'Missing default collection at {directory}. '
                             'Install the collection or use --collection DIRECTORY.')
    return CollectionIndex(directory)
