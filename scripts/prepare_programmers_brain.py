"""Prepare page-checked keyword questions for the Programmer's Brain incremental run."""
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
39|processes information from LTM and STM|Short-term memory briefly holds incoming information, long-term memory stores knowledge, and working memory uses information from both to reason about the code.|How does Hermans distinguish short-term, long-term, and working memory when reading code?|Which memory processes material from both short-term and long-term memory, and what does each supply?|What different jobs do the three memory systems do during code reading?
48|30-line ALGOL programs|McKeithen and colleagues showed short ALGOL programs to 53 people at beginner, intermediate, and expert levels to study code recall across levels of expertise.|How did McKeithen and colleagues adapt the chess-memory experiments to programming?|Which material and participant groups did McKeithen use to investigate memory for code?|What did the ALGOL recall study compare?
57|familiar concepts are easier to remember|Try recalling a piece of code that is somewhat familiar. Patterns you remember readily can reveal familiar concepts, while gaps suggest concepts worth studying.|How can a programmer use a code recall exercise to identify study topics?|Why might gaps in your recollection of code point to concepts worth revisiting?|What can comparing remembered code with its original reveal about your familiarity with it?
66|spaced-out intervals|Distribute review across a longer period. Spacing sessions can improve long-term recall even when the total time spent studying stays the same.|Why does Hermans recommend spacing syntax flashcard reviews?|How should review sessions be arranged to help syntax stick over time?|When should you revisit syntax if you want to remember it long after studying?
84|locations where they are invoked|Draw lines from function calls to their definitions. A function with only one call site is a candidate for inlining when simplifying the code for reading.|How does Hermans suggest marking call sites, and what can a single call site suggest?|Which functions might be candidates for inlining during a reading exercise, and how do you spot them?|Why draw links between function definitions and invocations when studying a listing?
102|plan knowledge|Plan knowledge is understanding how different parts of a program relate to one another. It helps the reader see how the pieces work together.|What does plan knowledge mean in program comprehension?|How does plan knowledge help a reader move beyond understanding lines in isolation?|Which relationships does someone with plan knowledge understand?
111|What was the first element|After a timed reading, name the first two elements you noticed, ask why they drew your attention, and check whether they relate to each other.|How can you examine what caught your attention during a short reading of unfamiliar code?|Which questions about the first two things you noticed help you reflect on a code reading?|What should you ask about the order in which features caught your eye?
129|correct abstraction|A notional machine explains execution with a consistent, correct simplification. A mental model is an individual's understanding and may contain contradictions or mistakes.|How does Hermans distinguish a notional machine from a mental model?|Which model of execution must be consistent even if it omits details, and how can a learner's own model differ?|Why can a person's mental model disagree with the notional machine for a language?
138|Elaboration is the practice|Elaboration means deliberately connecting a new idea with something you already know. Looking for those links can bring relevant prior knowledge to mind.|What is elaboration when learning a programming concept?|How can a programmer use elaboration while learning a feature of a second language?|Why deliberately search for connections to prior knowledge when studying a new concept?
147|While loops terminate|In an ordinary while loop, changing a value in the body does not immediately end the iteration. The condition is tested again before the next iteration.|When does a while loop check its condition after the body changes a variable used in the test?|What misconception arises if you expect a while loop to exit the instant its condition becomes false inside the body?|Why can later statements in a while-loop body still run after the condition becomes false?
174|structurally confusing|A reader may struggle with the structure of the code or with what its contents mean. Either can increase the effort needed to understand it.|Which two sources of difficulty does Hermans distinguish when discussing hard-to-read code?|Why might code remain hard to understand even when its structure is clear?|What distinction does Hermans make between confusing structure and confusing content?
183|participants have to lie still|In the fMRI setup described, participants must stay still and view code on a small screen, limiting natural activities such as scrolling and navigating to a definition.|Why is reading code in the described fMRI scanner different from reading it at a workstation?|Which everyday code-reading actions are constrained by the described scanner setup?|How do movement and display restrictions limit a brain-imaging study of code reading?
192|negative transfer|Negative transfer occurs when earlier learning interferes with learning something new. A well-practiced response can reduce flexibility when a similar task calls for a different response.|What is negative transfer in learning a new programming task?|When can a previously useful programming habit interfere with learning?|How can implicit knowledge reduce flexibility when switching tasks?
201|code reading club|A code-reading club gives colleagues a regular occasion to study code and share explanations. The group can help members sustain the habit and learn from each other.|Why does Hermans suggest starting a code-reading club with colleagues?|How can colleagues make studying worked examples a regular practice?|What does a group code reading offer beyond studying an example alone?
219|cognitive dimensions of code bases|Hermans adapts the cognitive dimensions of notations to examine whole codebases. The framework can help assess libraries and frameworks from the perspective of programmers who use them.|How does Hermans adapt cognitive dimensions of notations to software projects?|Which kinds of codebases are especially useful to examine from the perspective of callers?|What is the purpose of applying cognitive dimensions to a codebase?
228|ERROR PRONENESS VS. VISCOSITY|Type information can let the compiler catch mistakes. Requiring more type information or conversions can also increase the work needed to change or use the code.|What trade-off between error proneness and viscosity does the typing example illustrate?|How can adding types both prevent errors and increase the effort of changing code?|Why can a feature that catches type mistakes also impose extra work on the user?
""".strip().splitlines()

def main():
    source = next((ROOT / 'book_sources').glob('The_Programmer*Brain*.pdf'))
    pdf = PdfReader(source)
    title = "The Programmer's Brain"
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
            row = dict(id=f'programmers-brain-{page}-{variant}',group_id=f'programmers-brain-{page}',book_key='programmers-brain',pdf_page=int(page),evidence_anchor=anchor,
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
    parent_examples = ROOT/'data/os_concepts_sft_v1/train_new.jsonl'
    selected.extend(rows(parent_examples)[::2])
    sets['training'] = sets['train_new'] + selected
    sets['validation_retention'] = rows(prior/'validation_retention.jsonl')
    out = ROOT/'data/programmers_brain_sft_v1'
    out.mkdir(exist_ok=True)
    outputs = {}
    for name, items in sets.items():
        path = out/(name+'.jsonl')
        payload = ''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in items).encode()
        if path.exists() and path.read_bytes()!=payload:
            raise ValueError(f'Existing dataset differs: {path}')
        path.write_bytes(payload)
        outputs[path.name] = sha(path)
    inputs = [Path(__file__),source,recent,parent_examples]+[prior/n for n in ('manifest.json','replay.jsonl','train_new.jsonl','validation_retention.jsonl')]
    manifest = dict(title=title,system=old['system'],learning_rate=2e-5,expected_steps=2*len(sets['training']),
                    new_train_examples=len(sets['train_new']),replay_examples=len(selected),output_sha256=outputs,
                    input_sha256={str(p.relative_to(ROOT)):sha(p) for p in inputs},
                    evaluation_note='Separate-page held cards, reserved wordings, seen examples and earlier-book retention are evaluated separately. Lower loss does not establish factual accuracy.')
    save(out/'manifest.json',manifest)
    print({k:len(v) for k,v in sets.items()})

if __name__ == '__main__':
    main()


