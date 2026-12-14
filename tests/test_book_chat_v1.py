"""Integration checks for the reviewed local book dataset and real tokenizer.

Skipped when ignored local book/model assets are unavailable.
"""
import hashlib
import json
from pathlib import Path
import unittest

from transformers import AutoTokenizer
from tokipona_torch.training.paths import manifest_input
from tokipona_torch.training.data import inspect_example, load_dataset

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/'data/book_assistant_v1/chat_v1'


@unittest.skipUnless((DATA/'manifest.json').exists() and (ROOT/'models/SmolLM2-360M-Instruct/tokenizer.json').exists(),
                     'Requires prepared local book chats and SmolLM2 tokenizer')
class BookChatTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tokenizer = AutoTokenizer.from_pretrained(ROOT/'models/SmolLM2-360M-Instruct', local_files_only=True)
        cls.rows = [json.loads(line) for split in ('train','validation')
                    for line in (DATA/f'{split}.jsonl').read_text(encoding='utf8').splitlines()]
        cls.manifest = json.loads((DATA/'manifest.json').read_text(encoding='utf8'))

    def test_full_response_masks_and_training_loader(self):
        for row in self.rows:
            with self.subTest(id=row['id']):
                audit = inspect_example(row,self.tokenizer,512)
                self.assertFalse(audit['truncated'])
                self.assertTrue(audit['eos_supervised'])
                self.assertEqual(audit['target_text'],row['messages'][-1]['content']+self.tokenizer.eos_token+'\n')
                self.assertGreater(sum(t['label']==-100 for t in audit['tokens']),0)
        for split, count in [('train',17),('validation',8)]:
            self.assertEqual(len(load_dataset(DATA/f'{split}.jsonl',self.tokenizer,512,'response')),count)

    def test_provenance_and_reserved_groups(self):
        sections = [json.loads(line) for line in (ROOT/'data/prepared/living_by_the_code/sections.jsonl').read_text(encoding='utf8').splitlines()]
        sections = {s['section_id']:s for s in sections}
        for row in self.rows:
            source = sections[row['section_id']]
            self.assertEqual(row['split'],source['split'])
            self.assertNotEqual(source['split'],'test')
            pages = {p['pdf_page']:p['text'] for p in source['pages']}
            parts = []
            for span in row['excerpt_source']:
                page = pages[span['pdf_page']]
                self.assertEqual(hashlib.sha256(page.encode()).hexdigest(),span['prepared_page_sha256'])
                parts.append(page[span['start_char']:span['end_char']])
            self.assertEqual(' '.join(' '.join(parts).split()),row['excerpt'])
        groups = [{r['group_id'] for r in self.rows if r['split']==s} for s in ('train','validation')]
        self.assertFalse(groups[0]&groups[1])

    def test_artifact_hashes(self):
        for filename, expected in self.manifest['output_sha256'].items():
            self.assertEqual(hashlib.sha256((DATA/filename).read_bytes()).hexdigest(),expected)
        for filename, expected in self.manifest['input_sha256'].items():
            self.assertEqual(hashlib.sha256(manifest_input(filename).read_bytes()).hexdigest(),expected)


if __name__=='__main__':
    unittest.main()
