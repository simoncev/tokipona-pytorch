"""Candidate resolution must preserve ambiguity and never autocorrect a person."""
import unittest

from tokipona_torch.runtime.person_names import PersonNames, one_edit


def names(*forms):
    return PersonNames((name, 'a', 1) for name in forms)


class PersonNameTests(unittest.TestCase):
    def test_expanded_names_and_initials(self):
        forms = ['Terrence J. Sejnowski', 'Terrence Joseph Sejnowski', 'T. J. Sejnowski',
                 'T. Sejnowski', 'Sejnowski', 'Terrence Sejnowski', 'Terry Sejnowski',
                 "Terry Sejnowski's"]
        index = names(*forms, '271f Sejnowski')
        for query in [*forms, 't.j. sejnowski', 'T J Sejnowski', ' SEJNOWSKI ']:
            with self.subTest(query=query):
                result = index.resolve(query)
                self.assertEqual(result.candidates, ('Terrence Joseph Sejnowski',))
                self.assertCountEqual(result.aliases, forms)

    def test_ambiguous_initials_never_expand_to_an_unrelated_person(self):
        index = names('Smith', 'J. Smith', 'Jane Smith', 'John Smith', 'A. Smith')
        for query in ['Smith', 'J Smith']:
            result = index.resolve(query)
            self.assertEqual(result.status, 'ambiguous')
            self.assertEqual(result.aliases, ())
            self.assertIn('Jane Smith', result.candidates)
            self.assertIn('John Smith', result.candidates)
        self.assertEqual(index.resolve('Jane Smith').aliases, ('Jane Smith',))
        self.assertEqual(index.resolve('A. Smith').aliases, ('A. Smith',))

    def test_middle_initial_does_not_join_conflicting_expansions(self):
        index = names('Alex Gray', 'Alex J. Gray', 'Alex James Gray', 'Alex Jane Gray')
        self.assertEqual(index.resolve('Alex Gray').status, 'ambiguous')
        self.assertEqual(index.resolve('A.J. Gray').status, 'ambiguous')
        self.assertEqual(index.resolve('Alex Jane Gray').aliases, ('Alex Jane Gray',))

    def test_nicknames_require_same_book_and_unambiguous_expansion(self):
        separate = PersonNames([('Geoff Hinton', 'a', 1), ('Geoffrey Hinton', 'b', 2)])
        self.assertEqual(separate.resolve('Hinton').status, 'ambiguous')
        self.assertEqual(names('Geoff Hinton', 'Geoffrey Hinton').resolve('Hinton').status, 'match')
        self.assertEqual(names('Terry Hall', 'Terence Hall', 'Terrence Hall').resolve('Hall').status, 'ambiguous')

    def test_spelling_is_a_suggestion_only(self):
        index = names('Terrence Sejnowski')
        for typo in ['Sejnowsky', 'Sejnoswki', 'Sejnowsk', 'Sejnnowski']:
            result = index.resolve(typo)
            self.assertEqual(result.status, 'suggestion')
            self.assertEqual(result.suggestions, ('Sejnowski',))
            self.assertFalse(result.candidates or result.aliases)
        self.assertEqual(index.resolve('Terrence Sejnowsky').suggestions, ('Terrence Sejnowski',))
        self.assertEqual(index.resolve('Thomas Sejnowsky').status, 'unknown')
        self.assertFalse(one_edit('Sejnowski', 'Sejnowski'))
        self.assertFalse(one_edit('Sejnowski', 'Sejnosky'))

    def test_multiple_suggestions_and_exact_precedence(self):
        index = names('Anne Baker', 'Ben Bader')
        self.assertEqual(index.resolve('Baler').suggestions, ('Bader', 'Baker'))
        self.assertEqual(index.resolve('Baker').candidates, ('Anne Baker',))
        self.assertFalse(index.resolve('Baker').suggestions)

    def test_noisy_spans_and_non_names(self):
        index = names('Was Einstein', '389 Einstein', 'Albert Einstein', 'Summarize Turing’s')
        self.assertEqual(index.resolve('Einstein').candidates, ('Albert Einstein',))
        for query in ['speaking', 'responsible', 'Turing', '', 'Who is Einstein?', '389 Einstein']:
            self.assertEqual(index.resolve(query).status, 'unknown')

    def test_unicode(self):
        index = names('René Descartes', 'Jean-Paul Sartre', 'Mary O’Neill')
        self.assertEqual(index.resolve('Rene\u0301 Descartes').status, 'match')
        self.assertEqual(index.resolve('J. Sartre').status, 'match')
        self.assertEqual(index.resolve("O'Neill").status, 'match')
