"""Prepare page-checked keyword questions for the Clean C++20 incremental run."""
from pathlib import Path
import json

import sys
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.train_merged_keyword_base import read, rows, sha, save

# PDF page | evidence anchor | answer | two training forms | held wording
CARDS = """
33|A unit test is|A unit test runs a small part of production code in a specific situation and checks whether it behaves as expected.|What does a unit test check?|How does a unit test verify production code?|Which part of an application should a unit test exercise?
36|bugs found by QA|Fix the bug and add an automated test that detects it if it returns.|How should developers respond to a defect found by QA?|What should accompany a fix for a bug reported by testers?|Why add a unit test after QA finds a defect?
56|fancy feature|Using language features or patterns just because they are available adds avoidable complexity.|Why avoid using every advanced language feature?|When can a design pattern add unnecessary complexity?|How can developers complicate a simple solution without improving it?
57|avoid duplication|DRY means do not repeat yourself. Duplicated knowledge creates multiple places to update when a rule changes.|Why does DRY discourage duplication?|What maintenance problem does copying a business rule create?|How does the DRY principle reduce inconsistent changes?
66|well-defined job|A strongly cohesive module performs one well-defined job. Its parts work together toward that purpose.|What is strong cohesion?|When is a module highly cohesive?|How can you recognize a cohesive software module?
69|shotgun surgery|Shotgun surgery occurs when changing one aspect of a system requires many small edits across several modules.|What is shotgun surgery in software design?|When does a code change demonstrate shotgun surgery?|Which design smell forces one change to spread across many modules?
73|degree of autonomy|Loose coupling gives modules more autonomy by reducing their dependence on one another.|Why aim for loose coupling?|What does loose coupling give individual software modules?|How does reducing dependencies affect module autonomy?
74|explicit performance requirements|Roth prioritizes clear, maintainable code until a specific performance requirement calls for optimization.|When does Roth recommend optimizing code?|Why postpone optimizations without a performance target?|What should take priority when there is no explicit speed requirement?
75|issue tracker|Fix a simple problem immediately. Record larger improvements in the issue tracker so they can be addressed later.|How does the Boy Scout Rule apply to a code smell?|When should a developer create a ticket instead of making a cleanup immediately?|What should you do when you encounter a poorly named variable during maintenance?
146|constructor acquires|RAII ties resource ownership to object lifetime. Construction acquires the resource and destruction releases it.|How does RAII manage a resource?|What is the role of a destructor in RAII?|When does a resource managed by an RAII object get released?
147|ScopedResource|When the wrapper leaves scope its destructor deletes the managed instance automatically.|What happens when ScopedResource leaves scope?|Which function cleans up the resource in the scoped wrapper example?|Why does the ScopedResource caller avoid manual deletion?
148|std::make_unique|std::make_unique constructs an object and returns a unique pointer that owns it. The object is released when its owner is destroyed.|How does std::make_unique manage a new object?|Which standard factory creates a uniquely owned object?|What happens to a resource when its owning unique pointer goes out of scope?
149|share this ownership|Several shared pointers can own the same resource. The resource is released when the last shared owner gives it up.|How does std::shared_ptr support shared ownership?|When should a resource shared by several shared pointers be released?|What allows multiple smart pointers to share responsibility for one resource?
154|weak pointers|A weak pointer observes an object without keeping it alive. Replacing a strong link in an ownership cycle with a weak one can break the cycle.|Why use std::weak_ptr in a cycle of shared pointers?|How can two objects avoid retaining each other indefinitely?|Which non-owning smart pointer helps prevent circular ownership?
184|English units|One team used SI units while the other used imperial units. The mismatch made the transferred values mean different things to each side.|Why did the navigation teams misinterpret the data in the Mars mission example?|Which measurement systems conflicted in the navigation software example?|What caused the unit mismatch between NASA and Lockheed Martin?
294|One Definition Rule|Within one translation unit, an entity such as a class or function cannot be defined twice.|What does the One Definition Rule forbid within a translation unit?|When do two definitions of the same class violate the ODR?|How many definitions of a particular function may appear in one translation unit?
305|side effects|A pure function has no side effects and does not depend on mutable external state.|What distinguishes a pure function from a stateful one?|Which kind of function avoids side effects?|How does pure functional programming treat mutable state?
306|easy to test|A test can focus on inputs and outputs without preparing mutable global state or inspecting side effects.|Why are pure functions easy to test?|What setup can tests of pure functions avoid?|How does the absence of side effects simplify unit tests?
332|A higher-order function|A higher-order function accepts a function as an argument, returns a function, or does both.|What is a higher-order function?|When does a function qualify as higher-order?|Which relationship between functions makes one a higher-order function?
340|range adaptors|The pipe operator passes a range through successive adaptors, forming a pipeline of transformations.|How can C++20 range adaptors be chained?|Which operator connects range adaptors in C++20?|What role does the pipe operator play in a ranges pipeline?
349|which requirement|Start by choosing the requirement the next development cycle should satisfy.|What should a developer consider first in a TDD cycle?|Which decision comes before writing the next test in TDD?|How does a developer choose the focus of the next test-driven iteration?
350|public interface|Writing a small test first requires deciding how a caller will use the public interface before the implementation is written.|How does test-first development influence API design?|When does the public interface start taking shape in TDD?|Why can writing the first test help design an interface?
351|immediate feedback|Regularly running the tests gives quick feedback if a refactoring breaks existing behavior.|Why run tests frequently while refactoring?|How do automated tests help when removing duplicate code?|What warns the developer that a refactoring changed behavior?
385|usually discovered|Design patterns are discovered by examining effective solutions that recur in existing software systems.|How are design patterns discovered?|Where do documented design patterns come from?|Why does Roth describe patterns as discoveries?
445|double inclusion|An include guard prevents the contents of the same header from being included twice in one translation unit.|What is the purpose of a header guard?|How can a C++ header prevent double inclusion?|Which idiom protects a header from repeated inclusion?
""".strip().splitlines()

