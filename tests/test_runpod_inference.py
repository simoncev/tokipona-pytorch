from unittest import TestCase
from unittest.mock import Mock, patch

from runpod.serverless import worker
from tokipona_torch.runtime.runpod_inference import RunpodInference, MODEL, DIGEST


class ServerlessTests(TestCase):
    def setUp(self):
        self.local = Mock(model='cpu', threads=4)
        self.local.models.return_value = [dict(name='cpu', digest='test')]
        self.backend = RunpodInference(self.local, 'demo-123', 'test-key')
        self.backend.request = Mock()
        self.query = dict(model=MODEL, messages=[dict(role='user', content='Hello')],
                          format={'type': 'object'}, options={'num_gpu': 0})

    def test_local_and_model_list_do_not_start_remote_jobs(self):
        self.assertEqual(self.backend.models()[-1], dict(name=worker.MODEL, digest=worker.DIGEST))
        self.backend.chat(dict(self.query, model='cpu'))
        self.local.chat.assert_called_once()
        self.backend.request.assert_not_called()

    @patch('time.sleep')
    @patch.object(worker, 'api')
    def test_queue_and_gpu(self, api, sleep):
        answer = dict(done=True, message=dict(content='{}'))
        api.side_effect = [answer, dict(models=[dict(digest=DIGEST, size_vram=11000000000)])]
        def respond(route, body=None):
            if route == 'run':
                self.assertEqual(set(body['input']), {'messages', 'format'})
                self.output = worker.handler(body)
                return dict(id='123-abc', status='IN_QUEUE')
            self.assertEqual(route, 'status/123-abc')
            return dict(status='COMPLETED', output=self.output)
        self.backend.request.side_effect = respond
        self.assertEqual(self.backend.chat(self.query), answer)
        self.assertNotIn('num_gpu', api.call_args_list[0].args[1]['options'])

    @patch('time.sleep')
    @patch('time.monotonic', side_effect=[0, 265, 417, 600])
    def test_cold_start_and_timeout(self, clock, sleep):
        self.backend.request.side_effect = [
            dict(id='abc', status='IN_QUEUE'),
            dict(status='IN_PROGRESS'), dict(status='IN_PROGRESS')]
        with self.assertRaisesRegex(RuntimeError, 'timed out'):
            self.backend.chat(self.query)
        self.assertEqual(self.backend.request.call_args_list[0].args[1]['policy'],
                         dict(executionTimeout=180000, ttl=600000))
        self.assertEqual(sleep.call_count, 2)

    def test_reject_unexpected_model_and_cpu(self):
        for digest, vram in [('wrong', 1000), (DIGEST, 0)]:
            self.backend.request.return_value = dict(id='abc', status='COMPLETED',
                                                     output=dict(digest=digest, vram=vram))
            with self.assertRaises(RuntimeError):
                self.backend.chat(self.query)

    def test_invalid_configuration(self):
        for endpoint, key in [('https://elsewhere', 'abc'), ('test1', '')]:
            with self.assertRaises(ValueError):
                RunpodInference(self.local, endpoint, key)

    def test_local_ollama_and_runpod_with_identical_weights(self):
        self.local.backend = 'ollama'
        self.local.models.return_value = [dict(name=MODEL, digest=DIGEST)]
        backend = RunpodInference(self.local, 'demo-123', 'test-key', separate_local=True)
        backend.request = Mock(return_value=dict(id='abc', status='COMPLETED',
                               output=dict(digest=DIGEST, vram=1, response='remote')))
        self.assertEqual([m['name'] for m in backend.models()], [MODEL, 'runpod/' + MODEL])
        backend.chat(self.query)
        self.local.chat.assert_called_once_with(self.query)
        backend.request.assert_not_called()
        self.assertEqual(backend.chat(dict(self.query, model='runpod/' + MODEL)), 'remote')
        backend.request.assert_called_once()
