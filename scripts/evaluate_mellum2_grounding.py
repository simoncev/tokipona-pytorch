"""Fresh paired evidence checks, with warm models and rotated source labels."""
from hashlib import sha256
import json
import re
import sys
from scripts.compare_mellum2 import MODELS, RUNS, LocalAPI, reading_index, prompt, evaluate, local_only, check_pair

SEARCH = [
    ('os-concepts', 'page size bits offset address space', 467),
    ('thinking', 'pigeonhole principle socks', 107),
    ('ai-history', '1997 Deep Blue Kasparov rematch', 311),
    ('os-concepts', 'page size bits offset address space', 477),
    ('thinking', 'pigeonhole principle socks', 104),
]
QUESTIONS = {
    'paging': ('With 36-bit logical byte addresses and pages of 8192 bytes, how many high-order bits designate the page number? Cite the general formula.', 36 - ((8192).bit_length() - 1), 467),
    'counting': ('If there are 9 mailboxes, what minimum number of letters guarantees that one mailbox gets at least two? Cite the general mailbox principle.', 9 + 1, 104),
    'history': ('How many calendar years elapsed from Kasparov’s birth year to the year Deep Blue defeated him in the six-game match? Cite the passage with both dates.', 1997 - 1963, 311),
}


def evidence(index):
    sources = []
    for book, query, page in SEARCH:
        match = next(s for s in index.search(query, book, k=5) if s['pages'] == [page])
        sources.append(match)
    return sources


def score(record):
    answer = record['result']['answer'].strip()
    reference = record['reference']
    numbers = re.findall(r'\b\d+\b', answer)
    citations = re.findall(r'\[S(\d+)\]', answer)
    return dict(number=numbers == [str(reference['number'])],
                source=citations == [str(reference['label'])],
                format=bool(re.fullmatch(r'\d+ \[S\d+\]', answer)))


def main():
    directory = RUNS / 'mellum2-grounding'
    directory.mkdir(exist_ok=True, parents=True)
    api = LocalAPI('http://127.0.0.1:11434', timeout=1800)
    index = reading_index()
    sources = evidence(index)
    models = {m['name'].lower(): m['digest'] for m in api.call('/api/tags')['models']}
    for mode, limit in MODELS.items():
        name = f'JetBrains/mellum2-{mode}-q6_k:latest'
        warm = False
        for trial in range(2):
            items = sources[trial*2:] + sources[:trial*2]
            for case, (question, expected, page) in QUESTIONS.items():
                tag = f'{case}-{trial+1}'
                messages = prompt(items, question + ' Return only the integer result and one citation in the form NUMBER [S#].')
                task = dict(model=name, digest=models[name.lower()], question=question, index=index.fingerprint,
                            prompt_sha256=sha256(json.dumps(messages).encode()).hexdigest())
                check_pair(directory, mode, tag, task)
                path = directory / f'{mode}-{tag}.json'
                if path.exists():
                    if json.loads(path.read_text(encoding='utf8'))['task'] != task:
                        raise SystemExit('Inputs changed')
                    continue
                if not warm:
                    print('Warming', mode, flush=True)
                    evaluate(api, name, mode, [dict(role='user',content='Say OK.')], 8)
                    warm = True
                print('Running', mode, tag, flush=True)
                result = evaluate(api, name, mode, messages, limit, last=tag=='history-2')
                label = next(i for i,s in enumerate(items,1) if s['pages']==[page])
                record = dict(task=task, sources=items, result=result, reference=dict(number=expected, page=page, label=label))
                record['score'] = score(record)
                tmp = path.with_suffix('.tmp')
                tmp.write_text(json.dumps(record, indent=2), encoding='utf8')
                tmp.replace(path)
                print(tag, result['seconds'], result['generated_tokens'], flush=True)


if __name__ == '__main__':
    sys.addaudithook(local_only)
    main()

