"""Recognize indexed personal names in questions without loading a language model."""
from dataclasses import dataclass
from functools import lru_cache
import re
import sqlite3

from .book_text import STOP
from .person_names import PersonNames, Resolution, parts


@dataclass(frozen=True)
class PersonQuery:
    span: str
    result: Resolution
    identity: bool
    required: bool

    def pattern(self):
        names = set(self.result.aliases)
        names.add(self.span)
        alternatives = [re.escape(name).replace(r'\ ', r'\s+') for name in sorted(names, key=len, reverse=True)]
        return re.compile(r'(?<![\w-])(?:' + '|'.join(alternatives) + r')(?![\w-])', re.I)


class CollectionPeople:
    """Keep a bounded set of book-specific dictionaries, never shared across collections."""

    def __init__(self, path, digest):
        self.path, self.digest = path, digest
        self.all_names = self._load('')
        self.scoped = lru_cache(maxsize=3)(self._load)

    def _load(self, book):
        try:
            return PersonNames.load(self.path, self.digest, book)
        except (OSError, sqlite3.Error, ValueError) as exc:
            print(f'Entity index unavailable, using standard search: {exc}', flush=True)
            return None

    def find(self, question, book, has_word):
        if self.all_names is None:
            return None, None
        names = self.scoped(book) if book else self.all_names
        if names is None:
            return None, None
        return detect(names, question, has_word)


# Match capitalized sequences and initials, without swallowing sentence punctuation.
TOKEN = re.compile(r"(?:[^\W\d_]\.)+|[^\W\d_]+(?:['\u2019-][^\W\d_]+)*")
PERSON_PREFIX = re.compile(r'\b(?:did|does|has|by|according to)\s+$', re.I)


def detect(names, question, has_word):
    """Return a search hint or an explicit clarification, never an automatic correction."""
    # The question form signals intent only. A person must still be resolved
    # from the selected collection before it can affect ranking or validation.
    identity = re.fullmatch(r'\s*who\s+(?:is|was)\s+(.+?)\s*[?.!]*\s*', question, re.I)
    subject_key = parts(identity[1]) if identity else ()
    indexed_subject = bool(subject_key and subject_key[-1] in names.families)
    tokens = list(TOKEN.finditer(question))
    found = []
    for i, token in enumerate(tokens):
        word = token.group()
        if word.casefold() in STOP or (word.isupper() and not indexed_subject) or len(word) < 2:
            continue
        # Prefer the longest supported form. Do not silently drop a conflicting given name.
        first = i
        while first and i - first < 3:
            prev = tokens[first-1]
            if not question[prev.end():tokens[first].start()].isspace():
                break
            if not prev.group()[0].isupper() or prev.group().casefold() in STOP:
                break
            first -= 1
        start, end = tokens[first].start(), token.end()
        if indexed_subject:
            if end != identity.end(1):
                continue
            start = identity.start(1)
        span = question[start:end]
        direct = bool(identity and identity[1] == span)
        subject = direct or bool(PERSON_PREFIX.search(question[:start]))
        if not subject and not word[0].isupper():
            continue
        if i+1 < len(tokens) and tokens[i+1].group()[0].isupper() and question[end:tokens[i+1].start()].isspace():
            continue
        key = parts(span)
        if not key:
            continue
        # A bare spaCy tag can be a programming language, acronym or stray word.
        # Require evidence of an expanded personal name before using a surname.
        if key[-1] in names.families:
            family = names.families[key[-1]]
            if not any(len(k) > 1 for k in family):
                continue
        elif not subject or has_word(key[-1]) or (not direct and not word[0].isupper()):
            continue
        result = names.resolve(span)
        if result.status == 'unknown' or (not subject and result.status != 'match'):
            continue
        if result.status == 'match' and not direct:
            # Outside direct questions require corroborating name variants, not
            # different labels or possessive spellings of a single technical term.
            variants = {parts(alias) for alias in result.aliases}
            if not any(len(k) > 1 for k in variants):
                continue
            if len(variants) < 2 and (not subject or len(key) > 1 and len(family) > 1):
                continue
        if result.status == 'ambiguous' and not direct:
            if not any(len(k) > 1 and len(k[0]) == 1 for k in names.families[key[-1]]):
                continue
        found.append((start, end, PersonQuery(span, result, direct, subject)))
        if len(found) > 1:
            # Do not constrain comparisons to just one participant.
            return None, None
    if not found:
        return None, None
    start, end, person = found[0]
    result = person.result
    if result.status == 'match':
        return person, None
    if result.status == 'ambiguous':
        choices = [s for s in result.candidates if names.resolve(s).status == 'match']
        prompt = f'Several people may match "{person.span}". Please specify the full name.'
    else:
        choices = [s for s in result.suggestions if any(len(k) > 1 for k in names.families[parts(s)[-1]])]
        if not choices:
            return None, None
        prompt = f'No exact match for "{person.span}". Did you mean ' + ' or '.join(choices[:5]) + '?'
    questions = [question[:start] + s + question[end:] for s in choices[:5]]
    clarification = dict(status='clarification', answer=prompt, suggested_questions=questions)
    if len(questions) == 1:
        clarification['suggested_question'] = questions[0]
    return None, clarification
