"""Storage shared by the applications, deployment scripts and archive tools."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / 'runs'
INDEXES = ROOT / 'indexes'
ARCHIVE = ROOT / 'archive' / 'training'
FINAL_RUN = 'decoding-llms-incremental-v1-001'
FINAL_TRAINING = ROOT / 'models' / 'tokipona-decoding-llms-v1' / 'training'
LEGACY_ADAPTER = ARCHIVE / 'book-assistant-full-001' / 'adapter'
