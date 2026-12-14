"""Compatibility server exposing both 0.1 frontends on a selected index."""
from pathlib import Path

from applications.end_user.book_chat import main as chat
from applications.shared import web
from tokipona_torch import __version__

ASSETS = Path(__file__).resolve().parent


def legacy_files():
    from applications.research.evidence.main import FILES
    return {**chat.FILES, **FILES}


def make_handler(client):
    return web.make_handler(client, legacy_files(), 'legacy')


def main():
    parser = web.web_parser(__doc__, None)
    parser.add_argument('--scope', choices=('full', 'evaluation'), default='full')
    parser.add_argument('--collection', help='Prepared directory for the full scope')
    args = parser.parse_args()
    if args.collection and args.scope != 'full':
        parser.error('--collection requires --scope full')
    if args.scope == 'full':
        launch = chat.launch
        port = 3000
    else:
        from applications.research.evidence.main import launch
        port = 8766
    if args.port is None:
        args.port = port
    try:
        launch(args, legacy_files(), 'legacy')
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
