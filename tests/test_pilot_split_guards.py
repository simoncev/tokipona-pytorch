"""Ensure new evaluation approvals cannot accidentally authorize training."""
import unittest
from tokipona_torch.training.pilot import validate_split_rows


class SplitGuards(unittest.TestCase):
    def rows(self):
        return ([dict(id='t', split='train', usage='training', group_id='a', approved_for_training=True)],
                [dict(id='v', split='validation', usage='validation_only', group_id='b', approved_for_evaluation=True)])

    def test_accept_evaluation_only_validation(self):
        validate_split_rows(*self.rows())

    def test_reject_validation_as_training(self):
        train, valid = self.rows()
        train[0].pop('approved_for_training')
        train[0]['approved_for_evaluation'] = True
        with self.assertRaises(ValueError):
            validate_split_rows(train, valid)

    def test_reject_leakage_and_conflicting_provenance(self):
        train, valid = self.rows()
        valid[0]['group_id'] = 'a'
        with self.assertRaisesRegex(ValueError, 'overlap'):
            validate_split_rows(train, valid)
        train, valid = self.rows()
        train[0]['source'] = {'group_id': 'different'}
        with self.assertRaisesRegex(ValueError, 'Conflicting'):
            validate_split_rows(train, valid)


if __name__ == '__main__':
    unittest.main()
