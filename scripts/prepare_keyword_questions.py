"""Prepare source-traceable keyword Q/A candidates without training a model."""
import csv
import hashlib
import io
import json
import os
from collections import Counter
from pathlib import Path

for key in ('HF_HUB_OFFLINE', 'TRANSFORMERS_OFFLINE', 'HF_HUB_DISABLE_TELEMETRY', 'DO_NOT_TRACK'):
    os.environ[key] = '1'

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'data/knowledge_sft_v2/seeds.jsonl'
OUT = ROOT / 'data/keyword_qa_v1'

# Rephrase the existing yes/no prompts as focused keyword questions.
REWORD = {
 'focused-00-02': ('Who does Britt Barak say a leader needs to listen to?', None),
 'focused-06-02': ('Who does Corey Leigh Latislaw particularly make time to mentor?', None),
 'focused-02-00': ('How did Antonio Leiva decide to try and share Kotlin?', 'Antonio Leiva tried Kotlin, found it fascinating, and wanted to share it; he did not know in advance how important it would become for Android.'),
 'focused-14-04': ('How did Hadi Hariri feel after his early talk, and what did he want to do next?', 'Hadi Hariri felt very nervous and thought he had failed badly, but wanted to repeat the speaking experience.'),
 'focused-14-05': ('Which venues does Hadi Hariri suggest as alternatives to a conference for a first talk?', 'Hadi Hariri suggests user groups and meetups; the first talk does not have to be at a conference.'),
 'focused-16-00': ('What determines the appropriate engineering interview approach for Roman Elizarov?', 'Roman Elizarov says there is no single simple answer; the skills, experience, and knowledge needed for the role matter.'),
 'focused-19-01': ('When does Joe Birch return to unfinished article drafts?', 'Joe Birch returns when he feels ready to develop them, sometimes after weeks or months.'),
 'focused-22-02': ('What does Marin Todorov remember about the old Delphi book whose title he forgot?', 'Marin Todorov remembers its story-based presentation of rapid application development with early Delphi, but cannot remember its title.'),
 'focused-26-00': ('Which task does Marcin Moskala prioritize at the start of his workday?', 'Marcin Moskala starts with the most important task, not necessarily the most urgent one.'),
 'focused-27-00': ('Why does Iñaki Villar reject lack of time as a reason to skip testing?', 'Iñaki Villar calls testing an intrinsic part of software engineering and says developers must test their code.'),
 'focused-39-02': ('Who besides managers does Dr. Joseph Howard say should use long-term and short-term goals?', 'Dr. Joseph Howard says individual contributors making applications or content should also use long-term and short-term goals.'),
 'focused-42-00': ('How does Cate Huston view the development of leadership ability?', 'Cate Huston says good leaders are made and that charisma can also be learned.'),
}

