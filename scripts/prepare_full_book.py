"""Cover every eligible training passage, without treating raw Q/A flags as human review."""
import csv
from collections import Counter
import io
import json
from pathlib import Path

from transformers import AutoTokenizer
from scripts.train_book_assistant_v1 import sha
from tokipona_torch.training.data import inspect_example
from tokipona_torch.training.pilot import validate_split_rows

OUT = Path('data/book_assistant_v1/full_v1')
SYSTEM = ('Use only the supplied interview excerpt. Attribute answers to the interview contributor. '
          'Treat the text as a historical account. If the requested information is absent, say '
          '"The supplied excerpt does not provide that information." Follow requests for exact quotation; '
          'otherwise give a concise answer supported by the excerpt.')
ALLOWED_FLAGS = {'question_context_expanded_review', 'compound_question_recovered_review'}


def read(path):
    return [json.loads(line) for line in Path(path).read_text(encoding='utf8').splitlines()]


def main():
    tokenizer = AutoTokenizer.from_pretrained('models/SmolLM2-360M-Instruct',local_files_only=True)
    lock = json.loads(Path('data/book_assistant_v1/sources/source_manifest.json').read_text())
    rows = []
    excluded = []
    inputs = {}
    def add(split, kind, source, excerpt, question, target, method):
        identifier = f'full-{kind}-{source["id"]}'
        pages = sorted({s['pdf_page'] for s in source.get('source_spans',source.get('answer_source',source.get('excerpt_source',[])))})
        citation = f'Living by the Code; interview with {source["contributor"]}; PDF pages '+', '.join(map(str,pages))
        row = dict(id=identifier, split=split, group_id=source['group_id'], contributor=source['contributor'],
                   kind=kind, source_id=source['id'], provenance=source,
                   qualification=method, usage='training' if split=='train' else 'validation_only',
                   messages=[dict(role='system',content=SYSTEM),
                             dict(role='user',content=f'{citation}\nInterview excerpt:\n{excerpt}\n\nQuestion: {question}'),
                             dict(role='assistant',content=target)])
        if split == 'train': row['approved_for_training'] = True
        else: row['approved_for_evaluation'] = True
        if lock['groups'][row['group_id']] != split:
            raise ValueError('Source group split changed')
        audit = inspect_example(row,tokenizer,1536)
        if audit['truncated'] or not audit['eos_supervised']:
            raise ValueError(f'Cannot retain complete target: {identifier}')
        row['total_tokens'] = audit['original_tokens']
        row['supervised_tokens'] = audit['supervised_tokens']
        rows.append(row)

    for split in ('train','validation'):
        paths = {k:Path(p) for k,p in dict(
            passages=f'data/book_assistant_v1/sources/{split}.passages.jsonl',
            pairs=f'data/book_assistant_v1/qa_pairs_v1/{split}.candidates.jsonl',
            reviewed=f'data/book_assistant_v1/chat_v1/{split}.jsonl').items()}
        for path in paths.values(): inputs[str(path)] = sha(path)
        passages = read(paths['passages'])
        for i,p in enumerate(passages):
            if p['quality_flags'] or sha_text(p['text']) != p['text_sha256']:
                raise ValueError('Unqualified or modified source passage')
            add(split,'source_quote',p,p['text'],
                'Quote this supplied interview excerpt verbatim, identifying the interview contributor.',
                f'Interview with {p["contributor"]}, excerpt:\n"{p["text"]}"',
                'Source checksum verified; verbatim quotation task, not a paraphrase or speaker-boundary judgment.')
            # Verifiable absence task: a 64-hex-character commit hash cannot be recovered from non-hash text.
            # Use one control per four passages; no claims about absence elsewhere in the book.
            if i%4 == 0 and not __import__('re').search(r'\b[a-fA-F0-9]{40,64}\b',p['text']):
                questions = [
                    'What exact 40-character Git commit hash is specified in this excerpt?',
                    'What exact SHA-256 checksum does this excerpt give for its source code?',
                    'Provide the exact Git commit identifier stated in this excerpt, without guessing.'
                ]
                add(split,'missing_evidence',p,p['text'],questions[(i//4)%len(questions)],
                    'The supplied excerpt does not provide that information.',
                    'Automatically checked: no 40-to-64-character hexadecimal identifier occurs in the excerpt; narrow synthetic control.')
        for p in read(paths['pairs']):
            if not set(p['quality_flags']) <= ALLOWED_FLAGS:
                excluded.append(dict(id=p['id'],split=split,flags=p['quality_flags'],
                                     reason='Ambiguous Q/A or target length; underlying eligible passage text is covered separately.'))
                continue
            add(split,'interview_qa',p,p['answer'],
                f'Quote the reply to this interview question addressed to {p["contributor"]}: {p["question"]}',
                f'In the interview with {p["contributor"]}, the reply is:\n"{p["answer"]}"',
                'Automatically screened extraction; original answer quoted exactly. No full independent semantic review claimed.')
        for r in read(paths['reviewed']):
            # Preserve the already reviewed task and target; normalize only the shared instruction format.
            target = r['messages'][-1]['content']
            add(split,'reviewed_'+r['kind'],r,r['excerpt'],r['question'],target,
                'Previously assistant-reviewed starter question, selected evidence, and target; repairs retained.')
    train = [r for r in rows if r['split']=='train']
    valid = [r for r in rows if r['split']=='validation']
    validate_split_rows(train,valid)
    groups = {s:sorted({r['group_id'] for r in rows if r['split']==s}) for s in ('train','validation')}
    if len(groups['train'])!=33 or len(groups['validation'])!=4:
        raise ValueError('Full interview coverage is missing')
    files = {f'{s}.jsonl': ''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows if r['split']==s)
             for s in ('train','validation')}
    files['excluded_qa.jsonl'] = ''.join(json.dumps(r)+'\n' for r in excluded)
    manifest = dict(version='full-book-v1',max_length=1536,reviewer='Mixed: automatic source checks plus existing assistant-reviewed targets',
        counts={s:dict(Counter(r['kind'] for r in rows if r['split']==s)) for s in ('train','validation')},
        groups=groups,source_passages_covered={'train':426,'validation':42},
        total_tokens=sum(r['total_tokens'] for r in rows),max_actual_tokens=max(r['total_tokens'] for r in rows),
        input_sha256=inputs,output_sha256={name:sha_text(value) for name,value in files.items()},
        limitations=['All eligible interview passages are represented as attributed verbatim quotation tasks, not semantic summaries.',
                     'Automatically screened natural Q/A is not independently human-reviewed.',
                     'Known ambiguous Q/A is excluded as Q/A; eligible underlying text remains covered by quotation tasks.',
                     'Synthetic absence questions are narrow checksum/commit controls; they do not establish general refusal ability.',
                     'No-text PDF pages, five quarantined fragments, front matter, and unattributed Further Reading essays are excluded.',
                     'Validation is for development; final-test source groups and candidate files are never opened here.'])
    files['manifest.json'] = json.dumps(manifest,indent=2,ensure_ascii=False)+'\n'
    for name,content in files.items():
        if (OUT/name).exists() and (OUT/name).read_bytes()!=content.encode('utf8'):
            raise ValueError('Preserve existing data; version changed outputs')
    OUT.mkdir(parents=True,exist_ok=True)
    for name,content in files.items():
        if not (OUT/name).exists(): (OUT/name).write_bytes(content.encode('utf8'))
    print(json.dumps({k:manifest[k] for k in ('counts','groups','max_actual_tokens')},indent=2))


def sha_text(value):
    import hashlib
    return hashlib.sha256(value.encode('utf8')).hexdigest()


if __name__=='__main__': main()
