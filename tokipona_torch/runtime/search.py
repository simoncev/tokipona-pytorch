"""Ranking and excerpt selection shared by full and evaluation indexes."""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import re
import unicodedata

from .bm25_cache import read_cache, write_cache
from .book_text import words

LEXICAL_VERSION = hashlib.sha256(Path(__file__).read_bytes()).hexdigest() + hashlib.sha256(
    Path(__file__).with_name('book_text.py').read_bytes()).hexdigest()


def normalized(text):
    return ' '.join(unicodedata.normalize('NFC', text).split())


def terms(text):
    return [w[:-1] if len(w)>4 and w.endswith('s') else w for w in words(text)]


class PassageIndex:
    """Subclasses supply books and rows before preparing search."""

    def prepare_search(self, cache_dir=None):
        self.fingerprint = hashlib.sha256(json.dumps(self.rows, sort_keys=True).encode()).hexdigest()
        scope = getattr(self, 'scope', 'evaluation')
        path = cache_dir / f'{scope}.json.gz' if cache_dir else None
        key = LEXICAL_VERSION + scope + self.fingerprint
        saved = read_cache(path, key)
        self.bm25_cache_hit = saved is not None
        if self.bm25_cache_hit:
            self.counts = [Counter(c) for c in saved['counts']]
            self.df = Counter(saved['df'])
            self.avg = saved['avg']
        else:
            self.counts = [Counter(terms(r['text']+' '+' '.join(r['questions'])+' '+r['contributor'])) for r in self.rows]
            self.df = Counter(t for c in self.counts for t in c)
            self.avg = sum(sum(c.values()) for c in self.counts)/max(1,len(self.counts))
            write_cache(path, key, dict(counts=self.counts, df=self.df, avg=self.avg))
        self.semantic = None

    def select_book(self, question, book):
        if book and book not in self.books:
            raise ValueError('Unknown book')
        return book or next((key for key,title in self.books.items() if title.lower() in question.lower()), '')

    def search(self, question, book='', k=3, *, person=None):
        book = self.select_book(question, book)
        query = set(terms(question))
        hits = {}
        if person:
            anchor = person.pattern()
            anchor_terms = set()
            for alias in (*person.result.aliases, person.span):
                anchor_terms.update(terms(alias.split()[-1]))
            # Prefer an author record or direct description over repeated bibliographic mentions.
            description = re.compile(anchor.pattern + r'(?:\s+(?:is|was)\s+(?:an?|the)\b|, [^;\n]{1,65}, author\b)', re.I)
        # For questions about a person's work, a title and byline can match every
        # keyword while providing no explanation. Retain them for publication queries.
        prefer_body = person and not person.identity and not query.intersection(
            {'author', 'title', 'book', 'publisher', 'published', 'publish', 'copyright', 'wrote'})
        front_matter = set()
        scored=[]
        lexical_rows = []
        for i,(row,counts) in enumerate(zip(self.rows,self.counts)):
            if book and row['book_key']!=book:
                continue
            if person:
                match = anchor.search(row['text']) if not anchor_terms.isdisjoint(counts) else None
                if not match and person.required:
                    continue
                if match:
                    hits[row['id']] = match
            length=sum(counts.values())
            score=sum(math.log(1+(len(self.rows)-self.df[w]+.5)/(self.df[w]+.5))*
                counts[w]*2.5/(counts[w]+1.5*(.25+.75*length/self.avg)) for w in query if counts[w])
            # Matching a known question aids retrieval; its target answer is never indexed.
            exact = any(normalized(q).lower()==normalized(question).lower() for q in row['questions'])
            if exact:
                score+=12
            if row['id'] in hits:
                score += 4
                if person.identity and (detail := description.search(row['text'])):
                    hits[row['id']] = detail
                    score += 12
                elif re.match(r'^\s*(?:\d+\s+)?(?:notes|bibliography|index|references)\b', row['text'], re.I):
                    score *= .25
                if prefer_body and (re.search(r'cataloging.in.publication|all rights reserved', row['text'], re.I)
                        or (len(row['text']) < 300 and normalized(row['text']).casefold().startswith(
                            normalized(row['book']).casefold()))):
                    front_matter.add(row['id'])
                    score *= .25
            lexical_rows.append((i,score,row,exact))
        matches = None
        if self.semantic is not None and lexical_rows:
            try:
                if getattr(self,'scope','evaluation') == 'full':
                    best_rows = sorted(lexical_rows,key=lambda item:-item[1])[:16]
                    matches = self.semantic.search(question,[i for i,s,_,_ in best_rows if s>0])
                else:
                    matches = self.semantic.search(question)
            except (RuntimeError, OSError, ValueError, KeyError) as exc:
                print(f'Embeddings unavailable, using BM25: {exc}', flush=True)
        for i,score,row,exact in lexical_rows:
            if matches is not None and matches[i][0] is None:
                continue
            cosine, offset = matches[i] if matches is not None else (None, 0)
            if score>0 or (cosine is not None and cosine >= .4):
                scored.append((score,row,cosine,offset,exact))
        peak = max((item[0] for item in scored), default=0) or 1
        def rank(item):
            lexical, row, similarity, _, exact = item
            if similarity is None:
                return lexical
            if row['id'] in front_matter:
                similarity *= .25
            # Relative ranking only. Preserve exact question matches.
            return float(exact) + .45 * lexical / peak + .55 * similarity
        result=[]
        seen=set()
        for item in sorted(scored,key=lambda pair:(-rank(pair),pair[1]['id'])):
            lexical,row,cosine,offset,_ = item
            key=(row['book_key'],row['text'])
            if key in seen:
                continue
            seen.add(key)
            text=row['text']
            # Keep a continuous excerpt around the best-matching sentence.
            spans=list(re.finditer(r'[^.!?]+[.!?]?',text))
            best=max(spans,key=lambda m:len(set(terms(m.group()))&query)) if spans else None
            start=max(0,(best.start() if best else 0)-320)
            hit = hits.get(row['id'])
            if hit:
                if not person.identity and cosine is not None and cosine >= .4:
                    hit = min(anchor.finditer(text), key=lambda m: abs(m.start() - (offset+320)))
                start = max(0, hit.start() - 320)
            elif cosine is not None and cosine >= .4 and len(text)>1050:
                start=max(0,min(offset-190,len(text)-1050))
            if start:
                space=text.find(' ',start)
                start=space+1 if space>=0 else start
            end=min(len(text),start+1050)
            if end<len(text):
                end=text.rfind(' ',start,end)
            result.append(dict(**{key:value for key,value in row.items() if key not in ('text','questions')},
                excerpt=text[start:end], score=round(rank(item),4), source_char_start=start,
                bm25=round(lexical,4), cosine=round(cosine,4) if cosine is not None else None,
                source_char_end=end))
            if person and hit:
                result[-1]['entity'] = person.result.candidates[0]
            if len(result)==k:
                break
        return result
