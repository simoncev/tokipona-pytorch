"""Prepare a separate all-book Q&A corpus. Never starts training or reads sealed tests."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import re
import unicodedata

from scripts.merged_qa_expansion import CARDS

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'data/merged_keyword_qa_v1'
SYSTEM = ('Answer questions accurately and directly. For general concepts, give a precise explanation. '
          'For claims about a book or interview, preserve the named source and contributor and treat personal accounts as historical. '
          'Do not invent facts, quotations, dates or attributions. State uncertainty when the evidence is insufficient.')
SPECS = {
    'living': ('Living by the Code', 'keyword_sft_v3', None),
    'second': ('The Second Age of Computer Science: From ALGOL Genes to Neural Nets', 'second_age_sft_v4', 'second_age_v1'),
    'design': ('Design and Analysis of Algorithms: A Contemporary Perspective', 'algorithms_sft_v5', 'algorithms_v1'),
    'age': ('The Age of Algorithms', 'age_algorithms_sft_v6', 'age_algorithms_v1'),
    'compute': ('What Can Be Computed?', 'computability_sft_v7', 'computability_v1'),
    'math': ('Algorithmic Mathematics', 'algorithmic_math_sft_v8', 'new_book_v8'),
    'thinking': ('Essentials of Mathematical Thinking', 'math_thinking_sft_v9', 'math_thinking_v1'),
    'os': ('Operating Systems: From 0 to 1', 'operating_system_sft_v10', 'operating_system_v1'),
}
KEYWORDS = {'WHAT','WHY','HOW','WHEN','WHERE','WHICH','WHO'}
CONTEXTUAL = re.compile(r'\b(books?|authors?|chapters?|examples?|shown|stated|described|discussed|accounts?|discussion|prologue|table|figure|this|that|these|those|their|his|her|its|them|above|below|here|there|current|given|specified|our|procedure|computation|the narrator|the text)\b|\bthe (argument|analysis|proof|model|case|algorithm|program|story|game|system|claim|construction)\b', re.I)
# Narrow concept families link obvious shared material across books. These rules
# are conservative grouping aids, not an assertion of complete semantic equivalence.
TOPICS = {
    'injectivity': r'\binjectiv|one.to.one|distinct (inputs|outputs)|different (inputs|outputs)',
    'induction': r'\binducti|base case',
    'euclid-gcd': r'\bgcd\b|greatest common divisor|euclid|extended.*divisor',
    'sieve-primes': r'eratosthenes|\bsieve\b',
    'topological-order': r'topological|acyclic digraph|directed acyclic',
    'shortest-paths': r'dijkstra|bellman|shortest.path',
    'spanning-trees': r'spanning.tree|\bkruskal|\bprim.s',
    'binary-search': r'binary.search',
    'sorting': r'\bsort|quicksort|quick.sort|merge.sort',
    'dynamic-programming': r'dynamic.programming|memoiz|overlapping.subproblem',
    'halting': r'\bhalt|\bdiagonal|uncomputab|undecidab',
    'formal-computation': r'turing.machine|church.turing|formal.*algorithm|define.*algorithm.*formal',
    'complexity-classes': r'\bnp\b|np.complete|\btractab|polynomial.time|exponential.time',
    'probability-expectation': r'\bexpectation|indicator.variable|markov|chernoff|\bvariance',
    'sampling': r'\bsampl|\bcdf\b|cumulative.probabil|random variate',
    'birthday': r'birthday',
    'monty': r'monty|goat.door',
    'voting': r'\bborda|condorcet|\bvoting',
    'hanoi': r'\bhanoi',
    'graph-connectivity': r'\bconnectivity|strongly.connected|weakly.connected|connected.component',
    'rsa': r'\brsa\b|public.key|private.key',
    'floating-point': r'rounding|floating.point|\bdouble\b|exact.*fraction',
    'boolean-logic': r'\bnand|\bnor\b|boolean|logic.gate',
    'elf': r'\belf\b|readelf|program.header|section.header|pt_load|section.flags',
    'debugger': r'\bgdb\b|breakpoint|\bdebugger|int 3',
    'booting': r'bootloader|\bbios\b|boot.sector|kernel.*load|load.*kernel',
    'abstraction': r'\babstraction|mechanic|traffic.officer',
}


def norm(text):
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFKC', text).replace('\u2019', "'").replace('\u00ad','')).strip().casefold()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(value.encode('utf-8')).hexdigest()


def read(path):
    return [json.loads(s) for s in Path(path).read_text(encoding='utf-8-sig').splitlines() if s.strip()]


def bare(question):
    return re.sub(r'^In .*?: (?=(?:What|Why|How|When|Where|Which|Who)\b)', '', question, count=1)


class Union:
    def __init__(self, size):
        self.parents = list(range(size))

    def find(self, value):
        while self.parents[value] != value:
            self.parents[value] = self.parents[self.parents[value]]
            value = self.parents[value]
        return value

    def join(self, a, b):
        a,b = self.find(a), self.find(b)
        self.parents[max(a,b)] = min(a,b)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    parser.add_argument('--audit-tokenizer', action='store_true')
    parser.add_argument('--audit-groups', action='store_true')
    parser.add_argument('--refine-untrained-draft', action='store_true', help='Replace this task\'s prepared draft before any training; never use for a dataset consumed by training')
    args = parser.parse_args()
    if args.refine_untrained_draft:
        previous=json.loads((OUT/'manifest.json').read_text(encoding='utf-8'))
        if previous.get('training_started') is not False or previous.get('status')!='prepared_experimental':
            raise ValueError('Only an untrained experimental draft can be refined')
    os.chdir(ROOT)
    for key in ('HF_HUB_OFFLINE','TRANSFORMERS_OFFLINE','HF_HUB_DISABLE_TELEMETRY','DO_NOT_TRACK',
                'VSCMD_SKIP_SENDTELEMETRY','DOTNET_CLI_TELEMETRY_OPTOUT'):
        os.environ[key]='1'
    inputs = [Path(__file__), ROOT/'scripts/merged_qa_expansion.py']
    candidates, excluded, evidence = [], [], {}
    page_maps = {}
    legacy_wording = []
    def load(path):
        path = ROOT/path
        inputs.append(path)
        return read(path)
    def cite(key, provenance):
        identity = key+'-'+digest(json.dumps(provenance,sort_keys=True,ensure_ascii=False))[:18]
        evidence.setdefault(identity,dict(evidence_id=identity,book_key=key,**provenance))
        return identity
    def add_candidate(key, origin, q, a, concept, p, legacy=False, kind='inherited_qa', new=False):
        q, a = q.strip(), a.strip()
        reason = None
        if not q or not a: reason='empty_question_or_answer'
        elif '\ufffd' in q+a: reason='damaged_encoding_in_supervised_text'
        elif q.count('?') > 2: reason='compound_question_needs_rewrite'
        elif len(a.split()) > 150: reason='long_target_requires_concise_semantic_review'
        elif bare(q).split()[0].upper() not in KEYWORDS: reason='not_a_natural_keyword_question'
        text = p.get('source_text',p.get('text',''))
        anchor = p.get('evidence_anchor',p.get('supporting_substring',''))
        if not text or not anchor or norm(anchor) not in norm(text):
            reason='missing_or_mismatched_source_evidence'
        if reason:
            excluded.append(dict(book_key=key,origin=origin,reason=reason,question=q,answer=a))
            return
        if key=='living':
            name=p['contributor']
            if norm(name) not in norm(a):
                a=f'{name} says in the interview: '+a
        ev=cite(key,p)
        candidates.append(dict(book_key=key,origin=origin,question=q,answer=a,source_concept=concept,
            evidence_ids=[ev],legacy=legacy,kind=kind,newly_authored=new,contributor=p.get('contributor'),
            source_page=p.get('pdf_page'),topic_tags=[]))
    for key,(title,folder,source) in SPECS.items():
        data=ROOT/'data'/folder
        manifest=json.loads((data/'manifest.json').read_text(encoding='utf-8-sig'))
        inputs.append(data/'manifest.json')
        if source:
            sourcepath=ROOT/'data'/source/'source'
            sm=json.loads((sourcepath/'manifest.json').read_text(encoding='utf-8-sig'))
            inputs += [sourcepath/'manifest.json',sourcepath/'pages.jsonl']
            assert sha(sourcepath/'pages.jsonl') == sm['pages_sha256']
            pdf=ROOT/sm['source_file']
            inputs.append(pdf)
            assert sha(pdf)==sm['source_sha256']
            page_maps[key]={p['pdf_page']:p for p in read(sourcepath/'pages.jsonl')}
        train=load(data/'train.jsonl')
        assert sha(data/'train.jsonl')==manifest['output_sha256']['train.jsonl']
        # Read development material only. No original test.passages or final test.
        legacy_name='validation_unseen_interviews.jsonl' if key=='living' else 'validation_new_facts.jsonl'
        if key in ('second','design','age'):
            legacy_name='validation_new_facts.jsonl'
        if not (data/legacy_name).exists():
            legacy_name='validation_unseen.jsonl'
        legacy=load(data/legacy_name)
        assert sha(data/legacy_name)==manifest['output_sha256'][legacy_name]
        for r in train+legacy:
            p=dict(r['provenance'])
            if source:
                sourcepage=page_maps[key][p['pdf_page']]
                assert digest(sourcepage['text'])==p['page_text_sha256']
                assert sourcepage['text']==p['source_text']
            # The long original unseen interview answers are retained separately,
            # not rewritten into new training facts.
            if key=='living' and r in legacy:
                legacy_wording.append(dict(book_key=key,original=r,note='Original interview-disjoint development; never training.'))
                continue
            concept=r.get('fact_id', r.get('seed_id',r['id']))
            add_candidate(key,r['id'],r['messages'][1]['content'],r['messages'][-1]['content'],concept,p,r in legacy)
        parapath=data/'validation_paraphrases.jsonl'
        if parapath.exists():
            assert sha(parapath)==manifest['output_sha256'][parapath.name]
            for r in load(parapath):
                legacy_wording.append(dict(book_key=key,original=r,note='Original withheld wording; never promoted to training.'))
    passages=load(Path('data/book_assistant_v1/sources/train.passages.jsonl'))
    living_sources={p['id']:p for p in passages}
    source_lock=ROOT/'data/book_assistant_v1/sources/source_manifest.json'
    inputs.append(source_lock)
    groups=json.loads(source_lock.read_text(encoding='utf-8'))['groups']
    for p in passages:
        assert digest(p['text'])==p['text_sha256'] and groups[p['group_id']]=='train'
    # Inventory the automatically extracted original interview Q&A rather than
    # blindly multiplying its five contextual wrappers into the merged train file.
    natural=load(Path('data/knowledge_sft_v2/train.jsonl'))
    seen_natural=set()
    for r in natural:
        if r.get('method')=='automatically_screened_interview_qa' and r['seed_id'] not in seen_natural:
            seen_natural.add(r['seed_id'])
            excluded.append(dict(book_key='living',origin=r['id'],reason='raw_interview_target_requires_concise_attributed_rewrite',
                                 question=r['provenance']['question'],source_id=r['source_id']))
    for card in CARDS:
        key=card['book']
        if key=='living':
            p=dict(living_sources[card['page']])
            p['supporting_substring']=card['anchor']
            concept=p['group_id']
        else:
            p=dict(page_maps[key][card['page']])
            p.update(book=SPECS[key][0],pdf_page=card['page'],source_text=p.pop('text'),
                     evidence_anchor=card['anchor'],source_issue=card['source_issue'])
            concept='expanded-'+key+'-'+card['key']
        assert norm(card['anchor']) in norm(p.get('text',p.get('source_text',''))),card['key']
        for i,q in enumerate(card['questions']):
            add_candidate(key,'expanded-'+card['key']+f'-q{i}',f'In {SPECS[key][0]}: '+q,
                          card['answer'],concept,p,kind=card['kind'],new=True)
    # Union before adding title-free variants: the split belongs to the concept
    # family, never to a question wording. Whole interviews and source pages stay
    # together, as do listed cross-book topics and identical substantive answers.
    union=Union(len(candidates))
    index={}
    for i,r in enumerate(candidates):
        q=norm(bare(r['question']))
        tags=[('concept',r['book_key'],r['source_concept'])]
        if r['book_key']=='living':
            tags.append(('interview',r['contributor']))
        else:
            tags.append(('page',r['book_key'],r['source_page']))
            r['topic_tags']=[topic for topic,pattern in TOPICS.items() if re.search(pattern,q,re.I)]
            tags += [('topic',tag) for tag in r['topic_tags']]
        # Link identical questions even if independently sourced answers differ.
        tags.append(('question',q))
        if len(r['answer'].split())>=7:
            tags.append(('answer',norm(r['answer'])))
        for tag in tags:
            if tag in index: union.join(i,index[tag])
            else: index[tag]=i
    components=defaultdict(list)
    for i,r in enumerate(candidates): components[union.find(i)].append(r)
    if args.audit_groups:
        for members in components.values():
            if not any(r['legacy'] for r in members):
                print(json.dumps(dict(books=dict(Counter(r['book_key'] for r in members)),
                    keys=sorted({r['source_concept'] for r in members})[:5],
                    topics=sorted({t for r in members for t in r['topic_tags']}))))
    # Ensure every book has fresh-base development and test coverage. Move only
    # entire training families; never borrow from legacy-protected families.
    family_plan=[]
    for members in components.values():
        signature='|'.join(sorted(set(r['book_key']+':'+r['source_concept'] for r in members)))
        bucket=int(digest('merged-keyword-v1:'+signature)[:8],16)%100
        split='legacy_validation' if any(r['legacy'] for r in members) else ('test' if bucket<10 else 'validation' if bucket<20 else 'train')
        family_plan.append(dict(members=members,signature=signature,split=split,books={r['book_key'] for r in members}))
    for key in SPECS:
        for split in ('validation','test'):
            while sum(key in f['books'] and f['split']==split for f in family_plan)<3:
                eligible=[f for f in family_plan if key in f['books'] and f['split']=='train'
                    and all(sum(b in other['books'] and other['split']=='train' for other in family_plan)>1 for b in f['books'])]
                if not eligible: raise ValueError('Cannot reserve a whole family for '+key+'/'+split)
                selected=min(eligible,key=lambda f:(len(f['members']),digest(f['signature'])))
                selected['split']=split
    rows=[]
    split_components=Counter()
    for family in family_plan:
        members,signature,split=family['members'],family['signature'],family['split']
        group='merged-family-'+digest(signature)[:16]
        split_components[split]+=1
        for r in members:
            q=bare(r['question'])
            variants=[(r['question'],'book_scoped')]
            if r['book_key']=='living':
                # Preserve the contributor even in title-free interview questions.
                if r['contributor'] in q:
                    variants.append((q,'named_attribution'))
            elif not CONTEXTUAL.search(q):
                variants.append((q,'title_free'))
            for question,mode in variants:
                rows.append(dict(id='merged-'+digest(r['origin']+'|'+question)[:20],book_key=r['book_key'],
                    book=SPECS[r['book_key']][0],concept_group=group,source_concept=r['source_concept'],
                    split=split,usage='training' if split=='train' else 'evaluation_only',
                    approved_for_training=split=='train',approved_for_evaluation=split!='train',
                    keyword=bare(question).split()[0].upper(),prompt_mode=mode,kind=r['kind'],
                    evidence_ids=r['evidence_ids'],origin_ids=[r['origin']],topic_tags=r['topic_tags'],
                    review_status='New assistant source review' if r['newly_authored'] else 'Inherited assistant source review with new mechanical evidence checks',
                    messages=[dict(role='system',content=SYSTEM),dict(role='user',content=question),dict(role='assistant',content=r['answer'])]))
    # Conflicting title-free targets are withheld for semantic reconciliation.
    answers=defaultdict(set)
    for r in rows: answers[norm(r['messages'][1]['content'])].add(norm(r['messages'][-1]['content']))
    clean=[]
    duplicates={}
    for r in rows:
        q,a=norm(r['messages'][1]['content']),norm(r['messages'][-1]['content'])
        if len(answers[q])>1:
            excluded.append(dict(book_key=r['book_key'],origin=r['origin_ids'],reason='same_prompt_different_targets_requires_reconciliation',
                                 question=r['messages'][1]['content'],answer=r['messages'][-1]['content']))
            continue
        pair=(q,a)
        if pair in duplicates:
            kept=duplicates[pair]
            assert kept['concept_group']==r['concept_group'] and kept['split']==r['split']
            kept['evidence_ids']=sorted(set(kept['evidence_ids']+r['evidence_ids']))
            kept['origin_ids']=sorted(set(kept['origin_ids']+r['origin_ids']))
        else:
            duplicates[pair]=r
            clean.append(r)
    counts=Counter(r['book_key'] for r in clean if r['split']=='train')
    assert set(counts)==set(SPECS),counts
    assert all(any(r['book_key']==key and r['split']==split for r in clean) for key in SPECS for split in ('train','validation','test'))
    assert all(len({r['concept_group'] for r in clean if r['book_key']==key and r['split']==split})>=3 for key in SPECS for split in ('validation','test'))
    for r in clean:
        # Every book has total weight 1/8; do not pad minority books with copies.
        r['sampling_weight']=1/(len(SPECS)*counts[r['book_key']]) if r['split']=='train' else None
    if args.audit_tokenizer:
        from transformers import AutoTokenizer
        from tokipona_torch.data import inspect_example
        tokenizer=AutoTokenizer.from_pretrained(str(ROOT/'models/SmolLM2-360M-Instruct'),local_files_only=True)
        for r in clean:
            audit=inspect_example(r,tokenizer,1024)
            assert not audit['truncated'] and audit['eos_supervised'],r['id']
            r.update(total_tokens=audit['original_tokens'],supervised_tokens=audit['supervised_tokens'])
    assert len({r['id'] for r in clean})==len(clean)
    for a in ('train','validation','test','legacy_validation'):
        for b in ('train','validation','test','legacy_validation'):
            if a!=b:
                assert not {r['concept_group'] for r in clean if r['split']==a}&{r['concept_group'] for r in clean if r['split']==b}
    summary=dict(status='prepared_experimental',training_started=False,books=len(SPECS),
        examples=len(clean),source_qa_rows=len(candidates),source_concepts=len({(r['book_key'],r['source_concept']) for r in candidates}),
        newly_authored_cards=len(CARDS),newly_authored_questions=sum(len(c['questions']) for c in CARDS),
        split_counts=dict(Counter(r['split'] for r in clean)),concept_families=dict(split_components),
        by_book={k:dict(Counter(r['split'] for r in clean if r['book_key']==k)) for k in SPECS},
        keywords=dict(Counter(r['keyword'] for r in clean)),prompt_modes=dict(Counter(r['prompt_mode'] for r in clean)),
        training_keywords=dict(Counter(r['keyword'] for r in clean if r['split']=='train')),
        training_prompt_modes=dict(Counter(r['prompt_mode'] for r in clean if r['split']=='train')),
        exclusions=dict(Counter(r['reason'] for r in excluded)),tokenizer_audited=args.audit_tokenizer,
        max_tokens=max((r.get('total_tokens',0) for r in clean),default=0),
        duplicates_removed=len(rows)-len(clean)-sum(v for k,v in Counter(r['reason'] for r in excluded).items() if k=='same_prompt_different_targets_requires_reconciliation'))
    print(json.dumps(summary,indent=2),flush=True)
    if not args.write: return
    if not args.audit_tokenizer: raise ValueError('Writing requires --audit-tokenizer')
    outputs={}
    def jsonl(name,values):
        outputs[name]=''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in values).encode('utf-8')
    for split in ('train','validation','test','legacy_validation'):
        jsonl(split+'.jsonl',[r for r in clean if r['split']==split])
    jsonl('all_qa.jsonl',clean)
    jsonl('concept_groups.jsonl',[dict(concept_group='merged-family-'+digest(f['signature'])[:16],split=f['split'],
        books=sorted(f['books']),source_concepts=sorted({r['book_key']+':'+r['source_concept'] for r in f['members']}),
        topic_tags=sorted({t for r in f['members'] for t in r['topic_tags']})) for f in family_plan])
    for key in SPECS:
        jsonl('train_'+key+'.jsonl',[r for r in clean if r['split']=='train' and r['book_key']==key])
    jsonl('evidence.jsonl',list(evidence.values()))
    jsonl('excluded.jsonl',excluded)
    jsonl('legacy_wording_and_interviews.jsonl',legacy_wording)
    jsonl('qa_pairs.jsonl',[dict(id=r['id'],book=r['book'],question=r['messages'][1]['content'],answer=r['messages'][-1]['content'],split=r['split'],concept_group=r['concept_group']) for r in clean])
    table=io.StringIO(newline='')
    writer=csv.writer(table)
    writer.writerow(['id','book','split','concept_group','keyword','prompt_mode','question','answer','evidence_ids'])
    for r in clean:
        writer.writerow([r['id'],r['book'],r['split'],r['concept_group'],r['keyword'],r['prompt_mode'],r['messages'][1]['content'],r['messages'][-1]['content'],';'.join(r['evidence_ids'])])
    outputs['questions.csv']=table.getvalue().encode('utf-8-sig')
    outputs['coverage.json']=(json.dumps(summary,indent=2)+'\n').encode('utf-8')
    outputs['sampling_plan.json']=(json.dumps(dict(method='book-balanced weighted sampling',book_probabilities={k:1/8 for k in SPECS},train_counts=dict(counts),row_weight_field='sampling_weight',warning='A normal shuffled Trainer ignores sampling_weight. Implement the weighted sampler before training; do not assume this metadata balances training automatically.'),indent=2)+'\n').encode('utf-8')
    report=['# Merged keyword Q&A dataset v1','',
        'Prepared data only; no training was launched. All eight books are represented. This merges selected existing assistant-authored Q&A and adds 52 source-reviewed cards with 104 new questions. It does not cover every fact or page of every book.', '',
        '## Contents','',
        f"{len(clean)} unique question/answer rows: {summary['split_counts'].get('train',0)} training, {summary['split_counts'].get('validation',0)} development, {summary['split_counts'].get('test',0)} new test, and {summary['split_counts'].get('legacy_validation',0)} protected legacy-development rows.", '',
        '| Book | Train | Development | New test | Legacy development |','|---|---:|---:|---:|---:|']
    for key,(title,_,_) in SPECS.items():
        c=summary['by_book'][key]
        report.append(f"| {title} | {c.get('train',0)} | {c.get('validation',0)} | {c.get('test',0)} | {c.get('legacy_validation',0)} |")
    report += ['', 'Use train.jsonl for training and validation.jsonl for development. test.jsonl is reserved for evaluation of the proposed fresh-base experiment. Never train on all_qa.jsonl, questions.csv, qa_pairs.jsonl, evidence.jsonl or any evaluation file: these audit files deliberately contain all splits.', '',
        'The train_<book>.jsonl files are alternative per-book shards of train.jsonl, not additional examples. Do not concatenate them with train.jsonl. Chat messages retain the model-compatible system/user/assistant structure, with the answer as the intended supervised target. qa_pairs.jsonl also exposes plain question and answer fields for review.', '',
        '## Expansion and review','',
        'Questions use What, Why, How, When, Where, Which and Who where appropriate. General technical questions include title-free versions only after a conservative contextual-reference filter. Personal claims keep the contributor and historical interview attribution. Counts are question forms, not independent facts.', '',
        'New additions include algorithm-versus-program and function-versus-injective distinctions, a small injectivity counterexample, recommendation-versus-explanation, discrete and inverse-CDF sampling, exact versus floating-point arithmetic, topological orders, birthday assumptions, ELF header fields and byte order. They also deepen the ALGOL history and attributed leadership/public-speaking material. Existing book coverage supplies dynamic programming, searching, graphs, computability, professional development and other topics.', '',
        'New cards were reviewed against the cited source prose. Inherited cards retain earlier assistant review; this work verifies their source hashes and evidence anchors but does not claim a fresh independent semantic review of every inherited answer. No independent human review has occurred. 192 automatically extracted original interview answers are quarantined for concise attributed rewriting rather than copied five times through their old prompt wrappers. The curated Living by the Code keyword questions remain represented.', '',
        'Source corrections are explicit in evidence records: little-endian order is defined by byte significance, not numerical byte values; the source\'s 0x1234 example supports the corrected target. Benford screening is qualified to suitable data and is not treated as proof of fraud. Later unfinished OS chapters are not used.', '',
        '## Split and balance safeguards','',
        'All forms of a source card stay together. Entire technical source pages and entire interviews stay together. Listed cross-book topic families, identical bare questions and substantive identical answers are linked before splitting. Any family touching original concept-held-out development is kept out of training. Original withheld paraphrases and unseen-interview development are retained separately in legacy_wording_and_interviews.jsonl and are never promoted into training.', '',
        'Every book has at least three concept/source families in development and three in the new test. Grouping is conservative and deterministic; it is not proof that all possible semantic overlap has been detected. The original sealed final-test files were not opened. New test examples may have been seen during v10 training, so this test is held out for a new base-initialized experiment, not necessarily for the old adapters.', '',
        'Book balance is specified by sampling_plan.json and each training row\'s sampling_weight: each book has total sampling mass 1/8. A normal Trainer ignores this field. A future trainer must implement the weighted sampler or sample from the eight shards with equal book probability. All curated training examples remain available; no minority book is padded with duplicate rows.', '',
        '## Validation','',
        'Builder checks include frozen legacy dataset hashes, source PDF/page hashes, exact evidence anchors, question keywords, unique IDs, conflicting identical prompts, exact duplicate pairs, split-disjoint family IDs, per-book split coverage, and answer-token/EOS coverage with the original local SmolLM2 tokenizer at 1024 tokens. No truncated targets are accepted. Manifest records input/output/tokenizer hashes. Mechanical checks and reduced training loss cannot establish factual accuracy.', '',
        'evidence.jsonl records source context and exact anchors; concept_groups.jsonl records family membership; excluded.jsonl records quarantined candidates; coverage.json records detailed counts. manifest.json freezes the dataset. Do not edit these files in place after training begins; create a new dataset version.', '']
    outputs['README.md']=('\n'.join(report)+'\n').encode('utf-8')
    manifest=dict(version='merged-keyword-qa-v1',**summary,system=SYSTEM,
        input_sha256={str(p.relative_to(ROOT)):sha(p) for p in sorted(set(inputs))},
        tokenizer_sha256={p.name:sha(p) for p in (ROOT/'models/SmolLM2-360M-Instruct').glob('*token*.json')},
        output_sha256={name:hashlib.sha256(payload).hexdigest() for name,payload in outputs.items()},
        limitations=['Selected Q&A from all eight books, not full text or exhaustive book coverage.',
            'New source review covers expansion cards; legacy answers retain their earlier assistant review and are not independently verified.',
            'Whole source pages, interviews, identical questions, substantial identical answers and listed topic families share a split; unrecognized semantic overlap can remain.',
            'Original concept-held-out development is never admitted to training. Original withheld wording and unseen interviews are retained separately.',
            'New test groups can have been trained in v10; they are held out for the proposed fresh-base run, not unseen by all old versions.',
            'The original final-test files were not opened. The new test is available for audit and is not independently sealed.',
            'Book balancing requires a weighted sampler. Counts of forms are not counts of independent facts.',
            'Conflicting identical prompts and raw long interview Q&A are quarantined rather than silently accepted.',
            'Prepared data only. No model training or export has been performed.'])
    outputs['manifest.json']=(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
    for name,payload in outputs.items():
        if (OUT/name).exists() and (OUT/name).read_bytes()!=payload and not args.refine_untrained_draft:
            raise ValueError('Preserve differing existing dataset: '+name)
    OUT.mkdir(parents=True,exist_ok=True)
    for name,payload in outputs.items(): (OUT/name).write_bytes(payload)
    print('Saved '+str(OUT),flush=True)


if __name__=='__main__': main()
