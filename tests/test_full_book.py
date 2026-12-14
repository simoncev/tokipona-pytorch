"""Coverage, quotation fidelity, and local retrieval checks for the expanded data."""
import json
from pathlib import Path
import tempfile
import unittest

from tokipona_torch.book_chat_cli import BookIndex, SYSTEM

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data/book_assistant_v1/full_v1'


@unittest.skipUnless((DATA/'manifest.json').exists(),'Requires local full-book preparation')
class FullBookChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows={s:[json.loads(line) for line in (DATA/f'{s}.jsonl').read_text(encoding='utf8').splitlines()]
                  for s in ('train','validation')}

    def test_every_eligible_passage_covered_and_no_test_leakage(self):
        groups=[]
        for split in ('train','validation'):
            source=ROOT/f'data/book_assistant_v1/sources/{split}.passages.jsonl'
            expected={json.loads(line)['id'] for line in source.read_text(encoding='utf8').splitlines()}
            actual={r['source_id'] for r in self.rows[split] if r['kind']=='source_quote'}
            self.assertEqual(actual,expected)
            groups.append({r['group_id'] for r in self.rows[split]})
            self.assertTrue(all(r['split']==split for r in self.rows[split]))
        self.assertEqual([len(g) for g in groups],[33,4])
        self.assertFalse(groups[0]&groups[1])

    def test_quote_targets_and_qualification_are_explicit(self):
        from scripts.prepare_full_book import ALLOWED_FLAGS
        for rows in self.rows.values():
            for row in rows:
                source=row['provenance']
                if row['kind']=='source_quote':
                    self.assertTrue(row['messages'][-1]['content'].endswith('"'+source['text']+'"'))
                elif row['kind']=='interview_qa':
                    self.assertTrue(set(source['quality_flags'])<=ALLOWED_FLAGS)
                    self.assertTrue(row['messages'][-1]['content'].endswith('"'+source['answer']+'"'))
                self.assertEqual(row['messages'][0]['content'],SYSTEM)
                self.assertLessEqual(row['total_tokens'],1536)

    def test_named_contributor_retrieval_and_empty_query(self):
        index=BookIndex(ROOT/'data/book_assistant_v1/sources/train.passages.jsonl')
        hits=index.search('What makes a good leader according to Britt Barak?')
        self.assertTrue(hits)
        self.assertEqual(hits[0]['contributor'],'Britt Barak')
        self.assertEqual(index.search('what is the'),[])

    def test_focused_qa_evidence_is_selected_for_specific_question(self):
        index=BookIndex(ROOT/'data/book_assistant_v1/sources/train.passages.jsonl',DATA/'train.jsonl')
        hit=index.search('What advice does Hadi Hariri give about starting public speaking?',k=1)[0]
        self.assertEqual(hit['contributor'],'Hadi Hariri')
        self.assertTrue(hit.get('focused_qa'))
        self.assertIn('User groups and meetups',hit['text'])

    def test_reserved_source_index_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/'reserved.jsonl'
            p.write_text(json.dumps(dict(split='test'))+'\n',encoding='utf8')
            with self.assertRaisesRegex(ValueError,'reserved'):
                BookIndex(p)


if __name__=='__main__': unittest.main()
