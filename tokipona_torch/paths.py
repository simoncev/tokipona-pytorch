"""Storage shared by the applications, deployment scripts and archive tools."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / 'runs'
INDEXES = ROOT / 'indexes'
ARCHIVE = ROOT / 'archive' / 'training'
FINAL_RUN = 'decoding-llms-incremental-v1-001'
FINAL_TRAINING = ROOT / 'models' / 'tokipona-decoding-llms-v1' / 'training'
LEGACY_ADAPTER = ARCHIVE / 'book-assistant-full-001' / 'adapter'


def manifest_input(filename):
    """Resolve recorded paths without changing the hashes of frozen manifests."""
    path = Path(str(filename).replace('\\', '/'))
    if path.parent == Path('book_sources') and path.suffix == '.json':
        folder = 'catalog' if path.name in ('chat_catalog.json', 'living_by_the_code.json') else 'protocols'
        return ROOT / folder / path.name
    return ROOT / path