# Each addition points to an existing source-backed seed, not to an invented source.
EXTRA = [
 ('focused-06-01', 'Where does Corey Leigh Latislaw describe installing solar power?', 'Corey Leigh Latislaw describes installing solar power in rural Tanzania.', 'installing solar power in rural Tanzania'),
 ('focused-09-01', 'Where did Juhani Lehtimäki move from Finland in 2008?', 'Juhani Lehtimäki moved to Germany; he describes the new international environment in Munich.', 'In 2008, I moved from my home country, Finland, to Germany'),
 ('focused-18-00', 'Where did Felix Krause start the sports-club app-builder company?', 'Felix Krause started it in Austria.', 'Back home in Austria'),
 ('focused-40-02', 'Where was Israel Ferrer Camacho temporarily living when he described learning Japanese?', 'In the interview, Israel Ferrer Camacho says he was temporarily living in Japan.', 'temporarily living in Japan'),
 ('focused-09-00', 'When did Juhani Lehtimäki move into Android development?', 'Juhani Lehtimäki says he moved into Android development around 2010.', 'Around 2010, I moved into Android development'),
 ('focused-09-01', 'When did Juhani Lehtimäki move from Finland to Germany?', 'Juhani Lehtimäki moved from Finland to Germany in 2008.', 'In 2008, I moved'),
 ('focused-24-01', 'When did Ty Smith begin the Android-engineering period discussed in his interview?', 'The interview places the beginning of that period in 2009.', 'Android engineer since 2009'),
 ('focused-26-01', 'When does Marcin Moskala generally switch from writing or presentation work to shallow tasks?', 'Marcin Moskala says he generally runs out of ideas after three to five hours of writing or presentation preparation, then switches to shallow tasks.', 'then I switch to shallow tasks'),
 ('focused-41-02', 'When did Ray Wenderlich and Vicki marry, according to his interview?', 'Ray Wenderlich says they married in 2010.', 'Vicki in 2010'),
 ('focused-41-01', 'Who did the art for Ray Wenderlich’s early apps?', 'Vicki did the art, while Ray Wenderlich did the programming.', 'Vicki did the art'),
 ('focused-14-00', 'How does Hadi Hariri suggest beginning public speaking?', 'Hadi Hariri suggests starting with user groups and meetups rather than waiting for a first conference talk.', 'User groups and meetups are a very good way to start'),
 ('focused-14-00', 'Who recommends user groups and meetups as places to start public speaking in Living by the Code?', 'Hadi Hariri recommends user groups and meetups.', 'User groups and meetups are a very good way to start'),
 ('focused-00-00', 'Who emphasizes empathy and humility as qualities of a good leader in Living by the Code?', 'Britt Barak emphasizes empathy and humility.', 'A good leader demonstrates empathy and humility'),
 ('focused-42-01', 'Who particularly looks for self-awareness and humility in leaders in Living by the Code?', 'Cate Huston particularly looks for self-awareness and humility.', 'self-awareness and humility'),
 ('focused-26-00', 'Who describes starting with the most important task rather than the most urgent one in Living by the Code?', 'Marcin Moskala describes that priority.', 'Not the most urgent one, but the most important'),
 ('focused-27-02', 'Who explains that separating responsibilities into layers helps testing in Living by the Code?', 'Iñaki Villar explains that separation of responsibilities into layers helps testing.', 'separation of responsibilities in different layers'),
 ('focused-47-00', 'Who wants to teach teammates enough for them to become better engineers than himself in Living by the Code?', 'Mike Nakhimovich describes that aim.', 'teaching others everything I know'),
 ('focused-46-01', 'Who discusses publishing CryptoSwift in Living by the Code?', 'Marcin Krzyzanowski discusses publishing CryptoSwift.', 'CryptoSwift'),
 ('focused-44-01', 'Who recommends Effective Java by Joshua Bloch in the cited Living by the Code interview?', 'Cyril Mottier recommends Effective Java by Joshua Bloch.', 'Effective Java by Joshua Bloch'),
 ('focused-22-00', 'Who says The 4-Hour Workweek helped shape his approach to work in Living by the Code?', 'Marin Todorov describes that influence.', 'The 4-Hour Workweek by Tim Ferriss'),
]

