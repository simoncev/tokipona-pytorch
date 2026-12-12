"""Prepare page-checked keyword questions for the The Ruby Programming Language incremental run."""
from pathlib import Path
import json

import sys
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.train_merged_keyword_base import read, rows, sha, save

# PDF page | evidence anchor | answer | two training forms | held wording
CARDS = """
24|classes, even the built-in core classes, are open|Ruby lets a program reopen an existing class and define additional methods. The book adds a stepping iterator to Range this way.|How does the book add a stepping iterator to Ruby's existing Range class?|Why is it possible to give a built-in Ruby class another method?|What does it mean for Ruby's Range class to be open?
41|first characters|Place =begin and =end at the beginning of their respective lines. Indenting these markers prevents Ruby from recognizing them as embedded-document delimiters.|Where must the markers for a Ruby embedded document appear?|Why can indentation break a Ruby comment delimited by =begin and =end?|How should a programmer align the two embedded-document markers?
58|0.1|Write a digit on both sides of the decimal point, as in 0.1. Ruby's grammar requires the leading zero in this example.|How should a Ruby floating-point literal for one tenth be written?|Why does the book write 0.1 instead of .1?|Which digit is needed before the point in a Ruby decimal literal smaller than one?
75|Encoding.compatible?|Encoding.compatible? checks whether the supplied objects have compatible encodings. It returns a compatible encoding when possible and nil otherwise.|Which Ruby method checks two strings for compatible encodings?|What does Encoding.compatible? return when two strings have incompatible encodings?|How can Ruby code check encoding compatibility before combining strings?
92|case equality|In a case expression with a target, Ruby tests a when pattern against that target using ===. A range pattern can test range membership and a regexp pattern can test a string match.|How does Ruby decide whether a when pattern matches the target of a case expression?|Which operator lets a regexp or range serve as a Ruby case pattern?|Why can a Ruby case branch match a range of values with one when pattern?
109|setter method|Ruby interprets o.m = v as a call to the setter m= on o with v as its argument. The setter can validate or store the value.|How does Ruby interpret o.m = v?|Which method receives v in the attribute assignment o.m = v?|Where can an object validate a value assigned through Ruby attribute syntax?
143|for/in Loop|The for loop iterates using the collection's each method. It binds yielded values to the loop variable or variables before running the body.|Which method allows a Ruby collection to participate in a for loop?|How does a Ruby for loop supply values to its body?|When is the loop variable assigned during Ruby for iteration?
160|current iteration|Use next to skip the rest of the current iteration and continue iterating. Use break to leave the loop or iterator.|Which Ruby keyword skips the rest of one iteration, and which exits the loop?|How do next and break change control flow differently in Ruby?|When would a Ruby loop use next in place of break?
177|housekeeping details|An ensure clause runs when execution leaves the protected code, including on a return or a propagating exception. It is useful for cleanup such as closing a file.|Why put file cleanup in a Ruby ensure clause?|When does ensure run if a Ruby method returns inside begin?|Which Ruby clause performs cleanup before an exception propagates?
211|q = p.dup|In the book's example, two separately created lambdas with identical bodies compare unequal. A duplicate of a proc compares equal to the original while having a different object identity.|What does the book's Proc equality example show about identical source code?|How does comparing a proc with its duplicate differ from comparing separately written lambdas?|Why can p and p.dup compare equal while having different object IDs?
245|Classes are objects|A class is itself an object, so an instance variable assigned in its class body belongs to that class object. An instance variable assigned in an instance method belongs to the receiving instance.|Where is an instance variable stored when it is assigned directly in a Ruby class body?|Why can a class object and one of its instances have different values for the same instance variable name?|How does the receiver affect instance variables in a class body versus an instance method?
262|namespaces and as mixins|A module can group related names in a namespace. It can also supply methods as a mixin when included in a class.|Which two uses of Ruby modules does the book distinguish?|How can a module both organize names and share behavior?|What role does a Ruby module play when its methods are included in a class?
296|new thread|The example after method starts a thread and returns its Thread object immediately. That thread sleeps for the requested interval before calling the block.|How does the book's after helper delay a block without making its caller wait?|What does the example after method return before the delayed block executes?|Where does the waiting occur in the after helper?
330|MatchData|After a successful regexp match, $~ holds a MatchData object. It exposes the matched text and the portions of the string before and after it.|Where does Ruby store MatchData after a successful regexp match?|Which Ruby variable provides access to pre_match and post_match after a match?|What additional information can $~ supply beyond the match position?
364|block return values|Set#classify yields elements to a block and returns a hash. Each block result is a key whose value is the set of elements that produced it.|How does Set#classify group elements in Ruby?|What determines the keys of the hash returned by Set#classify?|Which elements appear together under one key after Set#classify?
398|both threads block forever|If two threads take two mutexes in opposite orders, each can hold one while waiting for the other. Neither can continue to the point where it releases its lock.|Why can taking two Ruby mutexes in opposite orders cause deadlock?|When can two threads each hold one mutex yet neither can proceed?|How does the book's two-mutex example create a circular wait?
""".strip().splitlines()

