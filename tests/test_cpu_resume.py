import tempfile
import unittest
from pathlib import Path

import torch
from scripts.train_mellum2_cpu import restore, save_state


class TestResume(unittest.TestCase):
    def test_mid_batch(self):
        def setup():
            model = torch.nn.Linear(3, 2)
            return model, torch.optim.AdamW(model.parameters(), lr=0.001)

        def backward(model):
            model(torch.ones(1, 3)).square().sum().backward()

        m, opt = setup()
        backward(m)
        opt.step()
        opt.zero_grad(set_to_none=True)
        backward(m)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            save_state(path, m, opt, {'seed':42}, 5, [1.0], [{'step':1}])
            other, opt2 = setup()
            with self.assertRaises(ValueError):
                restore(path, other, opt2, {'seed':43})
            self.assertEqual(restore(path, other, opt2, {'seed':42}), (5,[1.0],[{'step':1}]))
            for model, optimizer in [(m,opt),(other,opt2)]:
                backward(model)
                optimizer.step()
            for p, q in zip(m.parameters(),other.parameters()):
                self.assertTrue(torch.equal(p,q))
