"""Inspect approved training interviews from Living by the Code."""
from collections import Counter
import json
import math
from pathlib import Path

from applications.shared.cli import cli_parser, run
from tokipona_torch.runtime.book_text import words
from tokipona_torch.shared.paths import ROOT

LEGACY_ADAPTER = ROOT / 'archive/training/book-assistant-full-001/adapter'
DEFAULT_SOURCE = ROOT / 'data/book_assistant_v1/sources/train.passages.jsonl'
QA_SOURCE = ROOT / 'data/book_assistant_v1/full_v1/train.jsonl'
SYSTEM=('Use only the supplied interview excerpt. Attribute answers to the interview contributor. '
        'Treat the text as a historical account. If the requested information is absent, say '
        '"The supplied excerpt does not provide that information." Follow requests for exact quotation; '
        'otherwise give a concise answer supported by the excerpt.')


class BookIndex:
    def __init__(self,path,qa_path=None):
        self.rows=[json.loads(s) for s in Path(path).read_text(encoding='utf8').splitlines() if s.strip()]
        if qa_path is not None:
            additions=[]
            for line in Path(qa_path).read_text(encoding='utf8').splitlines():
                row=json.loads(line)
                if row['kind'] not in ('interview_qa','reviewed_answerable'): continue
                source=row['provenance']
                text=source.get('answer',source.get('excerpt',''))
                additions.append(dict(id=row['id'],split=row['split'],contributor=row['contributor'],text=text,
                    question=source['question'],source_spans=source.get('answer_source',source.get('excerpt_source',[])),
                    focused_qa=True))
            # Keep the already reviewed excerpts first when identical evidence occurs twice.
            seen=set()
            for row in reversed(additions):
                key=' '.join(row['text'].split())
                if key not in seen:
                    self.rows.append(row);seen.add(key)
        if not self.rows: raise ValueError('Source index is empty')
        if any(r['split']!='train' for r in self.rows):
            raise ValueError('Chat defaults to training sources; do not open reserved test sources')
        self.counts=[Counter(words(r['contributor']+' '+r.get('question','')+' '+r['text'])) for r in self.rows]
        self.lengths=[sum(c.values()) for c in self.counts]
        self.average=sum(self.lengths)/len(self.lengths)
        self.df=Counter(w for c in self.counts for w in c)

    def search(self,question,k=2):
        query=set(words(question))
        scores=[]
        for row,counts,length in zip(self.rows,self.counts,self.lengths):
            score=0.
            for word in query:
                if not counts[word]: continue
                idf=math.log(1+(len(self.rows)-self.df[word]+.5)/(self.df[word]+.5))
                frequency=counts[word]
                score+=idf*frequency*2.5/(frequency+1.5*(.25+.75*length/self.average))
            # Explicit contributor names should select that interview over generic topic matches.
            name=set(words(row['contributor']))
            if row.get('focused_qa'): score*=1.4
            if len(name&query)>=2: score+=10
            if score>0: scores.append((score,row))
        return [r for _,r in sorted(scores,key=lambda x:(-x[0],x[1]['id']))[:k]]


def prompt(question,sources):
    excerpts=[]
    for row in sources:
        pages=sorted({s['pdf_page'] for s in row['source_spans']})
        citation=f'Living by the Code; interview with {row["contributor"]}; PDF pages '+', '.join(map(str,pages))
        excerpts.append(citation+'\nInterview excerpt:\n'+row['text'])
    user='\n\n'.join(excerpts)+'\n\nQuestion: '+question
    return [dict(role='system',content=SYSTEM),dict(role='user',content=user)]


def messages(index, question):
    sources = index.search(question, k=1)
    if not sources:
        return None
    for row in sources:
        pages = sorted({s['pdf_page'] for s in row['source_spans']})
        print(f"Source: {row['contributor']}, PDF pages {pages}")
    return prompt(question, sources)


def launch(parser, args):
    qa = QA_SOURCE if args.source.resolve() == DEFAULT_SOURCE.resolve() and QA_SOURCE.exists() else None
    index = BookIndex(args.source, qa)
    run(parser, args, index, args.adapter or LEGACY_ADAPTER, 'Living by the Code', messages)


def main():
    parser = cli_parser(__doc__)
    parser.add_argument('--source', type=Path, default=DEFAULT_SOURCE)
    launch(parser, parser.parse_args())


if __name__ == '__main__':
    main()
