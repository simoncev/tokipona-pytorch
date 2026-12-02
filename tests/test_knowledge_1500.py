"""Checks for the experimental closed-book dataset and its evaluation scopes."""
import json
from pathlib import Path
import unittest

from scripts.prepare_knowledge_1500 import OUT, SYSTEM, read, sha
from scripts.train_knowledge_1500 import validate_dataset


@unittest.skipUnless((OUT / 'manifest.json').exists(), 'Prepare local knowledge candidates first')
class KnowledgeDatasetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest, cls.train, cls.unseen, cls.known, cls.probes = validate_dataset()

    def test_exact_candidate_and_seed_counts(self):
        self.assertEqual(len(self.train), 1500)
        from collections import Counter
        counts = Counter(r['seed_id'] for r in self.train)
        self.assertEqual(len(counts), 300)
        self.assertEqual(set(counts.values()), {5})
        self.assertEqual(len({r['group_id'] for r in self.train}), 33)

    def test_prompts_do_not_supply_answers(self):
        for row in self.train:
            user, answer = row['messages'][1]['content'], row['messages'][2]['content']
            self.assertNotIn('Interview excerpt:', user)
            self.assertNotIn('Quote this supplied', user)
            self.assertNotIn(answer, user)
            self.assertEqual(row['messages'][0]['content'], SYSTEM)

    def test_seen_and_unseen_evaluation_are_distinguished(self):
        train_groups = {r['group_id'] for r in self.train}
        self.assertFalse(train_groups & {r['group_id'] for r in self.unseen})
        self.assertTrue({r['group_id'] for r in self.known} <= train_groups)
        self.assertEqual(len(self.unseen), 33)
        self.assertEqual(len(self.known), 60)
        self.assertEqual(len(self.probes), 8)
        prompts = {r['messages'][1]['content'] for r in self.train}
        self.assertFalse(prompts & {r['messages'][1]['content'] for r in self.known + self.probes})

    def test_focused_evidence_and_targets_are_complete(self):
        for row in self.train:
            self.assertLessEqual(row['total_tokens'], 1024)
            self.assertGreater(row['supervised_tokens'], 1)
            self.assertLess(row['supervised_tokens'], row['total_tokens'])
            if row['method'] == 'assistant_authored_source_review':
                p = row['provenance']
                self.assertIn(p['supporting_substring'], p['text'])

    def test_final_test_is_not_a_dataset_input(self):
        self.assertFalse(self.manifest['final_test_used'])
        self.assertFalse(any('/test.' in p or '/test/' in p
                             for p in self.manifest['input_sha256']))

    def test_source_checksums_match_manifest(self):
        for name, expected in self.manifest['output_sha256'].items():
            self.assertEqual(sha(OUT / name), expected)


if __name__ == '__main__':
    unittest.main()
