import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock

from scripts.compare_mellum2 import CHALLENGE, MODELS, challenge_sources, check_pair, citations, evaluate, prompt


class MellumPilotTests(unittest.TestCase):
    def test_pair_guard(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            task = dict(index='a', question='Why?', prompt_sha256='b', model='instruct')
            (folder / 'instruct-why.json').write_text(json.dumps(dict(task=task)))
            check_pair(folder, 'thinking', 'why', dict(task, model='thinking'))
            with self.assertRaises(SystemExit):
                check_pair(folder, 'thinking', 'why', dict(task, prompt_sha256='changed'))

    def test_challenge_source_order_is_independent_of_rank(self):
        index = Mock()
        index.search.side_effect = [
            [dict(pages=[page], book='Book', excerpt=str(page)) for page in pages]
            for pages in ([121, 130, 120], [346], [46, 58])
        ]
        sources = challenge_sources(index)
        self.assertEqual([s['pages'][0] for s in sources], [120, 121, 346, 58, 46])
        for question in CHALLENGE.values():
            message = prompt(sources, question)[1]['content']
            self.assertIn('[S1] Book PDF pages [120]', message)
            self.assertIn('[S3] Book PDF pages [346]', message)
            self.assertTrue(message.endswith(question))

    def test_missing_evidence_stops_challenge(self):
        index = Mock()
        index.search.return_value = []
        with self.assertRaisesRegex(RuntimeError, '120'):
            challenge_sources(index)

    def test_grouped_citations(self):
        self.assertEqual(citations('[S1,S2, S3] and [S3]'), ['1', '2', '3'])

    def test_paired_input_and_output(self):
        api = Mock()
        passages = [dict(book='Example', pages=[i], excerpt=str(i)) for i in range(5)]
        messages = prompt(passages, 'Why?')
        for mode, limit in MODELS.items():
            api.call.return_value = dict(message=dict(content='An answer [S3]', thinking='discard'),
                                         done_reason='stop', eval_count=80)
            result = evaluate(api, 'example', mode, messages, limit)
            request = api.call.call_args.args[1]
            self.assertEqual(request['messages'], messages)
            self.assertEqual(request['think'], mode == 'thinking')
            self.assertEqual(request['options']['num_gpu'], 0)
            self.assertEqual(request['options']['num_predict'], limit)
            self.assertEqual(result['citations'], ['3'])
            self.assertNotIn('discard', str(result))

    def test_truncation(self):
        api = Mock()
        api.call.return_value = dict(message=dict(content='partial'), done_reason='length')
        self.assertFalse(evaluate(api, 'example', 'thinking', [], 10)['answer'])
