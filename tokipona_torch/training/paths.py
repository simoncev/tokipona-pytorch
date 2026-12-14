"""Resolve input locations for recorded training protocols."""
from pathlib import Path

from ..shared.paths import ROOT


def manifest_input(filename):
    """Resolve recorded paths without changing the hashes of frozen manifests."""
    path = Path(str(filename).replace('\\', '/'))
    if path.parent == Path('book_sources') and path.suffix == '.json':
        folder = 'catalog' if path.name in ('chat_catalog.json', 'living_by_the_code.json') else 'protocols'
        return ROOT / folder / path.name
    return ROOT / path
