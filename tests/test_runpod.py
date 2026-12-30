import random
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from scripts.train_mellum2 import snapshot, restore_gpu


class GPUTransfer(unittest.TestCase):
    def test_pod_precision(self):
        import runpy
        precision = runpy.run_path('runpod/pod.py')['precision']
        self.assertEqual(precision(24467), ['--four-bit'])
        self.assertEqual(precision(46068), [])
        with self.assertRaises(SystemExit):
            precision(16000)

    def test_restart(self):
        import torch
        torch.set_num_threads(1)
        def make():
            model = torch.nn.Linear(3,2)
            model.bias.requires_grad_(False)
            model.bias.data.zero_()
            return model,torch.optim.AdamW([model.weight],lr=0.001)

        def update(net, opt):
            opt.zero_grad()
            net(torch.randn(2,3)*random.random()).square().mean().backward()
            opt.step()

        first, opt = make()
        update(first,opt)
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'checkpoint.pt'
            snapshot(p,first,opt,{'order':'a'},[{'step':1}])
            update(first,opt)
            second,opt2 = make()
            with self.assertRaises(ValueError):
                restore_gpu(p,second,opt2,{'order':'b'})
            self.assertEqual(restore_gpu(p,second,opt2,{'order':'a'}),[{'step':1}])
            update(second,opt2)
            self.assertTrue(torch.equal(first.weight,second.weight))

    def test_archive(self):
        p = Path('runs/tokipona-runpod.zip')
        if not p.exists():
            self.skipTest('Prepare archive first')
        with tempfile.TemporaryDirectory() as d, zipfile.ZipFile(p) as z:
            self.assertEqual(set(z.namelist()),{'scripts/__init__.py','scripts/train_mellum2.py',
                'runpod/pod.py',*('runs/mellum2-full-v1/'+n for n in
                                  ['train.jsonl','validation.jsonl','test.jsonl','manifest.json'])})
            z.extractall(d)
            cmd=[sys.executable,'runpod/pod.py','check']
            result=subprocess.run(cmd,cwd=d,capture_output=True,text=True,check=True)
            self.assertIn('4853',result.stdout)
            with (Path(d)/'runs/mellum2-full-v1/train.jsonl').open('ab') as f:
                f.write(b' ')
            result=subprocess.run(cmd,cwd=d,capture_output=True,text=True)
            self.assertNotEqual(result.returncode,0)
            self.assertIn('integrity check',result.stderr)
