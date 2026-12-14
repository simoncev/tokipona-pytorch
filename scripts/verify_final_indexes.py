"""Build and check both local search indexes for the final 30-book collection."""
import argparse
import json
import time
from collections import Counter

from tokipona_torch.shared.paths import ROOT
from applications.research.evidence.index import EvidenceIndex, load_rows
from tokipona_torch.runtime.collection import reading_index
from tokipona_torch.runtime.paths import FULL_CACHE
from tokipona_torch.runtime.ollama_api import LocalAPI
from tokipona_torch.runtime.semantic_index import FullBookVectors, SemanticIndex


def verify(index, api, full):
    scope = 'full' if full else 'evaluation'
    counts = Counter(row['book_key'] for row in index.rows)
    if len(counts) != 30 or counts.keys() != index.books.keys():
        raise ValueError(f'Incomplete {scope} catalog')
    if full:
        vectors = FullBookVectors(index, api, FULL_CACHE/'vectors')
        while vectors.done < len(vectors.parts):
            if vectors.error:
                raise RuntimeError(vectors.error)
            time.sleep(1)
    else:
        for key in ('think-algorithms', 'decoding-llms'):
            folder = ROOT/'data'/(key.replace('-', '_')+'_sft_v1')
            approved = {r['group_id'] for r in load_rows(folder/'train_new.jsonl')}
            actual = {r['id'] for r in index.rows if r['book_key'] == key}
            if actual != approved:
                raise ValueError(f'Unexpected evaluation sources for {key}')
        vectors = SemanticIndex(index, api, ROOT/'indexes/embeddings')
    index.semantic = vectors
    checks = {}
    for key, question, term in (
        ('decoding-llms', 'How does LoRA reduce the number of trainable parameters?', 'lora'),
        ('think-algorithms', 'What is a loop invariant?', 'invariant'),
    ):
        hits = index.search(question, book=key)
        if not hits or any(r['cosine'] is None for r in hits):
            raise RuntimeError(f'Missing semantic results for {key}')
        match = next((r for r in hits if term in r['excerpt'].lower()), None)
        if not match or not (match.get('pages') or match.get('chapter')):
            raise ValueError(f'No matching citation for {key}')
        checks[key] = dict(id=match['id'], pages=match['pages'], chapter=match.get('chapter'))
    return dict(scope=scope, fingerprint=index.fingerprint, passages=len(index.rows),
                books=dict(counts), windows=len(vectors.vectors),
                embedding_digest=vectors.digest, checks=checks)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ollama', default='http://127.0.0.1:11434')
    args = parser.parse_args()
    api = LocalAPI(args.ollama)
    report = []
    for full in (False, True):
        index = reading_index() if full else EvidenceIndex()
        entry = verify(index, api, full)
        report.append(entry)
        print(entry['scope'], entry['passages'], entry['windows'], entry['checks'], flush=True)
    if report[0]['books'].keys() != report[1]['books'].keys():
        raise ValueError('Catalog keys differ between search modes')
    (ROOT/'indexes/final-book-indexes.json').write_text(json.dumps(report, indent=2), encoding='utf8')


if __name__ == '__main__':
    main()
