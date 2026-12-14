"""Small live inference checks, without training or opening protected test questions."""
import json
import argparse
from pathlib import Path
import sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tokipona_torch.runtime.book_catalog import DEFAULT_MODEL
from tokipona_torch.runtime.book_engine import EvidenceClient
from applications.research.evidence.index import EvidenceIndex


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--model',default=DEFAULT_MODEL)
    parser.add_argument('--label',default='final-30')
    args=parser.parse_args()
    index=EvidenceIndex()
    client=EvidenceClient(index)
    cases=[('How does LoRA reduce the number of trainable parameters?', 'decoding-llms'),
           ('What is a loop invariant?', 'think-algorithms'),
           ("The word algorithm derives from which person's name?",''),
           ('In Living by the Code, what qualities does Britt Barak emphasize in a good leader?','living'),
           ('What is the greatest common divisor of two positive integers?','math')]
    results=[]
    for question,book in cases:
        result=client.ask(question,book=book,model=args.model)
        results.append(result)
        print(json.dumps(dict(question=question,status=result['status'],answer=result['answer'],
              retrieved=[s['id'] for s in result['sources']],elapsed=result['elapsed_seconds']),ensure_ascii=False),flush=True)
    out=ROOT/'runs/evidence-client-smoke'
    out.mkdir(exist_ok=True)
    (out/(args.label+'-results.json')).write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')


if __name__=='__main__':
    main()