def main():
    source = ROOT / "book_sources" / 'Clean_C  20_Sustainable_Software_Development_Patterns_and_Best_Practices.pdf'
    pdf = PdfReader(source)
    title = "Clean C++20"
    prior = ROOT / 'data/learn_to_code_sft_v1'
    old = read(prior / 'manifest.json')
    sets = {name: [] for name in ('train_new','validation_held_cards','validation_paraphrases','validation_seen')}
    for index, line in enumerate(CARDS):
        page, anchor, answer, *questions = line.split('|')
        passage = ' '.join(pdf.pages[int(page)-1].extract_text().split())
        assert anchor in passage and len(questions) == 3, (page,anchor)
        for variant, question in enumerate(questions):
            scope = 'validation_held_cards' if int(page) in {33,36,184,294,385,445} else 'validation_paraphrases' if variant == 2 else 'train_new'
            prompt = f'In {title}, {question[0].lower()}{question[1:]}' if variant == 0 else question
            messages = [dict(role=role,content=value) for role,value in zip(('system','user','assistant'),(old['system'],prompt,answer))]
            row = dict(id=f'clean-cpp20-{page}-{variant}',group_id=f'clean-cpp20-{page}',book_key='clean-cpp20',pdf_page=int(page),evidence_anchor=anchor,
                       approved_for_training=scope=='train_new', split='train' if scope=='train_new' else 'validation',messages=messages)
            sets[scope].append(row)
            if scope == 'train_new' and variant == 0:
                sets['validation_seen'].append(dict(row,split='validation',approved_for_training=False))
    previous = ROOT/'data/beyond_vibe_sft_v1/training.jsonl'
    selected = [r for r in rows(previous) if r['book_key'] != 'beyond-vibe' or r['id'].endswith('-0')]
    sets['training'] = sets['train_new'] + selected
    sets['validation_retention'] = rows(prior/'validation_retention.jsonl')
    extra = [ROOT/f for f in ['data/beyond_vibe_sft_v1/validation_held_cards.jsonl', 'data/prompt_engineering_sft_v1/validation_held_cards.jsonl', 'data/ai_coders_sft_v1/validation_held_cards.jsonl', 'data/creativity_code_sft_v1/validation_held_cards.jsonl', 'data/learn_to_code_sft_v1/validation_held_cards.jsonl', 'data/llm_projects_sft_v1/validation_held_cards.jsonl', 'data/neuron_brain_sft_v1/validation_held_cards.jsonl', 'data/os_concepts_sft_v1/validation_held_cards.jsonl', 'data/programmers_brain_sft_v1/validation_held_cards.jsonl', 'data/quantum_concepts_sft_v1/validation_held_cards.jsonl', 'data/ruby_language_sft_v1/validation_held_cards.jsonl', 'data/rust_language_sft_v1/validation_held_cards.jsonl', 'data/secret_life_sft_v1/validation_held_cards.jsonl', 'data/we_programmers_sft_v1/validation_held_cards.jsonl']]
    for f in extra:
        groups = {}
        for r in rows(f):
            if r['book_key'] in {item['book_key'] for item in selected}:
                groups.setdefault(r['group_id'], r)
        sets['validation_retention'].extend(list(groups.values())[:2])
    out = ROOT/'data/clean_cpp20_sft_v1'
    out.mkdir(exist_ok=True)
    outputs = {}
    for name, items in sets.items():
        path = out/(name+'.jsonl')
        payload = ''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in items).encode()
        if path.exists() and path.read_bytes()!=payload:
            raise ValueError(f'Existing dataset differs: {path}')
        path.write_bytes(payload)
        outputs[path.name] = sha(path)
    inputs = extra + [Path(__file__).resolve(),source,previous,prior/'manifest.json',prior/'validation_retention.jsonl']
    manifest = dict(title=title,system=old['system'],learning_rate=2e-5,expected_steps=2*len(sets['training']),
                    new_train_examples=len(sets['train_new']),replay_examples=len(selected),output_sha256=outputs,
                    input_sha256={str(p.relative_to(ROOT)):sha(p) for p in inputs},
                    evaluation_note='Separate-page held cards, reserved wordings, seen examples and earlier-book retention are evaluated separately. Lower loss does not establish factual accuracy.')
    save(out/'manifest.json',manifest)
    lines = ['# '+title]
    for scope in ('train_new','validation_paraphrases','validation_held_cards'):
        lines.append('## '+scope.replace('_',' ').title())
        for r in sets[scope]:
            _, q, ans = r['messages']
            lines.append(f"**PDF p. {r['pdf_page']} · {q['content']}**\n\n{ans['content']}")
    (out/'questions.md').write_text('\n\n'.join(lines),encoding='utf8')
    print({k:len(v) for k,v in sets.items()})

if __name__ == '__main__':
    main()








