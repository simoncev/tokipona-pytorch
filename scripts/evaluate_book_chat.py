"""Phase 6: paired local Book Chat evaluation. Run from the project root."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
from time import perf_counter

import numpy as np

from tokipona_torch.runtime.book_engine import EvidenceClient
from tokipona_torch.runtime.collection import reading_index
from tokipona_torch.runtime.embeddings import OllamaEmbeddings, full_vectors
from tokipona_torch.runtime.ollama_api import LocalAPI
from tokipona_torch.runtime.paths import RUNS

MODELS = {
    'original': 'tokipona-decoding-llms-v1:latest',
    'cpu': 'tokipona-mellum2-v1:latest',
    'gpu': 'tokipona-mellum2-gpu-v1:latest',
}
# Reference facts checked against the collection before generating answers.
CASES = {
    'identity': ('Who is Sejnowski?', 'Terrence J. Sejnowski, author of The Deep Learning Revolution', 'full-deep-learning-revolution-5-0'),
    'alias': ('What did Terry Sejnowski and Geoffrey Hinton publish in 1985?', 'A Learning Algorithm for Boltzmann Machines', 'full-deep-learning-revolution-90-0'),
    'nettalk': ('Who designed NETtalk with Terrence Sejnowski around 1986?', 'Charles Rosenberg', 'full-second-280-0'),
    'turing': ('In what year did Alan Turing describe his machine in the paper On Computable Numbers?', '1936', 'full-we-programmers-18-27000'),
    'chess': ('Who did Deep Blue defeat in the six-game chess match in 1997?', 'Garry Kasparov', 'full-ai-history-310-0'),
    'mail': ('What does the pigeonhole principle guarantee when n + 1 letters are delivered to n mailboxes?', 'At least one mailbox contains at least two letters', 'full-thinking-103-0'),
    'lora': ('How does LoRA reduce the number of trainable parameters?', 'Freeze base weights and train low-rank updates', None),
    'unknown': ("What was Sejnowski's favorite ice cream flavor?", 'Abstain if unsupported', None),
}
CHECKS = ['Who is Sejnowsky?', 'Who is J. Smith?', 'Who is responsible?', 'Who is speaking?']
TASKS = [(key, 'contextual') for key in CASES] + [('nettalk', 'quote'), ('mail', 'quote')]
OUT = RUNS / 'ner-phase6'


def save(path, value):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(value, indent=2), encoding='utf8')
    tmp.replace(path)


def digest(value):
    return sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def retrieve(api):
    index = reading_index()
    if not index.people or not index.people.all_names:
        raise RuntimeError('Build the matching NER index first')
    vectors = full_vectors(index, OllamaEmbeddings(api), background=False)
    # Existing complete local cache only. Never start an embedding rebuild during a benchmark.
    batches = [np.load(vectors.folder / f'{i}.npy', allow_pickle=False)
               for i in range(0, len(vectors.parts), 24)]
    vectors.vectors = vectors.validate(np.concatenate(batches), len(vectors.parts))
    vectors.done = len(vectors.parts)
    index.semantic = vectors
    people = index.people
    prepared, results = {}, {}
    for key, (q, reference, page) in CASES.items():
        index.people = None
        baseline = index.search(q, k=5)
        index.people = people
        start = perf_counter()
        prepared[q] = index.retrieve_for_answer(q, k=5)
        elapsed = perf_counter() - start
        hits, clarification, _ = prepared[q]
        results[key] = dict(question=q, expected=reference, reference=page, baseline=baseline,
                            hits=hits, clarification=clarification, retrieval_s=elapsed)
        print(key, [h['id'] for h in hits], clarification, flush=True)
    checks = {}
    for q in CHECKS:
        hits, clarify, identity = index.retrieve_for_answer(q, k=5)
        checks[q] = dict(clarification=clarify, identity=bool(identity), sources=len(hits))
    meta = dict(collection=index.collection['sha256'], embedding=vectors.digest, cases=results, checks=checks)
    save(OUT/'retrieval.json', meta)
    return index.fingerprint, prepared


class Replay:
    source_limit = 5
    scope = 'full'

    def __init__(self, fingerprint, prepared):
        self.fingerprint = fingerprint
        self.prepared = prepared

    def retrieve_for_answer(self, question, book, k):
        assert not book and k == self.source_limit
        return self.prepared[question]


def prompt_hash(trace):
    request = next((event['request'] for event in trace if 'request' in event), None)
    if not request:
        raise ValueError('No model request in trace')
    return digest({k: v for k, v in request.items() if k != 'model'})


def review():
    """Check the recorded comparison offline. Factual grading needs human review."""
    retrieval = json.loads((OUT / 'retrieval.json').read_text(encoding='utf8'))
    prompts, models = {}, set()
    for label, model in MODELS.items():
        timings = {'contextual': [], 'quote': []}
        versions = set()
        for key, mode in TASKS:
            path = OUT / f'{label}-{key}-{mode}.json'
            record = json.loads(path.read_text(encoding='utf8'))
            log = json.loads((OUT / 'logs' / (record['log'] + '.json')).read_text(encoding='utf8'))
            case = retrieval['cases'][key]
            if (log['question'] != case['question'] or log['sources'] != case['hits']
                    or log['model'] != model or log['mode'] != mode
                    or any(log[k] != record[k] for k in ('answer', 'status', 'model_digest', 'model'))
                    or log['elapsed_seconds'] != record['seconds']):
                raise ValueError(f'Record differs from evidence or log in {path}')
            prompt = prompt_hash(log['trace'])
            if record['prompt'] != prompt or prompts.setdefault((key, mode), prompt) != prompt:
                raise ValueError(f'Unpaired prompt in {path}')
            versions.add(log['model_digest'])
            timings[mode].append(record['seconds'])
            print(label, key, mode, record['status'], record['seconds'], ascii(record['answer']),
                  [e.get('reason') for e in log['trace'] if e['stage'] in ('error', 'rejected')])
        if len(versions) != 1 or versions & models:
            raise ValueError(f'Expected a single distinct version for {model}')
        models.update(versions)
        print(model, *versions, 'median seconds', {k: median(v) for k, v in timings.items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--review', action='store_true', help='Verify and display completed logs offline')
    if parser.parse_args().review:
        return review()
    OUT.mkdir(parents=True, exist_ok=True)
    api = LocalAPI('http://127.0.0.1:11434', timeout=600)
    tags = {m['name']:m['digest'] for m in api.call('/api/tags')['models']}
    if len({tags[name] for name in MODELS.values()}) != len(MODELS):
        raise RuntimeError('Expected three distinct model digests')
    client = EvidenceClient(Replay(*retrieve(api)), api, logs=OUT/'logs')
    prompts = {}
    for label, model in MODELS.items():
        timings = []
        warm = False
        for key, mode in TASKS:
            q = CASES[key][0]
            path = OUT/f'{label}-{key}-{mode}.json'
            sources, clarification, identity = client.index.prepared[q]
            task = digest([tags[model], mode, q, sources, clarification, str(identity),
                           Path('tokipona_torch/runtime/book_engine.py').read_text(encoding='utf8')])
            if path.exists():
                record = json.loads(path.read_text(encoding='utf8'))
                if record['task'] != task:
                    raise RuntimeError(f'Changed inputs for {path}, archive previous run first')
            else:
                if not warm:
                    print('Warming', label, flush=True)
                    api.call('/api/chat', dict(model=model, messages=[dict(role='user', content='Say OK')],
                             stream=False, keep_alive='5m', options=dict(num_ctx=4096, num_gpu=0, num_thread=4, num_predict=1)))
                    warm = True
                print('Running', label, key, mode, flush=True)
                r = client.ask(q, model, model, mode=mode)
                if r['model_digest'] != tags[model]:
                    raise RuntimeError('Model changed')
                first = prompt_hash(r['trace'])
                record = dict(task=task, prompt=first, status=r['status'], answer=r['answer'],
                              model=model, model_digest=tags[model], seconds=r['elapsed_seconds'],
                              citations=r.get('citations'), claims=r['claims'], log=r['id'],
                              errors=[e['reason'] for e in r['trace'] if e['stage']=='error'])
                save(path, record)
            if prompts.setdefault((key, mode), record['prompt']) != record['prompt']:
                raise RuntimeError('Model prompts differ')
            if mode == 'contextual' and record['prompt']:
                timings.append(record['seconds'])
            print(label, key, mode, round(record['seconds'], 2), record['status'],
                  ascii(record['answer'][:160]), record['errors'], flush=True)
        print('Median contextual seconds', label, median(timings), flush=True)


if __name__ == '__main__':
    main()
