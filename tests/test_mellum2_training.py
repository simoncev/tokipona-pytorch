"""Tests run offline, with no GPU, model weights or book files."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import os
from types import SimpleNamespace
from unittest.mock import Mock, patch

from scripts.train_mellum2 import MODEL, load_data, tokenize, train
from scripts.evaluate_mellum2_grounding import QUESTIONS


class ToyTokenizer:
    def apply_chat_template(self, turns, **kwargs):
        return ''.join(t['content'] for t in turns)

    def __call__(self, text, **kwargs):
        return dict(input_ids=list(map(ord, text)), attention_mask=[1]*len(text),
                    offset_mapping=[(i,i+1) for i in range(len(text))])


class TrainingChecks(unittest.TestCase):
    def test_revision_without_private_config_fields(self):
        revision = '273d9c1c6882ac8e1562e5b7e043857d35a787b6'
        hf = Mock()
        hf.AutoConfig.from_pretrained.return_value = SimpleNamespace(model_type='mellum')
        hf.AutoModelForCausalLM.from_pretrained.side_effect = RuntimeError('stop before weights')
        args = SimpleNamespace(revision=revision, steps=0, four_bit=True)
        with patch.dict(os.environ, USE_HUB_KERNELS='1'), patch.dict('sys.modules', torch=Mock(), transformers=hf, peft=Mock()):
            with self.assertRaisesRegex(RuntimeError, 'stop before weights'):
                train(args, {'train':[], 'validation':[]})
            self.assertEqual(os.environ['USE_HUB_KERNELS'], '0')
        self.assertIs(hf.AutoModelForCausalLM.from_pretrained.call_args.kwargs['use_kernels'], False)
        hf.AutoConfig.from_pretrained.assert_called_once_with(MODEL, revision=revision)
        hf.AutoTokenizer.from_pretrained.assert_called_once_with(MODEL, revision=revision)
        self.assertEqual(hf.AutoModelForCausalLM.from_pretrained.call_args.kwargs['revision'], revision)
        self.assertEqual(hf.AutoModelForCausalLM.from_pretrained.call_args.kwargs['experts_implementation'], 'eager')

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
