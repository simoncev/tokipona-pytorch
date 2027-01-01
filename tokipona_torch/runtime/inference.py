"""Local CPU text generation for terminal and structured web requests."""
import json
from itertools import combinations
import os

from .book_catalog import DEFAULT_MODEL
from .ollama_api import LocalAPI
from ..shared.collection import sha256
from ..shared.paths import ROOT


class OllamaInference:
    backend = 'ollama'

    def __init__(self, api, model=None, threads=4):
        self.api, self.model, self.threads = api, model or DEFAULT_MODEL, threads

    def models(self):
        return self.api.call('/api/tags')['models']

    def chat(self, request):
        if isinstance(self.api, LocalAPI) and 'format' in request:
            request = dict(request, stream=True)
        return self.api.call('/api/chat', request)

    def answer(self, messages, limit):
        result = self.chat(dict(model=self.model, messages=messages, stream=False, keep_alive='5m',
            options=dict(temperature=0, num_predict=limit, num_ctx=4096, num_gpu=0,
                         num_thread=self.threads, seed=42)))
        return result['message']['content']


def response_prefixes(schema):
    """Constrain categorical fields to the IDs supplied by the evidence engine."""
    props = schema['properties']
    if 'citations' in props:
        # The engine supplies up to five passages. Choose a subset, including
        # the empty set, before generating the explanation.
        labels = props['citations']['items']['enum']
        return ['{"citations":' + json.dumps(group) + ',"answer":"'
                for n in range(len(labels) + 1) for group in combinations(labels, n)]
    if 'verdict' in props:
        return ['{"verdict":"' + v + '","reason":"' for v in props['verdict']['enum']]
    suffix = '","text":"' if 'text' in props else '"}'
    return ['{"quote_id":"' + q + suffix for q in props['quote_id']['enum']]


def complete_fields(content, prefixes):
    """Serialize the selected fields and the final free-text field at EOS."""
    for prefix in prefixes:
        if content.startswith(prefix) and prefix.endswith('"'):
            # Only the final string is free text. Ignore any subsequent fields.
            tail = content[len(prefix):]
            try:
                value, _ = json.JSONDecoder().raw_decode('"' + tail)
            except ValueError:
                # Some models end the text directly with EOS.
                value = json.loads('"' + tail + '"')
            return prefix[:-1] + json.dumps(value, ensure_ascii=False) + '}'
    return content


class TorchInference:
    backend = 'torch'

    def __init__(self, directory, threads, adapter=None):
        os.environ['HF_HUB_OFFLINE'] = '1'
        import torch
        from ..shared.model import load_adapter, load_base
        self.threads = threads
        torch.set_num_threads(threads)
        if adapter is None:
            weights = directory / 'model.safetensors'
            if not weights.is_file():
                raise ValueError(f'Missing model at {directory}. Use --model-dir or --backend ollama.')
            self.net, self.tokenizer, _ = load_base(directory, 'cpu')
        else:
            weights = adapter / 'adapter_model.safetensors'
            self.net, self.tokenizer = load_adapter(adapter, str(ROOT/'models/SmolLM2-360M-Instruct'), 'cpu')
        self.net.eval()
        self.model = (adapter or directory).name
        self.digest = sha256(weights)

    def models(self):
        return [dict(name=self.model, digest=self.digest)]

    def answer(self, messages, limit):
        from ..shared.generation import generate_answer
        return generate_answer(self.net, self.tokenizer, messages, limit)

    def chat(self, request):
        import torch
        from ..shared.messages import chat_messages
        tok = self.tokenizer
        turns = chat_messages(request['messages'], tok)
        inputs = tok.apply_chat_template(turns, tokenize=True, add_generation_prompt=True,
                                         return_tensors='pt', return_dict=True)
        start = inputs.input_ids.shape[1]
        limit = request['options']['num_predict']
        if start + limit > self.net.config.max_position_embeddings:
            raise ValueError('Generation exceeds model context window')
        # Force only the JSON scaffold. The model chooses a label or abstains.
        # After the prefix the model writes the free text and closes the JSON.
        tree = {}
        prefixes = response_prefixes(request['format'])
        for prefix in prefixes:
            node = tree
            # Tokenize the common opening separately so punctuation merges
            # cannot bias the choice between an empty list and a source ID.
            opening = '{"citations":[' if 'citations' in request['format']['properties'] else ''
            tokens = tok.encode(opening, add_special_tokens=False) if opening else []
            tokens.extend(tok.encode(prefix[len(opening):], add_special_tokens=False))
            for token in tokens:
                node = node.setdefault(token, {})
            if prefix.endswith('}'):
                node[tok.eos_token_id] = {}

        def constrain(ids, scores):
            node = tree
            for token in ids[0, start:].tolist():
                if not node:
                    return scores
                node = node[token]
            if node:
                allowed = list(node)
                masked = torch.full_like(scores, -torch.inf)
                masked[:, allowed] = scores[:, allowed]
                return masked
            return scores

        with torch.inference_mode():
            output = self.net.generate(input_ids=inputs.input_ids, attention_mask=inputs.attention_mask,
                max_new_tokens=limit, do_sample=False, use_cache=True, pad_token_id=tok.pad_token_id,
                logits_processor=[constrain])
        tokens = output[0, start:]
        ended = tokens[-1].item() == tok.eos_token_id
        content = tok.decode(tokens, skip_special_tokens=True)
        if ended:
            content = complete_fields(content, prefixes)
        return dict(done=True, done_reason='stop' if ended else 'length',
                    message=dict(content=content))


def inference(settings, adapter=None):
    if settings.backend == 'torch':
        return TorchInference(settings.model_dir, settings.threads, adapter)
    return OllamaInference(LocalAPI(settings.host, timeout=120), settings.model, settings.threads)
