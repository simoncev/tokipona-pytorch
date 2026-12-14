"""Conversation isolation and audit-log checks without loading a model."""
from contextlib import redirect_stdout
from copy import deepcopy
import io
import json
from pathlib import Path
import tempfile
import unittest

from applications.ollama_console.main import Console, DEFAULT_OPTIONS, Journal, LocalAPI, parameter_map, validate_options


class FakeAPI:
    def __init__(self):
        self.requests = []
        self.fail = False

    def call(self, path, body=None):
        if path == '/api/show':
            return dict(system='Stored system instruction', template='test template', parameters='')
        if path == '/api/tags':
            return dict(models=[dict(name='book:latest', digest='book-hash'),
                                dict(name='base:latest', digest='base-hash')])
        if path != '/api/chat':
            raise AssertionError(path)
        self.requests.append(deepcopy(body))
        if self.fail:
            raise RuntimeError('Test server error')
        return dict(done=True, done_reason='stop', message=dict(role='assistant', content='Answer'),
                    prompt_eval_count=12, eval_count=1)


class ConsoleTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.path = Path(temporary.name) / 'session.jsonl'
        self.journal = Journal(self.path)
        self.addCleanup(self.journal.close)
        self.api = FakeAPI()
        self.console = Console(self.api, self.journal, 'book', 'base', DEFAULT_OPTIONS)
        output = redirect_stdout(io.StringIO())
        output.__enter__()
        self.addCleanup(output.__exit__, None, None, None)

    def test_fresh_requests_do_not_retain_answers(self):
        self.console.ask('book', 'First')
        self.console.ask('book', 'Second')
        self.assertEqual(self.console.history, [])
        self.assertEqual(self.api.requests[-1]['messages'], [
            dict(role='system', content='Stored system instruction'),
            dict(role='user', content='Second')])

    def test_history_retains_only_successful_exchanges(self):
        self.console.history_enabled = True
        self.console.ask('book', 'First')
        self.api.fail = True
        with self.assertRaisesRegex(RuntimeError, 'Test server error'):
            self.console.ask('book', 'Failed')
        self.api.fail = False
        self.console.ask('book', 'Next')
        contents = [m['content'] for m in self.api.requests[-1]['messages']]
        self.assertEqual(contents, ['Stored system instruction', 'First', 'Answer', 'Next'])

    def test_comparison_is_fresh_and_preserves_conversation(self):
        self.console.history_enabled = True
        self.console.ask('book', 'Old conversation')
        previous = deepcopy(self.console.history)
        self.console.compare('Identical question')
        first, second = self.api.requests[-2:]
        self.assertEqual(first['messages'], second['messages'])
        self.assertEqual(first['options'], second['options'])
        self.assertEqual(len(first['messages']), 2)
        self.assertEqual(self.console.history, previous)
        records = [json.loads(line) for line in self.path.read_text(encoding='utf-8').splitlines()]
        requests = [r for r in records if r['event'] == 'request']
        self.assertEqual(requests[-2]['comparison_id'], requests[-1]['comparison_id'])
        self.assertTrue(requests[-1]['independent'])

    def test_unicode_multiline_request_and_raw_response_are_logged(self):
        prompt = 'Hadi Hariri:\r\n“Don’t believe.”\n\nQuote exactly.'
        self.console.system_override = 'Custom system'
        self.console.ask('book', prompt)
        records = [json.loads(line) for line in self.path.read_text(encoding='utf-8').splitlines()]
        request = next(r for r in records if r['event'] == 'request')
        response = next(r for r in records if r['event'] == 'response')
        snapshot = next(r for r in records if r['event'] == 'model_snapshot')
        self.assertEqual(request['body']['messages'][-1]['content'], prompt)
        self.assertEqual(request['body']['messages'][0]['content'], 'Custom system')
        self.assertEqual(response['request_id'], request['request_id'])
        self.assertEqual(snapshot['digest'], 'book-hash')
        self.assertEqual(response['body']['message']['content'], 'Answer')

    def test_existing_log_is_preserved(self):
        self.journal.write('marker')
        before = self.path.read_bytes()
        with self.assertRaises(FileExistsError):
            Journal(self.path)
        self.assertEqual(before, self.path.read_bytes())

    def test_parameter_display_order_does_not_flag_false_difference(self):
        first = 'temperature  0\nstop  "a"\nstop "b"'
        second = 'stop "a"\nstop   "b"\ntemperature 0'
        self.assertEqual(parameter_map(first), parameter_map(second))
        self.assertNotEqual(parameter_map(first), parameter_map('temperature 0\nstop "a"'))

    def test_local_endpoint_and_cpu_guards(self):
        for host in ('https://localhost:11434', 'http://example.com',
                     'http://localhost:11434/other', 'http://user:pass@localhost:11434'):
            with self.assertRaises(ValueError):
                LocalAPI(host)
        for override in (dict(num_gpu=1), dict(num_predict=0), dict(temperature=float('nan'))):
            with self.assertRaises(ValueError):
                validate_options(dict(DEFAULT_OPTIONS, **override))


if __name__ == '__main__':
    unittest.main()
