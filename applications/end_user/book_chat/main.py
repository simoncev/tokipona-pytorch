"""Book Chat with full-book retrieval."""
from pathlib import Path

from applications.shared.web import ANSWERS, serve, web_parser
from tokipona_torch.runtime.embeddings import full_vectors as vectors
from tokipona_torch.runtime.collection import reading_index

ASSETS = Path(__file__).resolve().parent
FILES = {
    '/chat': ASSETS / 'chat.html',
    '/chat.css': ASSETS / 'chat.css',
    '/chat.js': ASSETS / 'chat.js',
    '/answers.js': ANSWERS,
}


def launch(args, files=FILES, role='book_chat'):
    index = reading_index(getattr(args, 'collection', None))
    serve(args, index, vectors, 'full-book-logs', files, role)


if __name__ == '__main__':
    parser = web_parser(__doc__, 3000)
    parser.add_argument('--runpod', action='store_true', help='Prompt privately for a Runpod key if absent')
    parser.add_argument('--open-browser', action='store_true', help='Open Book Chat after startup')
    parser.add_argument('--collection', help='Directory containing a prepared knowledge collection')
    try:
        launch(parser.parse_args())
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
