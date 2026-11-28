"""Boundary regressions found while extracting the interview dialogue."""
import unittest
from scripts.extract_book_qa_v1 import extract,normalize


class DialogueBoundaries(unittest.TestCase):
    policy={'maximum_question_lines':12,'maximum_question_words':120,'minimum_answer_words':2}
    source={'part_divider_pdf_pages':[]}

    def section(self,pages):
        return dict(section_id='section-example',split='train',group_id='interview-example',contributor='Example',
            pages=[dict(pdf_page=i+1,text=t) for i,t in enumerate(pages)])

    def test_compound_question_does_not_leak_into_previous_answer(self):
        section=self.section(['AN INTERVIEW WITH EXAMPLE\nWhat defines a leader?\nA thoughtful person.\nHow should developers transition\ninto advocacy? What are the relevant\nskills in each role?\nKeep a strong engineering foundation.'])
        pairs,_=extract(section,self.source,self.policy)
        self.assertEqual(len(pairs),2)
        self.assertEqual(pairs[0]['answer'],'A thoughtful person.')
        self.assertEqual(pairs[1]['question'],'How should developers transition into advocacy? What are the relevant skills in each role?')

    def test_prefaced_lowercase_question_is_detected(self):
        pairs,_=extract(self.section(['AN INTERVIEW WITH EXAMPLE\nAs a remote worker, do you prefer books\nor podcasts?\nI prefer books for visual learning.']),self.source,self.policy)
        self.assertEqual(len(pairs),1)
        self.assertTrue(pairs[0]['question'].startswith('As a remote worker'))
        self.assertIn('question_context_expanded_review',pairs[0]['quality_flags'])

    def test_quoted_rhetorical_question_does_not_become_a_turn(self):
        text='AN INTERVIEW WITH EXAMPLE\nWhy review old code?\nI sometimes ask, \u201cDid I write this?\u201d\nIt can reveal better options.\nWhat helps you learn?\nPractice and patient reflection.'
        pairs,_=extract(self.section([text]),self.source,self.policy)
        self.assertEqual(len(pairs),2)
        self.assertIn('Did I write this?',pairs[0]['answer'])

    def test_cross_page_answer_reconstructs_with_offsets(self):
        section=self.section(['AN INTERVIEW WITH EXAMPLE\nWhy teach?\nIt reveals gaps',
            'in your understanding.\nWhat happens next?\nYou practice explaining clearly.'])
        pairs,_=extract(section,self.source,self.policy)
        answer=pairs[0]
        self.assertEqual(answer['answer'],'It reveals gaps in your understanding.')
        evidence=[section['pages'][s['pdf_page']-1]['text'][s['start_char']:s['end_char']] for s in answer['answer_source']]
        self.assertEqual(normalize(' '.join(evidence)),answer['answer'])
        self.assertEqual([s['pdf_page'] for s in answer['answer_source']],[1,2])
        self.assertFalse(answer['approved_for_training'])


if __name__=='__main__':
    unittest.main()
