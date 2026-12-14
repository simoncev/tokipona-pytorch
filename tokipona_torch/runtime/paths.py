"""Runtime inputs and disposable search caches."""
from ..shared.paths import INDEXES, ROOT, RUNS

BM25_DIR = INDEXES / 'bm25'
FULL_CACHE = INDEXES / 'full-books'
DEFAULT_COLLECTION = ROOT / 'collections' / 'books-v1'
MERGED_MODEL = ROOT / 'models' / 'tokipona-decoding-llms-v1'
