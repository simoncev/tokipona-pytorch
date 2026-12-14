"""Resolve project resources independently of the working directory."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / 'runs'
INDEXES = ROOT / 'indexes'
