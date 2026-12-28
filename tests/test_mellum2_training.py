"""Tests run offline, with no GPU, model weights or book files."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scripts.train_mellum2 import load_data, tokenize
from scripts.evaluate_mellum2_grounding import QUESTIONS


class ToyTokenizer:
    def apply_chat_template(self, turns, **kwargs):
        return ''.join(t['content'] for t in turns)

    def __call__(self, text, **kwargs):
        return dict(input_ids=list(map(ord, text)), attention_mask=[1]*len(text),
                    offset_mapping=[(i,i+1) for i in range(len(text))])


class TrainingChecks(unittest.TestCase):
    def row(self, number):
        return dict(id=str(number), book='book', group=f'group-{number}', negative=False,
                    sources=[['book',number+i] for i in range(5)],
                    messages=[dict(role='system', content='system'), dict(role='user',content=f'question-{number}'),
                              dict(role='assistant',content='answer [S1]')])

    def test_no_prompt_loss(self):
        row = self.row(10)
        labels = tokenize(ToyTokenizer(), row, 100)['labels']
        boundary = len('systemquestion-10')
        self.assertEqual(labels[:boundary], [-100]*boundary)
        self.assertEqual(''.join(map(chr,labels[boundary:])), 'answer [S1]')
        with self.assertRaises(ValueError):
            tokenize(ToyTokenizer(), row, 17)

    def test_no_page_leakage(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for i, split in enumerate(('train','validation','test')):
                (root / f'{split}.jsonl').write_text(json.dumps(self.row(10*i)))
            load_data(root)
            (root/'test.jsonl').write_text(json.dumps(self.row(14)))
            with self.assertRaisesRegex(ValueError,'Split overlap'):
                load_data(root)

    def test_reference_numbers(self):
        self.assertEqual([q[1] for q in QUESTIONS.values()], [23, 10, 34])
