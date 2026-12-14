"""Options shared by the web launchers and book readers."""
from pathlib import Path


def add_backends(parser):
    parser.add_argument('--config', type=Path, help='Local TOML backend configuration')
    parser.add_argument('--backend', choices=('torch', 'ollama'))
    parser.add_argument('--host', '--ollama', help='Local Ollama origin')
    parser.add_argument('--model', help='Ollama model tag')
    parser.add_argument('--model-dir', type=Path, help='Local PyTorch model directory')
    parser.add_argument('--threads', type=int)
    parser.add_argument('--embeddings', choices=('auto', 'off', 'ollama', 'torch'))
    parser.add_argument('--embedding-model', help='Ollama embedding tag or local encoder directory')
    parser.add_argument('--embedding-host', help='Separate local Ollama origin for embeddings')
