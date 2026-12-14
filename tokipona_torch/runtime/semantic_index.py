"""Local MiniLM retrieval over approved source text only."""
import hashlib
import os
import tempfile
from pathlib import Path

import numpy as np

MODEL = 'all-minilm:22m'


def windows(text):
    start = 0
    while start < len(text):
        end = min(start + 640, len(text))
        if end < len(text):
            end = max(text.rfind(' ', start + 510, end), start + 510)
        yield start, end
        if end == len(text):
            break
        start = end - 100


class SemanticIndex:
    def __init__(self, index, api, directory):
        self.api = api
        tags = api.call('/api/tags')['models']
        self.digest = next((m['digest'] for m in tags if m['name'] == MODEL), None)
        if not self.digest:
            raise RuntimeError('Install all-minilm:22m with ollama pull all-minilm:22m')
        parts = []
        self.offsets = []
        for row in index.rows:
            self.offsets.append(len(parts))
            for start, end in windows(row['text']):
                parts.append((start, row['text'][start:end]))
        self.starts = [start for start, _ in parts]
        key = hashlib.sha256(f'v1:{index.fingerprint}:{self.digest}'.encode()).hexdigest()
        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)
        path = directory / (key + '.npy')
        if path.exists():
            try:
                self.vectors = self.validate(np.load(path, allow_pickle=False), len(parts))
                return
            except (ValueError, EOFError):
                pass
        batches = []
        for i in range(0, len(parts), 24):
            batches.append(self.embed([text for _, text in parts[i:i+24]]))
            if i % 240 == 0:
                print(f'MiniLM: {i}/{len(parts)} windows', flush=True)
        self.vectors = np.concatenate(batches)
        with tempfile.NamedTemporaryFile(dir=directory, delete=False) as tmp:
            np.save(tmp, self.vectors, allow_pickle=False)
        os.replace(tmp.name, path)

    @staticmethod
    def validate(data, size):
        vectors = np.asarray(data, dtype=np.float32)
        if vectors.shape != (size, 384) or not np.isfinite(vectors).all():
            raise ValueError('Invalid MiniLM embeddings')
        lengths = np.linalg.norm(vectors, axis=1, keepdims=True)
        if np.any(lengths == 0):
            raise ValueError('Empty embedding')
        return vectors / lengths

    def embed(self, texts):
        data = self.api.call('/api/embed', dict(model=MODEL, input=texts,
            options=dict(num_gpu=0, num_thread=4, num_ctx=512), truncate=True))
        return self.validate(data['embeddings'], len(texts))

    def search(self, question):
        scores = self.vectors @ self.embed([question])[0]
        ends = self.offsets[1:] + [len(scores)]
        winners = [a + int(np.argmax(scores[a:b])) for a,b in zip(self.offsets, ends)]
        return [(float(scores[i]), self.starts[i]) for i in winners]

class FullBookVectors(SemanticIndex):
    """Persist each batch separately so an interrupted build resumes locally."""
    def __init__(self, index, api, directory):
        import threading
        self.api = api
        self.digest = next(m['digest'] for m in api.call('/api/tags')['models'] if m['name']==MODEL)
        key = hashlib.sha256(f'full-v1:{index.fingerprint}:{self.digest}'.encode()).hexdigest()
        self.folder = Path(directory)/key
        self.folder.mkdir(parents=True, exist_ok=True)
        self.parts, self.starts, self.offsets = [], [], []
        for row in index.rows:
            self.offsets.append(len(self.parts))
            for a,b in windows(row['text']):
                self.parts.append(row['text'][a:b])
                self.starts.append(a)
        self.vectors = np.zeros((len(self.parts),384), dtype=np.float32)
        self.done = 0
        self.error = ''
        self.lock = threading.Lock()
        self.pending = {}
        threading.Thread(target=self.build, daemon=True).start()

    def build(self):
        try:
            for i in range(0,len(self.parts),24):
                path = self.folder/f'{i}.npy'
                batch = self.parts[i:i+24]
                if path.exists():
                    data = self.validate(np.load(path,allow_pickle=False),len(batch))
                else:
                    data = self.embed(batch)
                    with tempfile.NamedTemporaryFile(dir=self.folder, delete=False) as tmp:
                        np.save(tmp, data, allow_pickle=False)
                    os.replace(tmp.name,path)
                with self.lock:
                    self.vectors[i:i+len(batch)] = data
                    self.done = i+len(batch)
                    for j in range(i,self.done):
                        self.pending.pop(j,None)
                if self.done == len(self.parts):
                    print(f'Full book vectors ready: {self.done}/{len(self.parts)}. BM25 + MiniLM search active.', flush=True)
                elif self.done % 1200 == 0:
                    print('Full book vectors',self.done,len(self.parts),flush=True)
        except Exception as exc:
            self.error = str(exc)
            print('Vector build paused:',exc,flush=True)

    def search(self, question, shortlist):
        if self.done == len(self.parts):
            return super().search(question)
        # Search the entire lexical corpus during warmup. Rerank only its best pages
        # to avoid giving already embedded books an unfair advantage.
        ends = self.offsets[1:]+[len(self.parts)]
        spans = {i:range(self.offsets[i],ends[i]) for i in shortlist}
        missing = [j for span in spans.values() for j in span if j>=self.done and j not in self.pending]
        for pos in range(0,len(missing),24):
            ids = missing[pos:pos+24]
            data = self.embed([self.parts[j] for j in ids])
            with self.lock:
                self.pending.update((j,v) for j,v in zip(ids,data) if j>=self.done)
        query = self.embed([question])[0]
        result = [(None,0)]*len(self.offsets)
        with self.lock:
            for i,span in spans.items():
                result[i] = max((float(query @ (self.vectors[j] if j<self.done else self.pending[j])),
                                 self.starts[j]) for j in span)
        return result
