"""Deterministic book-balanced cycling, with stateless per-epoch reconstruction."""
from collections import defaultdict
import random


class BookBalancedSampler:
    def __init__(self, rows, seed=42):
        self.rows = rows
        self.seed = seed
        self.epoch = 0
        self.buckets = defaultdict(list)
        for index, row in enumerate(rows):
            self.buckets[row['book_key']].append(index)
        self.books = sorted(self.buckets)
        if len(self.books) != 8:
            raise ValueError('All eight books are required')

    def __len__(self):
        return len(self.rows)

    def set_epoch(self, epoch):
        self.epoch = int(epoch)

    def quotas(self, epoch):
        base, extra = divmod(len(self), len(self.books))
        return {book: base + int((i-epoch) % len(self.books) < extra)
                for i, book in enumerate(self.books)}

    def indices(self, epoch):
        quotas = self.quotas(epoch)
        starts = {book: sum(self.quotas(e)[book] for e in range(epoch)) for book in self.books}
        selections = {}
        for book_index, book in enumerate(self.books):
            pool = self.buckets[book]
            result, permutations = [], {}
            for position in range(starts[book], starts[book]+quotas[book]):
                cycle, offset = divmod(position, len(pool))
                if cycle not in permutations:
                    permutation = list(pool)
                    random.Random(self.seed+100003*book_index+1000003*cycle).shuffle(permutation)
                    permutations[cycle] = permutation
                result.append(permutations[cycle][offset])
            selections[book] = iter(result)
        slots = [book for book in self.books for _ in range(quotas[book])]
        random.Random(self.seed+7919*epoch).shuffle(slots)
        return [next(selections[book]) for book in slots]

    def __iter__(self):
        return iter(self.indices(self.epoch))
