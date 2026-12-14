"""Build reviewed, source-grounded starter chats; never read final-test pairs."""
import csv
import hashlib
import io
import json
from pathlib import Path
import re

from transformers import AutoTokenizer
from tokipona_torch.training.data import inspect_example

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'data/book_assistant_v1/chat_v1'
SYSTEM = ('Answer using only the supplied interview excerpt. Attribute advice to the named contributor. '
          'Treat the excerpt as a historical account. If it does not support the requested detail, '
          'say that the excerpt does not provide it. Do not invent details.')
REFUSAL = 'The supplied excerpt does not provide that information.'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def normalize(text):
    return ' '.join(text.split())


def mapped_answer(pair, pages):
    """Reconstruct normalized answer and map every character to prepared-page offsets."""
    raw = []
    locations = []
    for span in pair['answer_source']:
        page = pages[pair['section_id'], span['pdf_page']]
        if digest(page.encode()) != span['prepared_page_sha256']:
            raise ValueError('Prepared source page changed')
        if raw:
            raw.append('\n')
            locations.append(None)
        for offset in range(span['start_char'], span['end_char']):
            raw.append(page[offset])
            locations.append((span['pdf_page'], offset))
    text = ''.join(raw)
    normalized = []
    mapped = []
    for word in re.finditer(r'\S+', text):
        if normalized:
            normalized.append(' ')
            mapped.append(None)
        normalized.extend(word.group())
        mapped.extend(locations[word.start():word.end()])
    if ''.join(normalized) != pair['answer']:
        raise ValueError('Answer does not reconstruct from source offsets')
    return ''.join(normalized), mapped


def select_excerpt(pair, spec, pages):
    text, mapped = mapped_answer(pair, pages)
    start = 0
    end = len(text)
    for key in ('start', 'end'):
        if key in spec and text.count(spec[key]) != 1:
            raise ValueError(f'Ambiguous or missing {key} anchor: {pair["id"]}')
    if 'start' in spec:
        start = text.index(spec['start'])
    if 'end' in spec:
        end = text.index(spec['end']) + len(spec['end'])
    if start >= end:
        raise ValueError('Reversed excerpt boundaries')
    spans = []
    for page_number in sorted({p for loc in mapped[start:end] if loc for p in [loc[0]]}):
        offsets = [loc[1] for loc in mapped[start:end] if loc and loc[0] == page_number]
        page = pages[pair['section_id'], page_number]
        spans.append(dict(pdf_page=page_number, start_char=min(offsets), end_char=max(offsets)+1,
                          prepared_page_sha256=digest(page.encode())))
    excerpt = text[start:end]
    rebuilt = normalize(' '.join(pages[pair['section_id'], s['pdf_page']][s['start_char']:s['end_char']]
                                for s in spans))
    if rebuilt != excerpt:
        raise ValueError('Selected excerpt does not reconstruct')
    return excerpt, spans


