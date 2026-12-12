"""Prepare page-checked keyword questions for the Programming with Rust incremental run."""
from pathlib import Path
import json

import sys
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.train_merged_keyword_base import read, rows, sha, save

# PDF page | evidence anchor | answer | two training forms | held wording
CARDS = """
34|cargo run|Run cargo run inside the package. Cargo builds the executable if needed and then runs it.|Which Cargo command builds and launches an executable in one step?|Why can a Rust developer often skip cargo build before cargo run?|What does cargo run do if the executable has yet to be built?
49|default floating point type|Rust defaults to f64 for an unconstrained floating-point literal. It provides 64-bit double precision.|Which floating-point type does Rust infer by default?|What precision does Rust use for a floating literal without other type constraints?|When no other constraints apply, what type does Rust infer for 1.5?
64|insert_str|String::insert adds a single char. String::insert_str adds a string slice. Both take a byte index at a character boundary.|How do insert and insert_str differ for a Rust String?|Which Rust String methods insert a character and a string slice respectively?|What distinguishes inserting a char from inserting a substring into a Rust String?
79|formatted strings|The write! macro takes a destination implementing fmt::Write or io::Write before the format string. This lets the caller choose where formatted output goes.|How does Rust's write! macro direct formatted output to a chosen destination?|Which traits can a destination implement for write! in Rust?|Where does the destination go in a Rust write! invocation?
94|outer for|Label the outer loop with 'outer: and use continue 'outer inside the inner loop. This advances the outer loop to its next iteration.|How can a nested Rust loop continue the outer loop directly?|Which Rust statement skips to the next iteration of a loop labeled 'outer?|Where should a Rust loop label go when an inner loop needs to continue the outer one?
109|vec_1.pop()|After pushing 5, 10 and 15, pop removes the last element and returns Some(15). The vector contains [5, 10].|What happens after the book pushes 5, 10 and 15 into a vector and calls pop once?|Which element does Rust pop from vec![5, 10, 15], and what remains?|How does a single pop change the vector [5, 10, 15] in Rust?
154|Integers have copy semantics|An integer implements Copy. The get_cubed parameter receives a copy, so changing that parameter leaves the caller's integer intact.|Why does passing an integer by value to get_cubed leave the original available?|How does the Rust get_cubed example illustrate Copy semantics?|What happens to the caller's integer when get_cubed receives it by value?
169|stack unwinds|Each function creates a Tester containing its name. During panic unwinding, dropping each Tester prints that name and reveals the order in which frames are left.|How does the Tester example make panic unwinding visible?|Why does the example keep a function name in each local Tester?|When are function names displayed in the Rust panic unwinding example?
214|Some(T)|Option<T> represents presence with Some(T) and absence with None. Result<T, E> represents success with Ok(T) and failure with Err(E).|How do Option and Result differ in Rust?|Which variants represent absence and failure in Option and Result respectively?|Why does Rust's Result have a second type parameter while Option needs only one?
229|nested tuple|Use let ((a, b), (c, d)) = data; to bind the four values separately. The nested pattern follows the shape of the tuple.|How can Rust bind each value in ((1, 2), (3, 4)) separately?|Which Rust pattern splits a pair of pairs into four bindings?|What pattern goes beyond let (a, b) = data when both fields are tuples?
244|right side is less|The pattern binds the left and right coordinates as x1 and x2. The guard x2 < x1 detects reversed horizontal bounds.|How does the rectangle example detect reversed horizontal bounds?|Which comparison in the Rust rectangle match guard detects a right edge left of the left edge?|What does the match guard test after binding the two horizontal coordinates?
289|JoinHandle|Calling join on the JoinHandle waits for the spawned thread to finish and returns its outcome, including the thread's return value on success.|What purpose does the JoinHandle returned by Rust thread spawning serve?|How can a Rust caller wait for a spawned thread and obtain its result?|Which handle lets a Rust program synchronize with a thread and retrieve its return value?
304|recv_timeout|Use recv_timeout with a Duration to bound the wait. If the deadline passes while the channel remains connected and empty, it returns Err(RecvTimeoutError::Timeout).|How can a Rust receiver limit its wait on an empty channel?|Which channel method accepts a Duration and reports a timeout if no message arrives?|What does recv_timeout return when a connected channel stays empty for the entire wait?
319|MutexGuard|Condvar::wait takes a guard for a locked mutex. It releases the lock while waiting and reacquires it before returning, allowing another thread to update the shared state.|Why does Rust's Condvar::wait release the mutex while waiting?|What happens to the mutex guard when a thread waits on a Rust condition variable?|When does Condvar::wait give another thread a chance to acquire the lock?
334|simultaneous immutable references|Several shared borrows can coexist. A mutable borrow requires exclusive access to the same value while it is in use.|How do Rust's rules differ for simultaneous shared and mutable borrows of the same value?|Why can two active shared references coexist while two active mutable references to the same value cannot?|Which kind of Rust borrow requires exclusive access?
349|hello_world|The example applies #[derive(Hello)] to Bob. The derive macro generates the hello_world function that main calls.|What does the example Hello derive macro generate for Bob?|How does the example make hello_world available to main with a derive attribute?|Which function becomes available after the example applies the Hello macro to Bob?
""".strip().splitlines()

def main():
    source = next((ROOT / 'book_sources').glob('5_6143459626072414209.pdf'))
    pdf = PdfReader(source)
    title = "Programming with Rust"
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
            row = dict(id=f'rust-language-{page}-{variant}',group_id=f'rust-language-{page}',book_key='rust-language',pdf_page=int(page),evidence_anchor=anchor,
                       approved_for_training=scope=='train_new', split='train' if scope=='train_new' else 'validation',messages=messages)
            sets[scope].append(row)
            if scope == 'train_new' and variant == 0:
                sets['validation_seen'].append(dict(row,split='validation',approved_for_training=False))
    previous = ROOT/'data/ruby_language_sft_v1/training.jsonl'
    selected = [r for r in rows(previous) if r['book_key'] != 'ruby-language' or r['id'].endswith('-0')]
    sets['training'] = sets['train_new'] + selected
    sets['validation_retention'] = rows(prior/'validation_retention.jsonl')
    out = ROOT/'data/rust_language_sft_v1'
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






