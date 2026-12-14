"""Aggregate explicit assistant judgments; does not automatically judge model text."""
import csv
import json
from pathlib import Path

from scripts.train_book_assistant_v1 import sha
from tokipona_torch.training.pilot import dump


def main():
    run = Path('runs/book-assistant-v1-sft-001')
    ledger_path = Path('protocols/book_assistant_v1_sft_review.json')
    ledger = json.loads(ledger_path.read_text(encoding='utf8'))
    protocol_path = ledger_path.with_name(Path(ledger['protocol']).name)
    if (sha(run/'before_after.json') != ledger['comparisons_sha256'] or
            sha(protocol_path) != ledger['protocol_sha256']):
        raise ValueError('Reviewed comparisons or fixed protocol changed')
    records = json.loads((run/'before_after.json').read_text(encoding='utf8'))
    decisions = {r['id']:r for r in ledger['decisions']}
    if len(decisions) != len(ledger['decisions']) or set(decisions) != {r['id'] for r in records}:
        raise ValueError('Review must cover each fixed development comparison exactly once')
    for record in records:
        if 'after' not in record:
            raise ValueError('Generation is incomplete')
    summary = {}
    for split in ('train', 'validation'):
        subset = [r for r in records if r['split']==split]
        summary[split] = dict(examples=len(subset),
            before_pass=sum(decisions[r['id']]['before_pass'] for r in subset),
            after_pass=sum(decisions[r['id']]['after_pass'] for r in subset),
            changed_answers=sum(r['before']!=r['after'] for r in subset),
            before_token_limit_hits=sum(r['before_generation']['hit_token_limit'] for r in subset),
            after_token_limit_hits=sum(r['after_generation']['hit_token_limit'] for r in subset))
    result = dict(reviewer=ledger['reviewer'],interpretation=ledger['interpretation'],
                  protocol_sha256=sha(protocol_path), review_sha256=sha(ledger_path),
                  comparisons_sha256=sha(run/'before_after.json'),summary=summary,
                  decisions=ledger['decisions'],final_test_used=False)
    dump(run/'generation_review.json',result)
    with (run/'generation_review.csv').open('w',newline='',encoding='utf-8-sig') as stream:
        fields=['id','split','reference','before','after','before_pass','after_pass','before_reason','after_reason']
        writer=csv.DictWriter(stream,fieldnames=fields)
        writer.writeheader()
        for row in records:
            combined = {**row, **decisions[row['id']]}
            writer.writerow({key:combined[key] for key in fields})
    print(json.dumps(summary,indent=2))


if __name__=='__main__':
    main()
