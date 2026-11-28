"""Apply explicit boundary-review decisions without granting training approval."""
import csv
import hashlib
import io
import json
from pathlib import Path


def main():
    root=Path('data/book_assistant_v1/qa_pairs_v1')
    ledger_path=Path('book_sources/book_assistant_v1_qa_boundary_review.json')
    ledger=json.loads(ledger_path.read_text(encoding='utf-8'))
    candidates={}
    for split in ('train','validation'):
        path=root/f'{split}.candidates.jsonl'
        if hashlib.sha256(path.read_bytes()).hexdigest()!=ledger['candidate_sha256'][split]:
            raise ValueError('Candidate file differs from reviewed version')
        candidates.update({r['id']:r for r in map(json.loads,path.read_text(encoding='utf-8').splitlines())})
    accepted=[];held=[]
    for review in ledger['decisions']:
        row=json.loads(json.dumps(candidates[review['id']]))
        if hashlib.sha256((row['question']+'\n'+row['answer']).encode()).hexdigest()!=review['text_sha256']:
            raise ValueError('Reviewed text changed')
        row['boundary_review']=dict(reviewer=ledger['reviewer'],decision=review['decision'],reason=review['reason'])
        row['boundary_status']='assistant_boundary_accepted' if review['decision']=='accepted' else 'held_for_repair'
        row['approved_for_training']=False
        (accepted if review['decision']=='accepted' else held).append(row)
    files={}
    for split in ('train','validation'):
        files[root/'boundary_reviewed'/f'{split}.pairs.jsonl']=''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in accepted if r['split']==split)
    files[root/'boundary_reviewed/held.jsonl']=''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in held)
    summary=dict(reviewed=len(ledger['decisions']),boundary_accepted=len(accepted),held=len(held),
        accepted_by_split={split:sum(r['split']==split for r in accepted) for split in ('train','validation')},
        reviewer='assistant',selection='Targeted, not a random quality estimate',training_approved=0,
        review_ledger_sha256=hashlib.sha256(ledger_path.read_bytes()).hexdigest())
    files[root/'boundary_reviewed/review_summary.json']=json.dumps(summary,indent=2)+'\n'
    buffer=io.StringIO(newline='')
    writer=csv.writer(buffer)
    writer.writerow(['id','split','contributor','question','answer','question_pages','answer_pages','boundary_decision','review_reason','approved_for_training'])
    for row in accepted+held:
        writer.writerow([row['id'],row['split'],row['contributor'],row['question'],row['answer'],
            ','.join(str(s['pdf_page']) for s in row['question_source']),
            ','.join(str(s['pdf_page']) for s in row['answer_source']),
            row['boundary_review']['decision'],row['boundary_review']['reason'],False])
    files[root/'boundary_reviewed/reviewed_pair_examples.csv']='\ufeff'+buffer.getvalue()
    for path,contents in files.items():
        if path.exists() and path.read_bytes()!=contents.encode('utf-8'):
            raise ValueError('Existing reviewed output differs; preserve it and version the review')
    for path,contents in files.items():
        path.parent.mkdir(parents=True,exist_ok=True)
        if not path.exists():
            path.write_bytes(contents.encode('utf-8'))
    print(json.dumps(summary,indent=2))


if __name__=='__main__':
    main()
