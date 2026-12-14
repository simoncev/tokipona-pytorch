"""Regression checks for the shared helpers extracted from 0.1."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tokipona_torch.shared.paths import ROOT


class SharedHelpers(unittest.TestCase):
    def test_legacy_training_imports(self):
        from tokipona_torch import book_sampling, data, model, paths, pilot
        from tokipona_torch.training import book_sampling as sampling
        from tokipona_torch.training import data as datasets, model as lora
        from tokipona_torch.training import paths as inputs, pilot as training

        self.assertIs(data.encode, datasets.encode)
        self.assertIs(model.add_lora, lora.add_lora)
        self.assertIs(pilot.run_pilot, training.run_pilot)
        self.assertIs(book_sampling.BookBalancedSampler, sampling.BookBalancedSampler)
        name = 'book_sources/example.json'
        self.assertEqual(paths.manifest_input(name), inputs.manifest_input(name))

    def test_legacy_imports_use_shared_implementations(self):
        from tokipona_torch import data, model, paths, pilot
        from tokipona_torch.shared import generation, messages, model as loaders

        self.assertEqual(paths.ROOT, ROOT)
        self.assertIs(data.chat_messages, messages.chat_messages)
        self.assertIs(pilot.generate_answer, generation.generate_answer)
        for name in ('device_for', 'load_base', 'load_adapter'):
            self.assertIs(getattr(model, name), getattr(loaders, name))

    def test_lightweight_imports_outside_project(self):
        # Disable site packages so an eager ML dependency fails immediately.
        probe = """
import sys
sys.path.insert(0, sys.argv[1])
from tokipona_torch.shared.paths import ROOT
from tokipona_torch.shared.generation import generate_answer
from tokipona_torch.shared.messages import chat_messages
from applications.book_cli import main
from tokipona_torch import __main__
assert str(ROOT) == sys.argv[1]
assert 'tokipona_torch.training' not in sys.modules
assert not {'tokipona_torch.pilot', 'tokipona_torch.data', 'torch', 'peft',
            'transformers'}.intersection(sys.modules)
"""
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as cwd:
            subprocess.run([sys.executable, '-I', '-S', '-c', probe, str(root)],
                           cwd=cwd, check=True)