DEV = [
 ('focused-00-00', 'Which personal traits does Britt Barak associate with good leadership?'),
 ('focused-14-00', 'Where could a new speaker begin, following Hadi Hariri’s advice?'),
 ('focused-14-01', 'What reassurance does Hadi Hariri offer someone who doubts they have anything to share?'),
 ('focused-04-00', 'Why do written books suit Sarah Olson better than audio podcasts?'),
 ('focused-09-00', 'When in his university studies did Juhani Lehtimäki obtain his first programming job?'),
 ('focused-26-01', 'How does Marcin Moskala avoid distractions during morning deep work?'),
 ('extra-11', 'Who in Living by the Code suggests meetups and user groups for beginning speakers?'),
]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    seeds = [json.loads(line) for line in SOURCE.read_text(encoding='utf-8').splitlines()]
    focused = {s['id']: s for s in seeds if s['method'] == 'assistant_authored_source_review'}
    system = json.loads((SOURCE.parent / 'manifest.json').read_text(encoding='utf-8'))['system']
    lock = json.loads((ROOT / 'data/book_assistant_v1/sources/source_manifest.json').read_text(encoding='utf-8'))
    rows = []

    def make(identifier, seed, question, answer, evidence, split='train', derived=False):
        p = seed['provenance']
        assert p['split'] == 'train' and lock['groups'][seed['group_id']] == 'train'
        assert sha(p['text'].encode('utf-8')) == p['text_sha256']
        assert evidence in p['text'], (identifier, evidence)
        keyword = question.split()[0].upper()
        assert keyword in {'WHAT', 'WHY', 'WHERE', 'WHEN', 'HOW', 'WHICH', 'WHO'}
        return dict(id=identifier, seed_id=seed['id'], source_id=seed['source_id'],
            group_id=seed['group_id'], contributor=seed['contributor'], keyword=keyword,
            split=split, candidate_status='experimental', approved_for_training=False,
            review_status='Assistant-prepared candidate; no independent human semantic review.',
            construction='new_source_grounded_question' if derived else 'reused_or_rephrased_focused_v2_seed',
            messages=[dict(role='system', content=system),
                      dict(role='user', content='In Living by the Code: ' + question),
                      dict(role='assistant', content=answer)],
            provenance=dict(p, supporting_substring=evidence),
            source_fact_overlap='Shares source material with knowledge-v2; not independent of that experiment.')

    for identifier, seed in focused.items():
        q, a = REWORD.get(identifier, (seed['question'], None))
        rows.append(make(identifier, seed, q, a or seed['answer'], seed['provenance']['supporting_substring']))
    for i, (source, q, a, evidence) in enumerate(EXTRA):
        rows.append(make(f'extra-{i:02d}', focused[source], q, a, evidence, derived=True))
    by_id = {r['id']: r for r in rows}
    dev = []
    for i, (identifier, question) in enumerate(DEV):
        original = by_id[identifier]
        row = make(f'dev-{i:02d}', focused[original['seed_id']], question,
                   original['messages'][2]['content'], original['provenance']['supporting_substring'], 'development')
        row['evaluation_scope'] = 'New wording of a training fact; development recall only, not unseen-fact evaluation.'
        dev.append(row)
    prompts = [r['messages'][1]['content'] for r in rows + dev]
    assert len(prompts) == len(set(prompts))
    assert all(r['messages'][2]['content'] not in r['messages'][1]['content'] for r in rows + dev)
    # Verify the entire response survives formatting and tokenization.
    from transformers import AutoTokenizer
    from tokipona_torch.training.data import inspect_example
    tokenizer = AutoTokenizer.from_pretrained(str(ROOT / 'models/SmolLM2-360M-Instruct'), local_files_only=True)
    for row in rows + dev:
        audit = inspect_example(row, tokenizer, 1024)
        assert not audit['truncated'] and audit['eos_supervised'], row['id']
        row.update(total_tokens=audit['original_tokens'], supervised_tokens=audit['supervised_tokens'])
    files = {name: ''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in contents).encode('utf-8')
             for name, contents in [('train.jsonl', rows), ('development.jsonl', dev)]}
    table = io.StringIO(newline='')
    writer = csv.DictWriter(table, fieldnames=['id', 'keyword', 'contributor', 'question', 'answer', 'pdf_pages', 'supporting_text', 'construction'])
    writer.writeheader()
    for row in rows:
        writer.writerow(dict(id=row['id'], keyword=row['keyword'], contributor=row['contributor'],
            question=row['messages'][1]['content'], answer=row['messages'][2]['content'],
            pdf_pages=', '.join(str(n) for n in sorted({p['pdf_page'] for p in row['provenance']['source_spans']})),
            supporting_text=row['provenance']['supporting_substring'], construction=row['construction']))
    files['questions.csv'] = table.getvalue().encode('utf-8-sig')
    manifest = dict(version='keyword-qa-v1', candidate_training_rows=len(rows), development_rows=len(dev),
        reused_or_rephrased_focused_seeds=len(focused), additional_questions=len(EXTRA),
        keywords=dict(sorted(Counter(r['keyword'] for r in rows).items())),
        contributors=len({r['contributor'] for r in rows}), max_tokens=max(r['total_tokens'] for r in rows + dev),
        source_sha256=sha(SOURCE.read_bytes()), generator_sha256=sha(Path(__file__).read_bytes()),
        output_sha256={name: sha(data) for name, data in files.items()}, final_test_used=False,
        training_started=False, limitations=[
            'Question count is not independent-fact count; WHO and other views can share a fact.',
            'Uneven keyword counts reflect available support; no quota-based invented answers.',
            'Development examples share training facts and were authored alongside training examples.',
            'Includes facts and sources already used for knowledge-v2 training; not a new held-out benchmark.',
            'Exact supporting substring and checksums establish traceability, not semantic correctness.',
            'All rows are candidates; approved_for_training is false pending dataset selection.',
            'Historical technical advice is attributed to its interview, not current best-practice guidance.'])
    files['manifest.json'] = (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    for name, data in files.items():
        path = OUT / name
        if path.exists() and path.read_bytes() != data:
            raise ValueError('Preserve changed existing dataset: ' + str(path))
    OUT.mkdir(parents=True, exist_ok=True)
    for name, data in files.items():
        (OUT / name).write_bytes(data)
    print(json.dumps(manifest, indent=2))


if __name__ == '__main__':
    main()
