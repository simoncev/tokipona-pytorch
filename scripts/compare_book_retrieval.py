"""Compare retrieval of known source groups using reserved question wordings."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tokipona_torch.shared.paths import ROOT
from tokipona_torch.runtime.ollama_api import LocalAPI
from applications.research.evidence.index import EvidenceIndex, load_rows, latest_book_datasets
from tokipona_torch.runtime.semantic_index import SemanticIndex


def main():
    index = EvidenceIndex()
    known = {row['id'] for row in index.rows}
    questions = [r for folder in latest_book_datasets(ROOT/'data')
                 for r in load_rows(folder/'validation_paraphrases.jsonl') if r.get('group_id') in known]
    if not questions:
        raise ValueError('No matching reserved paraphrases')
    api = LocalAPI('http://127.0.0.1:11434', timeout=120)
    for mode in ('BM25', 'Hybrid'):
        if mode == 'Hybrid':
            index.semantic = SemanticIndex(index, api, ROOT/'indexes/embeddings')
        first = top3 = 0
        for row in questions:
            question = row['messages'][-2]['content']
            hits = index.search(question, k=3)
            if mode == 'Hybrid' and (not hits or hits[0]['cosine'] is None):
                raise RuntimeError('Semantic ranking unavailable')
            ids = [hit['id'] for hit in hits]
            first += row['group_id'] in ids[:1]
            top3 += row['group_id'] in ids
        print(f'{mode}: top-1 {first}/{len(questions)}, top-3 {top3}/{len(questions)}', flush=True)


if __name__ == '__main__':
    main()
