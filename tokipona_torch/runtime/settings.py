"""Independent settings for answer generation and semantic search."""
from dataclasses import dataclass
from pathlib import Path
import tomllib

from .paths import MERGED_MODEL
from .ollama_api import LocalAPI

MINILM = 'all-minilm:22m'
LOCAL = 'http://localhost:11434'


@dataclass(frozen=True)
class Settings:
    backend: str
    host: str
    model: str | None
    model_dir: Path
    threads: int
    embeddings: str
    embedding_host: str
    embedding_model: str

    @classmethod
    def load(cls, args, *, web):
        path = args.config
        config = tomllib.loads(path.read_text(encoding='utf-8-sig')) if path else {}
        if config.keys() - {'inference', 'embeddings'}:
            raise ValueError('Expected [inference] and [embeddings] settings')

        def section(name, keys):
            obj = config.get(name, {})
            if not isinstance(obj, dict) or obj.keys() - set(keys):
                raise ValueError(f'Invalid [{name}] settings. Allowed keys: {keys}')
            for key, value in obj.items():
                if key == 'threads':
                    if type(value) is not int or value < 1:
                        raise ValueError('threads must be a positive integer')
                elif not isinstance(value, str) or not value.strip():
                    raise ValueError(f'Invalid {name}.{key}')
            return obj

        inf = section('inference', ('backend', 'host', 'model', 'model_dir', 'threads'))
        emb = section('embeddings', ('backend', 'host', 'model'))
        backend = args.backend or inf.get('backend', 'ollama' if web else 'torch')
        embeddings = args.embeddings or emb.get('backend', 'auto' if web else 'off')
        if backend not in ('torch', 'ollama') or embeddings not in ('off', 'auto', 'ollama', 'torch'):
            raise ValueError('Unsupported inference or embedding backend')
        if backend == 'torch' and (args.model or (not args.backend and inf.get('model'))):
            raise ValueError('Use model_dir or --model-dir for PyTorch inference')
        if backend == 'ollama' and (args.model_dir or (not args.backend and inf.get('model_dir'))):
            raise ValueError('Use model or --model for Ollama inference')
        if backend == 'ollama' and getattr(args, 'adapter', None):
            raise ValueError('--adapter requires PyTorch inference')
        host = args.host or inf.get('host', LOCAL)
        embedding_host = args.embedding_host or emb.get('host', host)
        LocalAPI(host)
        LocalAPI(embedding_host)
        threads = args.threads if args.threads is not None else inf.get('threads', 4)
        if threads < 1:
            raise ValueError('threads must be positive')
        directory = args.model_dir or (path.parent / inf['model_dir'] if 'model_dir' in inf else MERGED_MODEL)
        model = args.model or inf.get('model')
        encoder = args.embedding_model or emb.get('model')
        if embeddings == 'torch':
            if not encoder:
                raise ValueError('Torch embeddings require a local encoder directory')
            encoder = str((Path(encoder) if args.embedding_model else path.parent / encoder).resolve())
        return cls(backend, host, model, directory.resolve(), threads, embeddings,
                   embedding_host, encoder or MINILM)
