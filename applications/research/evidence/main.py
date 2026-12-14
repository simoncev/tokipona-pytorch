"""Evidence with training-referenced passages."""
from pathlib import Path

from applications.shared.web import ANSWERS, serve, web_parser
from tokipona_torch.runtime.paths import INDEXES

ASSETS = Path(__file__).resolve().parent
FILES = {
    '/': ASSETS / 'evidence.html',
    '/app.css': ASSETS / 'evidence.css',
    '/app.js': ASSETS / 'evidence.js',
    '/answers.js': ANSWERS,
}


def vectors(index, api):
    from tokipona_torch.runtime.semantic_index import SemanticIndex
    return SemanticIndex(index, api, INDEXES / 'embeddings')


def launch(args, files=FILES, role='evidence'):
    from applications.research.evidence.index import EvidenceIndex
    serve(args, EvidenceIndex(), vectors, 'evidence-client', files, role)


if __name__ == '__main__':
    launch(web_parser(__doc__, 8766).parse_args())
