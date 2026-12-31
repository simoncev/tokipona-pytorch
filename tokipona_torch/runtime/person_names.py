"""Read-only person-name candidates for a prepared entity index. No NLP dependencies."""
from collections import Counter, defaultdict
from contextlib import closing
from dataclasses import dataclass
import re
import sqlite3
import unicodedata


def normalize(name):
    return ' '.join(unicodedata.normalize('NFC', name).casefold().split())


# Only consider a nickname when both forms were actually tagged in the same book.
NICKNAMES = {'terry': {'terence', 'terrence'}, 'geoff': {'geoffrey'}}
# Common fragments accidentally captured as part of names in prose and headings.
LEADING_WORDS = {'an', 'the', 'who', 'is', 'was', 'were', 'by', 'and', 'common', 'universal',
                 'consult', 'summarize'}
WORD = re.compile(r"[^\W\d_]+(?:['-][^\W\d_]+)*")


def parts(text):
    text = normalize(text).replace('’', "'").removesuffix("'s")
    text = re.sub(r"\b([^\W\d_])\.(?=[^\W\d_])", r"\1 ", text)
    tokens = tuple(t[:-1] if len(t) == 2 and t.endswith('.') else t for t in text.split())
    if not 1 <= len(tokens) <= 4 or len(tokens[-1]) < 2 or not all(map(WORD.fullmatch, tokens)):
        return ()
    if tokens[0] in LEADING_WORDS or any(t.endswith("'s") for t in tokens[:-1]):
        return ()
    return tokens


def one_edit(a, b):
    """Exactly one insertion, deletion, replacement or adjacent transposition."""
    if abs(len(a) - len(b)) > 1 or a == b:
        return False
    if len(a) > len(b):
        a, b = b, a
    i = next((i for i, pair in enumerate(zip(a, b)) if pair[0] != pair[1]), len(a))
    if len(a) < len(b):
        return a[i:] == b[i+1:]
    return a[i+1:] == b[i+1:] or (a[i:i+2] == b[i:i+2][::-1] and a[i+2:] == b[i+2:])


def fits(short, full):
    if short[-1] != full[-1] or len(short) > len(full):
        return False
    return all(x == y or (len(x) == 1 and y.startswith(x))
               for x, y in zip(short[:-1], full[:-1]))


@dataclass(frozen=True)
class Resolution:
    status: str
    candidates: tuple[str, ...] = ()
    aliases: tuple[str, ...] = ()
    suggestions: tuple[str, ...] = ()


class PersonNames:
    """Build once per collection. Keep original surface forms for passage lookup."""

    def __init__(self, records):
        self.forms = defaultdict(Counter)
        self.books = defaultdict(set)
        self.families = defaultdict(set)
        for surface, book, count in records:
            key = parts(surface)
            if not key or not surface[0].isupper():
                continue
            self.forms[key][surface] += count
            self.books[key].add(book)
            self.families[key[-1]].add(key)
        self.targets = {}
        for family in self.families.values():
            self._link(family)

    @classmethod
    def load(cls, path, digest, book=''):
        with closing(sqlite3.connect(path.resolve().as_uri() + '?mode=ro', uri=True)) as db:
            meta = dict(db.execute('SELECT * FROM metadata'))
            if meta.get('manifest') != digest or meta.get('schema') != '1':
                raise ValueError('Index belongs to a different collection or schema')
            if book and not db.execute('SELECT 1 FROM books WHERE book_key=?', (book,)).fetchone():
                raise ValueError('Unknown book')
            return cls(db.execute("""SELECT surface,book_key,count(*) FROM citations
                WHERE label='PERSON' AND (?='' OR book_key=?) GROUP BY surface,book_key""", (book, book)))

    def _link(self, family):
        # Prefer expanded middle initials. Keep conflicting expansions separate.
        full = {k for k in family if len(k) > 1 and len(k[0]) > 1}
        anchors = {k for k in full if not any(
            k != other and fits(k, other) and
            (len(k) == len(other) or len(other[1]) == 1 or
             (k[0], other[1][0], k[-1]) in full)
            for other in full)}
        for key in list(anchors):
            alternatives = NICKNAMES.get(key[0], set())
            matches = {a for a in anchors if a[0] in alternatives and self.books[a] & self.books[key]
                       and fits((a[0], *key[1:]), a)}
            if len(matches) == 1:
                self.targets[key] = matches
                anchors.remove(key)
        for key in family:
            if key in self.targets:
                continue
            if key in anchors:
                self.targets[key] = {key}
                continue
            matches = {a for a in anchors if fits(key, a)}
            self.targets[key] = matches or {key}

    def _display(self, key):
        return self.forms[key].most_common(1)[0][0]

    def _matches(self, query):
        family = self.families.get(query[-1], ())
        matches = set()
        for key in family:
            if fits(query, key):
                matches.update(self.targets[key])
        if len(matches) > 1:
            matches.discard((query[-1],))
        return matches

    def resolve(self, name):
        query = parts(name)
        if not query:
            return Resolution('unknown')
        matches = self._matches(query)
        if matches:
            names = tuple(sorted(self._display(k) for k in matches))
            if len(names) != 1:
                return Resolution('ambiguous', candidates=names)
            # Check each shortened form in its own right. An ambiguous surname
            # must not become a search alias just because a full name is unique.
            aliases = tuple(sorted(surface for key in self.families[query[-1]]
                                   if self._matches(key) == matches for surface in self.forms[key]))
            return Resolution('match', names, aliases)

        # Offer spellings only. Never turn a near match into a selected person.
        if len(query[-1]) < 5 or len(query[-1]) > 64:
            return Resolution('unknown')
        suggestions = set()
        for surname, family in self.families.items():
            if len(surname) >= 5 and one_edit(query[-1], surname):
                corrected = (*query[:-1], surname)
                if self._matches(corrected):
                    example = self._display(min(family)).split()[-1]
                    corrected_text = name.split()[:-1] + [re.sub(r"['’]s$", '', example)]
                    suggestions.add(' '.join(corrected_text))
        if suggestions:
            return Resolution('suggestion', suggestions=tuple(sorted(suggestions)))
        return Resolution('unknown')
