"""Prepare page-checked keyword questions for the Operating System Concepts incremental run."""
from pathlib import Path
import json
import random
import sys
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.train_merged_keyword_base import read, rows, sha, save

# PDF page | evidence anchor | answer | two training forms | held wording
CARDS = """
65|accessed directly|An array places elements in indexed slots. For fixed-size elements, multiplying the index by the element size gives the offset from the base address.|How does an array support direct access to a fixed-size element?|Where is element i relative to the start of an array of equal-size elements?|Why can an array locate an element without visiting each preceding element?
105|daemons|A daemon is a background service process. A network daemon can wait for incoming connections and direct them to the appropriate process.|What does a network daemon do with incoming connections?|Which background process listens for network connections on behalf of services?|How can a daemon help connect clients with a service?
155|root of all child processes|In traditional UNIX, init has process ID 1 and sits at the root of the process tree.|Which process is at the root of a traditional UNIX process tree, and what is its PID?|Where does init appear in the traditional UNIX process hierarchy?|What is the role and process identifier of traditional UNIX init?
185|pair of sockets|A connection uses a pair of socket endpoints. Each endpoint is identified by its host IP address and port number.|What identifies each socket endpoint in the book's network connection example?|How are the two ends of a TCP connection distinguished?|Which values name each endpoint of the book's client-server socket connection?
235|thread pool|A service takes a thread from its pool to handle a request. Different threads can service concurrent requests.|How can a remote service use a thread pool to handle concurrent requests?|Which workers handle overlapping requests in the thread-pool example?|Why can a pooled service handle multiple requests at once?
285|Competition for the CPU|With system-contention scope, kernel threads compete for CPU time across the system.|Which threads compete under system-contention scope?|What is the scope of CPU competition under SCS?|How broadly does the scheduler choose among competing threads under system-contention scope?
385|nonrecursive|The owner must release a nonrecursive mutex before acquiring it again. Trying to acquire it a second time while holding it blocks the thread.|What happens if a Linux kernel thread tries to reacquire its own nonrecursive mutex?|When can the owner acquire the same nonrecursive mutex again?|Why can reacquiring a nonrecursive mutex block its current owner?
415|Deadlocks|A set of threads is deadlocked when each waits for an event that only another waiting member can cause. None can proceed to release the resources the others need.|How can waiting for resources leave a set of threads permanently blocked?|When does mutual waiting for resources constitute a deadlock?|Why can a deadlocked set of waiting threads fail to make progress?
505|demand paging|Demand paging brings a page into memory when it is needed. Pages for program options that never run can stay unloaded.|When does demand paging load a program page?|Why can demand paging avoid loading code for unused menu options?|How does demand paging avoid bringing an entire executable into memory at startup?
535|totaldemandforframes|Thrashing can occur when the combined working sets require more frames than are available. Processes then repeatedly fault on pages they still need.|When does the working-set model predict thrashing?|Why can programs repeatedly fault when total working-set demand exceeds physical frames?|Which comparison between working-set demand and available frames signals a risk of thrashing?
595|share a pool of storage|Network-attached storage lets computers on a network share storage through a file interface with naming and access similar to local files.|What does a network-attached storage system let LAN clients share?|How do clients typically access files on NAS?|Why use network-attached storage for several computers on a LAN?
625|interrupt priority levels|Priority levels let the CPU defer lower-priority interrupts while still accepting more urgent ones. A higher-priority interrupt can preempt a lower-priority handler.|Why assign different priority levels to interrupts?|When can an interrupt preempt a lower-priority handler?|How can a CPU defer less urgent interrupts while still responding to urgent devices?
685|Memory-Mapped Files|Mapping a file associates its contents with a region of virtual memory. The program accesses that region using ordinary memory reads and writes.|How does a process access a memory-mapped file?|Where does a mapped file appear to a process?|What operations can a program use to access bytes of a file after mapping it?
715|I/O without a unified buffer cache|With separate caches, memory-mapped accesses use the page cache and ordinary read and write calls use the buffer cache. The same file data can occupy both.|Which caches serve mapped file access and ordinary file I/O without a unified cache?|Where can the same file data be cached twice without a unified buffer cache?|Why can two copies of file data exist in a system with separate page and buffer caches?
775|different encryption and decryption keys|A sender encrypts with the recipient's public key. The recipient decrypts with the corresponding private key.|Which key does a sender use for public-key encryption, and which key decrypts?|How can a sender encrypt a message for a recipient without knowing the private key?|What roles do the two keys play when sending someone an encrypted message?
805|principle of least privilege|Grant a process only the permissions it needs for its task. This limits the damage that code running in that process can cause.|Why does least privilege help limit damage from faulty or malicious code?|Which permissions should a process receive under the principle of least privilege?|How can restricting privileges reduce the impact of a compromised process?
""".strip().splitlines()

def main():
    source = next((ROOT / 'book_sources').glob('Operating System Concepts*.pdf'))
    pdf = PdfReader(source)
    title = 'Operating System Concepts, 10th Edition'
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
            row = dict(id=f'os-concepts-{page}-{variant}',group_id=f'os-concepts-{page}',book_key='os-concepts',pdf_page=int(page),evidence_anchor=anchor,
                       approved_for_training=scope=='train_new', split='train' if scope=='train_new' else 'validation',messages=messages)
            sets[scope].append(row)
            if scope == 'train_new' and variant == 0:
                sets['validation_seen'].append(dict(row,split='validation',approved_for_training=False))
    rng = random.Random(42)
    replay = rows(prior/'replay.jsonl')
    selected = [r for r in replay if r['evaluation_scope']=='prior_corrective_training_replay']
    for book in sorted({r['book_key'] for r in replay}):
        pool = [r for r in replay if r['book_key']==book and r['evaluation_scope']=='old_training_replay']
        selected.extend(rng.sample(pool,min(2,len(pool))))
    python_rows = rows(prior/'train_new.jsonl')
    selected.extend(rng.sample([r for r in python_rows if r['variant']==0], 8))
    recent = ROOT/'data/secret_life_sft_v1/train_new.jsonl'
    selected.extend(rows(recent)[::2])
    sets['training'] = sets['train_new'] + selected
    sets['validation_retention'] = rows(prior/'validation_retention.jsonl')
    out = ROOT/'data/os_concepts_sft_v1'
    out.mkdir(exist_ok=True)
    outputs = {}
    for name, items in sets.items():
        path = out/(name+'.jsonl')
        payload = ''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in items).encode()
        if path.exists() and path.read_bytes()!=payload:
            raise ValueError(f'Existing dataset differs: {path}')
        path.write_bytes(payload)
        outputs[path.name] = sha(path)
    inputs = [Path(__file__),source,recent]+[prior/n for n in ('manifest.json','replay.jsonl','train_new.jsonl','validation_retention.jsonl')]
    manifest = dict(title=title,system=old['system'],learning_rate=2e-5,expected_steps=2*len(sets['training']),
                    new_train_examples=len(sets['train_new']),replay_examples=len(selected),output_sha256=outputs,
                    input_sha256={str(p.relative_to(ROOT)):sha(p) for p in inputs},
                    evaluation_note='Separate-page held cards, reserved wordings, seen examples and earlier-book retention are evaluated separately. Lower loss does not establish factual accuracy.')
    save(out/'manifest.json',manifest)
    print({k:len(v) for k,v in sets.items()})

if __name__ == '__main__':
    main()

