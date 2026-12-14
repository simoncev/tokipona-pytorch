"""Storage shared by the applications, deployment scripts and archive tools."""
from pathlib import Path

from .runtime.paths import MERGED_MODEL
from .shared.paths import INDEXES, ROOT, RUNS

ARCHIVE = ROOT / 'archive' / 'training'
FINAL_RUN = 'decoding-llms-incremental-v1-001'
FINAL_TRAINING = MERGED_MODEL / 'training'
FINAL_ADAPTER = FINAL_TRAINING / 'adapter'
LEGACY_ADAPTER = ARCHIVE / 'book-assistant-full-001' / 'adapter'


def manifest_input(filename):
    """Compatibility entry point for 0.1 training scripts."""
    from .training.paths import manifest_input as resolve
    return resolve(filename)
