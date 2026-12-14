"""Local project book catalog for chat greetings."""
import json
from pathlib import Path
from .paths import FINAL_TRAINING

DEFAULT_MODEL = 'tokipona-decoding-llms-v1:latest'
PREVIOUS_MODEL = 'tokipona-think-algorithms-v1:latest'
FINAL_ADAPTER = FINAL_TRAINING / 'adapter'

DATA = Path(__file__).resolve().parents[1] / 'data'


def is_hello(question):
    return question.strip().casefold().rstrip('!.?') == 'hello'


def greeting(indexed_titles=None):
    with (DATA / 'merged_keyword_qa_v1/train.jsonl').open(encoding='utf-8') as stream:
        titles = {json.loads(line)['book'] for line in stream if line.strip()}
    for path in DATA.glob('*_sft_v1/manifest.json'):
        title = json.loads(path.read_text(encoding='utf-8-sig')).get('title')
        if title:
            titles.add(title)
    indexed = set(indexed_titles or ())
    lines = [f'Hello! There are {len(titles)} books in the project catalog.', '']
    for i, title in enumerate(sorted(titles), 1):
        label = ' [searchable here]' if title in indexed else ''
        lines.append(f'{i}. {title}{label}')
    lines.extend(['', 'Prompt template', 'In [book title], [what / why / where / when / how / which] [specific question]?',
                  '', 'Example', 'In Living by the Code, where does Hadi Hariri suggest starting to gain public-speaking experience?'])
    return '\n'.join(lines)