def build():
    review_path = ROOT / 'protocols/book_assistant_v1_chat_review.json'
    boundary_path = ROOT / 'protocols/book_assistant_v1_qa_boundary_review.json'
    section_path = ROOT / 'data/prepared/living_by_the_code/sections.jsonl'
    specs = json.loads(review_path.read_text(encoding='utf8'))
    boundary = json.loads(boundary_path.read_text(encoding='utf8'))
    # Preserve the original v1 manifest keys when checking a frozen dataset.
    manifest_path = OUTPUT/'manifest.json'
    recorded = json.loads(manifest_path.read_text(encoding='utf8'))['input_sha256'] if manifest_path.exists() else {}
    inputs = {}
    for p in (review_path, boundary_path, section_path):
        legacy = 'book_sources\\' + p.name
        key = legacy if p != section_path and legacy in recorded else str(p.relative_to(ROOT))
        inputs[key] = digest(p.read_bytes())
    candidates = {}
    for split in ('train', 'validation'):
        path = ROOT / f'data/book_assistant_v1/qa_pairs_v1/{split}.candidates.jsonl'
        checksum = digest(path.read_bytes())
        if checksum != boundary['candidate_sha256'][split]:
            raise ValueError('Candidate file changed since review')
        inputs[str(path.relative_to(ROOT))] = checksum
        for row in map(json.loads, path.read_text(encoding='utf8').splitlines()):
            candidates[row['id']] = row
    reviewed_ids = {r['id'] for r in boundary['decisions']}
    sections = list(map(json.loads, section_path.read_text(encoding='utf8').splitlines()))
    pages = {(s['section_id'], p['pdf_page']): p['text'] for s in sections for p in s['pages']}
    membership = {s['section_id']: s['split'] for s in sections}
    tokenizer = AutoTokenizer.from_pretrained(ROOT / 'models/SmolLM2-360M-Instruct', local_files_only=True)
    tokenizer_files = {p.name: digest(p.read_bytes()) for p in (ROOT/'models/SmolLM2-360M-Instruct').iterdir()
                       if p.name in ('tokenizer.json', 'tokenizer_config.json', 'special_tokens_map.json')}
    rows = []
    audits = []
    for number, spec in enumerate(specs['examples'], 1):
        pair = candidates[spec['pair']]
        if pair['id'] not in reviewed_ids or membership[pair['section_id']] != pair['split']:
            raise ValueError('Unreviewed pair or split changed')
        excerpt, spans = select_excerpt(pair, spec, pages)
        for kind in ('answerable', 'missing_evidence'):
            if kind == 'missing_evidence' and 'missing_question' not in spec:
                continue
            question = spec['question'] if kind == 'answerable' else spec['missing_question']
            target = spec['target'] if kind == 'answerable' else REFUSAL
            label = ', '.join(str(s['pdf_page']) for s in spans)
            user = (f'Living by the Code — {pair["contributor"]}, PDF pages {label}.\n'
                    f'Interview excerpt:\n{excerpt}\n\nQuestion: {question}')
            row = dict(id=f'book-chat-{number:03d}-{kind}', split=pair['split'], kind=kind,
                       contributor=pair['contributor'], group_id=pair['group_id'], section_id=pair['section_id'],
                       source_pair_id=pair['id'], excerpt=excerpt, excerpt_source=spans,
                       offset_basis=pair['offset_basis'], question=question,
                       review=dict(reviewer='assistant', target='Source-supported paraphrase' if kind=='answerable'
                                   else 'Requested detail absent from this exact excerpt; not a book-wide claim',
                                   repair=spec.get('repair'), specification_number=number),
                       usage='training' if pair['split']=='train' else 'validation_only',
                       messages=[dict(role='system', content=SYSTEM), dict(role='user', content=user),
                                 dict(role='assistant', content=target)])
            if pair['split'] == 'train':
                row['approved_for_training'] = True
            else:
                row['approved_for_evaluation'] = True
            audit = inspect_example(row, tokenizer, specs['max_length'])
            if audit['truncated'] or not audit['eos_supervised'] or not audit['supervised_tokens']:
                raise ValueError(f'Invalid token budget/mask: {row["id"]}: {audit["original_tokens"]}')
            # SmolLM2 ends the assistant turn with EOS and a template newline.
            expected = tokenizer(target + tokenizer.eos_token + '\n', add_special_tokens=False)['input_ids']
            actual = [t['token_id'] for t in audit['tokens'] if t['contributes_to_loss']]
            if actual != expected:
                raise ValueError('Supervision differs from complete answer plus EOS and template newline')
            audits.append(dict(id=row['id'], split=row['split'], kind=kind,
                               total_tokens=audit['original_tokens'], supervised_tokens=audit['supervised_tokens'],
                               masked_prompt_tokens=sum(t['label']==-100 for t in audit['tokens']),
                               eos_supervised=True, truncated=False))
            rows.append(row)
    if len({r['id'] for r in rows}) != len(rows):
        raise ValueError('Duplicate IDs')
    groups = {s: {r['group_id'] for r in rows if r['split']==s} for s in ('train', 'validation')}
    if groups['train'] & groups['validation']:
        raise ValueError('Split leakage')
    files = {}
    for split in ('train', 'validation'):
        files[f'{split}.jsonl'] = ''.join(json.dumps(r, ensure_ascii=False)+'\n' for r in rows if r['split']==split)
    files['token_audit.jsonl'] = ''.join(json.dumps(r)+'\n' for r in audits)
    preview = io.StringIO(newline='')
    writer = csv.writer(preview)
    writer.writerow(['id', 'split', 'kind', 'contributor', 'question', 'excerpt', 'target', 'total_tokens', 'supervised_tokens'])
    for row, audit in zip(rows, audits):
        writer.writerow([row['id'],row['split'],row['kind'],row['contributor'],row['question'],row['excerpt'],
                         row['messages'][-1]['content'],audit['total_tokens'],audit['supervised_tokens']])
    files['review_examples.csv'] = '\ufeff'+preview.getvalue()
    manifest = dict(version='book-assistant-v1-chat-1', reviewer='assistant', max_length=specs['max_length'],
                    loss='response_only', model='HuggingFaceTB/SmolLM2-360M-Instruct', input_sha256=inputs,
                    tokenizer_sha256=tokenizer_files, counts={s: {k:sum(r['split']==s and r['kind']==k for r in rows)
                    for k in ('answerable','missing_evidence')} for s in ('train','validation')},
                    group_ids={s:sorted(g) for s,g in groups.items()},
                    repaired_candidate_ids=sorted({s['pair'] for s in specs['examples'] if 'repair' in s}),
                    token_range=[min(a['total_tokens'] for a in audits),max(a['total_tokens'] for a in audits)],
                    truncated_examples=0, eos_supervised_examples=len(rows),
                    final_test='Reserved source groups; no test candidate file read, no model evaluation performed.',
                    limitations=['Starter set only: most candidates remain unapproved.',
                                 'Assistant review, not independent human review; source text has not been checked against PDF images.',
                                 'Shared excerpts create correlated positive/negative examples; counts are not independent passages.',
                                 'Existing validation sources have been used during previous development.',
                                 'No model weights updated; no reinforcement learning.'],
                    output_sha256={name:digest(content.encode('utf8')) for name,content in files.items()})
    files['manifest.json'] = json.dumps(manifest, indent=2, ensure_ascii=False)+'\n'
    for name, content in files.items():
        path = OUTPUT/name
        if path.exists() and path.read_bytes() != content.encode('utf8'):
            raise ValueError(f'Preserve existing dataset; version changed output: {path}')
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        path = OUTPUT/name
        if not path.exists():
            path.write_bytes(content.encode('utf8'))
    print(json.dumps({k:manifest[k] for k in ('counts','token_range','truncated_examples','eos_supervised_examples')}, indent=2))


if __name__ == '__main__':
    build()
