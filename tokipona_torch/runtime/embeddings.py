"""CPU embedding providers. Numerical dependencies load only for vector search."""
import hashlib
from pathlib import Path
from threading import Lock

from .ollama_api import LocalAPI
from .settings import MINILM
from ..shared.collection import sha256


class OllamaEmbeddings:
    backend = 'ollama'

    def __init__(self, api, model=MINILM, threads=4):
        self.api, self.model, self.threads = api, model, threads
        tags = api.call('/api/tags')['models']
        self.digest = next((m['digest'] for m in tags if m['name'] == model), None)
        if not self.digest:
            raise RuntimeError(f'Embedding model unavailable: {model}')
        # Retain the original 0.1 MiniLM cache and probe other models before allocation.
        self.dimension = 384 if model == MINILM else len(self.encode(['dimension probe'])[0])
        if not self.dimension:
            raise ValueError('Empty embedding dimension')
        self.cache_id = self.digest if model == MINILM else f'ollama:{model}:{self.digest}:{self.dimension}'

    def encode(self, texts):
        result = self.api.call('/api/embed', dict(model=self.model, input=texts,
            options=dict(num_gpu=0, num_thread=self.threads, num_ctx=512), truncate=True))
        return result['embeddings']


class TorchEmbeddings:
    """Local Hugging Face encoder with attention-masked mean pooling."""
    backend = 'torch'

    def __init__(self, directory, threads):
        import torch
        from transformers import AutoModel, AutoTokenizer
        path = Path(directory)
        if not path.is_dir():
            raise ValueError(f'Missing encoder directory: {path}')
        torch.set_num_threads(threads)
        self.model = path.name
        self.tokenizer = AutoTokenizer.from_pretrained(path, local_files_only=True)
        self.encoder = AutoModel.from_pretrained(path, local_files_only=True, use_safetensors=True).cpu().eval()
        config = self.encoder.config
        if not hasattr(config, 'hidden_size') or not hasattr(config, 'max_position_embeddings'):
            raise ValueError('Expected a transformer encoder with hidden size and position limit')
        self.dimension = config.hidden_size
        self.limit = min(512, self.tokenizer.model_max_length, config.max_position_embeddings)
        files = sorted(f for f in path.iterdir() if f.is_file() and
                       f.suffix in ('.json', '.txt', '.model', '.safetensors', '.vocab'))
        signature = ''.join(f'{f.name}:{sha256(f)};' for f in files)
        self.digest = hashlib.sha256(signature.encode()).hexdigest()
        self.cache_id = f'torch-mean-v1:{self.digest}:{self.dimension}'
        self.lock = Lock()

    def encode(self, texts):
        import torch
        with self.lock, torch.inference_mode():
            tokens = self.tokenizer(texts, truncation=True, padding=True,
                                    max_length=self.limit, return_tensors='pt')
            hidden = self.encoder(**tokens).last_hidden_state
            mask = tokens.attention_mask.unsqueeze(-1)
            return ((hidden * mask).sum(1) / mask.sum(1).clamp_min(1)).float().numpy()


def full_vectors(index, provider, *, background=True):
    from .paths import FULL_CACHE
    from .semantic_index import FullBookVectors
    return FullBookVectors(index, provider, FULL_CACHE / 'vectors', background=background)


def configure_search(index, settings, vectors):
    if settings.embeddings == 'off':
        return
    try:
        if settings.embeddings == 'torch':
            provider = TorchEmbeddings(settings.embedding_model, settings.threads)
        else:
            provider = OllamaEmbeddings(LocalAPI(settings.embedding_host, timeout=120),
                                        settings.embedding_model, settings.threads)
        index.semantic = vectors(index, provider)
    except (ImportError, RuntimeError, OSError, ValueError, KeyError, IndexError) as exc:
        if settings.embeddings != 'auto':
            raise ValueError(f'Cannot initialize embeddings: {exc}') from exc
        print(f'Embeddings unavailable, using BM25: {exc}', flush=True)
