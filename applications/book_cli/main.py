"""Local book chat with source retrieval: python -m applications.book_cli.main."""
import argparse
from tokipona_torch import __version__
from collections import Counter
import json
import math
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlparse

from tokipona_torch.book_catalog import DEFAULT_MODEL, FINAL_ADAPTER, greeting, is_hello
from tokipona_torch.book_text import words

from tokipona_torch.paths import ROOT, LEGACY_ADAPTER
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


def ollama_answer(host,model,messages,max_new_tokens,threads):
    parsed=urlparse(host)
    if parsed.scheme!='http' or parsed.hostname not in ('localhost','127.0.0.1','::1'):
        raise ValueError('Use a local Ollama HTTP endpoint')
    body=dict(model=model,messages=messages,stream=False,keep_alive='5m',
              options=dict(temperature=0,num_predict=max_new_tokens,num_ctx=4096,num_gpu=0,num_thread=threads,seed=42))
    request=Request(host.rstrip('/')+'/api/chat',data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
    with urlopen(request,timeout=300) as response: result=json.load(response)
    if result.get('error'): raise RuntimeError(result['error'])
    return result['message']['content']


def main():
    import sys
    if hasattr(sys.stdout,'reconfigure'): sys.stdout.reconfigure(encoding='utf8')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--version', action='version', version=f'Tokipona {__version__}')
    parser.add_argument('--backend',choices=('torch','ollama'),default='torch')
    parser.add_argument('--question',help='One question, then exit; omit for the interactive prompt')
    parser.add_argument('--adapter',type=Path)
    scope=parser.add_mutually_exclusive_group()
    scope.add_argument('--source',type=Path,help='Use the original interview-only JSONL reader')
    scope.add_argument('--book',default='',help='Limit full-text search to one catalog key')
    parser.add_argument('--model',default=DEFAULT_MODEL)
    parser.add_argument('--host',default='http://localhost:11434')
    parser.add_argument('--max-new-tokens',type=int,default=256)
    parser.add_argument('--threads',type=int,default=4)
    args=parser.parse_args()
    if min(args.max_new_tokens,args.threads)<1: parser.error('Token limit and threads must be positive')
    default_source=ROOT/'data/book_assistant_v1/sources/train.passages.jsonl'
    qa_source=ROOT/'data/book_assistant_v1/full_v1/train.jsonl'
    if args.source:
        index=BookIndex(args.source,qa_source if args.source.resolve()==default_source.resolve() and qa_source.exists() else None)
    else:
        from tokipona_torch.book_index import FullBookIndex
        from tokipona_torch.book_engine import source_attribution
        index=FullBookIndex()
        if args.book and args.book not in index.books:
            parser.error('Choose a book from: '+', '.join(sorted(index.books)))
    if args.backend=='torch':
        import os
        os.environ['HF_HUB_OFFLINE']='1'
        import torch
        from tokipona_torch.model import load_adapter
        from tokipona_torch.pilot import generate_answer
        torch.set_num_threads(args.threads)
        adapter=args.adapter or (LEGACY_ADAPTER if args.source else FINAL_ADAPTER)
        model,tokenizer=load_adapter(adapter,str(ROOT/'models/SmolLM2-360M-Instruct'),'cpu')
        model.eval()
    if not args.question:
        print('Living by the Code' if args.source else f'{len(index.books)} books available', '- local book chat. Enter /exit to finish.')
    while True:
        try: question=args.question or input('\nYou: ').strip()
        except (EOFError,KeyboardInterrupt): break
        if question.lower() in ('/exit','/quit'): break
        if not question: continue
        if not args.source and is_hello(question):
            print(greeting(index.books.values()))
            if args.question: break
            continue
        sources=index.search(question,k=1) if args.source else index.search(question,book=args.book,k=1)
        if not sources:
            print('No matching passage was found in the available book sources.')
        else:
            if args.source:
                for row in sources:
                    pages=sorted({s['pdf_page'] for s in row['source_spans']})
                    print(f'Source: {row["contributor"]}, PDF pages {pages}')
                messages=prompt(question,sources)
            else:
                source=sources[0]
                citation=source_attribution(source)
                print(citation)
                messages=[dict(role='system',content='Answer from the supplied passage. If it lacks the answer, say so.'),
                          dict(role='user',content=f"{citation}\n{source['excerpt']}\n\nQuestion: {question}")]
            if args.backend=='torch': answer=generate_answer(model,tokenizer,messages,args.max_new_tokens)
            else: answer=ollama_answer(args.host,args.model,messages,args.max_new_tokens,args.threads)
            print('\nAssistant: '+answer)
        if args.question: break


if __name__=='__main__': main()
