import json
import unittest
from unittest.mock import Mock, patch

from applications.shared.web import reading_response
from tokipona_torch.runtime.book_engine import generation_timing
from tokipona_torch.runtime.llama import read_completion
from tokipona_torch.runtime.ollama_api import read_chat
from tokipona_torch.runtime.runpod_inference import RunpodInference, MODEL, DIGEST


class TimingTests(unittest.TestCase):
    @patch('time.perf_counter', return_value=12.5)
    def test_ollama_first_content_only(self, clock):
        lines = [json.dumps(dict(message=dict(content=text), done=i == 3))
                 for i, text in enumerate(['', '{', '}', ''])]
        result = read_chat(lines, 10)
        self.assertEqual(result['message']['content'], '{}')
        self.assertEqual(result['first_token_seconds'], 2.5)
        clock.assert_called_once()

    @patch('time.perf_counter', return_value=10.1)
    def test_llama_content_and_finish(self, clock):
        lines = [b'data: ' + json.dumps(dict(choices=[dict(delta=dict(content=text),
                 finish_reason=finish)])).encode() for text, finish in [('', None), ('{', None), ('}', 'stop')]]
        result = read_completion(lines, 10)
        self.assertEqual(result['choices'][0]['message']['content'], '{}')
        self.assertAlmostEqual(result['first_token_seconds'], .1)
        clock.assert_called_once()

    def test_interrupted_streams(self):
        for reader in (read_completion, read_chat):
            with self.assertRaises(RuntimeError):
                reader([], 0)

    def test_runpod_cold_start(self):
        backend = RunpodInference(Mock(), 'example', 'test')
        reply = dict(load_duration=97302197454, prompt_eval_duration=62530920000,
                     eval_count=7, eval_duration=3206191000, message=dict(content='private'))
        backend.request = Mock(return_value=dict(id='job', status='COMPLETED', delayTime=341315,
            output=dict(digest=DIGEST, vram=11208962866, response=reply)))
        response = backend.chat(dict(model=MODEL, messages=[], format={}))
        public = reading_response(dict(trace=[], timing=generation_timing(response)))
        self.assertEqual(public['timing'], dict(estimated=True, first_token_seconds=159.833,
                                                 queue_seconds=341.315, tokens_per_second=2.18))
        self.assertNotIn('private', json.dumps(public))
        self.assertEqual(generation_timing(dict(eval_duration=0, eval_count=0)), {})
