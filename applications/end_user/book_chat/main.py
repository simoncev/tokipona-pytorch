"""Book Chat with full-book retrieval."""
from pathlib import Path

from applications.shared.web import ANSWERS, serve, web_parser
from tokipona_torch.runtime.paths import FULL_CACHE
from tokipona_torch.runtime.collection import reading_index

ASSETS = Path(__file__).resolve().parent
FILES = {
    '/chat': ASSETS / 'chat.html',
    '/chat.css': ASSETS / 'chat.css',
    '/chat.js': ASSETS / 'chat.js',
    '/answers.js': ANSWERS,
}


def vectors(index, api):
    from tokipona_torch.runtime.semantic_index import FullBookVectors
    return FullBookVectors(index, api, FULL_CACHE / 'vectors')


def launch(args, files=FILES, role='book_chat'):
    index = reading_index(getattr(args, 'collection', None))
    serve(args, index, vectors, 'full-book-logs', files, role)


if __name__ == '__main__':
    parser = web_parser(__doc__, 3000)
    parser.add_argument('--collection', help='Directory containing a prepared knowledge collection')
    try:
        launch(parser.parse_args())
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