def main():
    source = next((ROOT / 'book_sources').glob('*Ruby_Programming_Language*.pdf'))
    pdf = PdfReader(source)
    title = "The Ruby Programming Language"
    prior = ROOT / 'data/learn_to_code_sft_v1'
    old = read(prior / 'manifest.json')
    sets = {name: [] for name in ('train_new','validation_held_cards','validation_paraphrases','validation_seen')}
    for index, line in enumerate(CARDS):
        page, anchor, answer, *questions = line.split('|')
        passage = ' '.join(pdf.pages[int(page)-1].extract_text().split())
        assert anchor in passage and len(questions) == 3
        for variant, question in enumerate(questions):
            scope = 'validation_held_cards' if index % 4 == 3 else 'validation_paraphrases' if variant == 2 else 'train_new'
            prompt = f'In {title}, {question[0].lower()}{question[1:]}' if variant == 0 else question
            messages = [dict(role=role,content=value) for role,value in zip(('system','user','assistant'),(old['system'],prompt,answer))]
            row = dict(id=f'ruby-language-{page}-{variant}',group_id=f'ruby-language-{page}',book_key='ruby-language',pdf_page=int(page),evidence_anchor=anchor,
                       approved_for_training=scope=='train_new', split='train' if scope=='train_new' else 'validation',messages=messages)
            sets[scope].append(row)
            if scope == 'train_new' and variant == 0:
                sets['validation_seen'].append(dict(row,split='validation',approved_for_training=False))
    previous = ROOT/'data/creativity_code_sft_v1/training.jsonl'
    selected = [r for r in rows(previous) if r['book_key'] != 'creativity-code' or r['id'].endswith('-0')]
    sets['training'] = sets['train_new'] + selected
    sets['validation_retention'] = rows(prior/'validation_retention.jsonl')
    out = ROOT/'data/ruby_language_sft_v1'
    out.mkdir(exist_ok=True)
    outputs = {}
    for name, items in sets.items():
        path = out/(name+'.jsonl')
        payload = ''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in items).encode()
        if path.exists() and path.read_bytes()!=payload:
            raise ValueError(f'Existing dataset differs: {path}')
        path.write_bytes(payload)
        outputs[path.name] = sha(path)
    inputs = [Path(__file__),source,previous,prior/'manifest.json',prior/'validation_retention.jsonl']
    manifest = dict(title=title,system=old['system'],learning_rate=2e-5,expected_steps=2*len(sets['training']),
                    new_train_examples=len(sets['train_new']),replay_examples=len(selected),output_sha256=outputs,
                    input_sha256={str(p.relative_to(ROOT)):sha(p) for p in inputs},
                    evaluation_note='Separate-page held cards, reserved wordings, seen examples and earlier-book retention are evaluated separately. Lower loss does not establish factual accuracy.')
    save(out/'manifest.json',manifest)
    print({k:len(v) for k,v in sets.items()})

if __name__ == '__main__':
    main()





