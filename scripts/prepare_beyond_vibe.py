"""Prepare chapter-checked keyword questions for the Beyond Vibe Coding incremental run."""
from pathlib import Path
import json

import sys
import zipfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.train_merged_keyword_base import read, rows, sha, save

# EPUB chapter | evidence anchor | answer | two training forms | held wording
CARDS = """
1|Code by Conversation|In vibe coding, the developer describes goals in conversation and lets a language model generate much of the code.|What is vibe coding?|How does coding by conversation work?|Which part of vibe coding does the language model handle?
1|Structure with an AI Partner|The developer directs a structured engineering process and uses AI as a collaborator across the software lifecycle.|How does AI-assisted engineering differ from casual vibe coding?|Who directs the work in structured AI-assisted engineering?|What role does the developer retain when AI helps throughout development?
2|without providing any examples|Zero-shot prompting gives the model a task without any worked examples. Asking it to summarize a function without showing a sample summary is zero-shot.|What is zero-shot prompting?|When is a coding prompt zero-shot?|How many examples does a zero-shot prompt include?
2|exactly one example|One-shot prompting shows one input and its desired output. Few-shot prompting shows several examples, typically two to five, before the new input.|How does one-shot prompting differ from few-shot prompting?|Which examples belong in one-shot and few-shot prompts?|What changes when a developer moves from one-shot to few-shot prompting?
2|Role prompting means|A role gives the model a perspective and can influence the style and detail of its answer.|Why assign the AI a role in a coding prompt?|How does role prompting shape an answer?|When would asking an assistant to act as a senior reviewer help?
3|roughly 70%|AI can produce a promising first version quickly, but finishing it can be hard because fixes may introduce new bugs. The percentage is a rough observation.|What is the 70% problem in AI-assisted coding?|Why can finishing an AI-generated prototype take so much effort?|How can an impressive first draft still leave a difficult final stretch?
3|planning, collaboration, testing|Teams also need to plan, collaborate, test, deploy and maintain the software.|Which activities beyond writing code belong in an AI-assisted team workflow?|What work remains for a team beyond generating code?|Why is producing code only part of software development?
4|architecting the solution|The developer designs the solution, lets AI draft code, then reviews and refines that draft.|What does it mean to be the architect and editor in chief?|How should a developer divide design and drafting work with AI?|Who should shape the architecture and refine AI-generated code?
5|correct, safe, and maintainable|Review and test the generated code for correctness, safety and maintainability. Refine it before shipping if it falls short.|Why should developers review AI-generated code before shipping?|Which qualities should a developer check in generated code?|How should a developer take ownership of an AI-generated solution?
6|rapidly turning an idea|AI can quickly turn an idea into a working model so developers can try and revise concepts sooner.|How does AI speed up prototyping?|Why use an AI assistant during early prototyping?|What benefit does faster prototype generation offer when exploring ideas?
7|Aligning Frontend and Backend Contracts|The client and server must agree on the response structure. A client expecting an array can fail if the server wraps it in an object.|Why align frontend and backend contracts when generating code?|How can separate AI-generated client and server implementations disagree about JSON?|What can go wrong when an API wraps an array that the frontend expects directly?
7|actual schema|Check table names, fields and relationships against the real schema because the model may have guessed them incorrectly.|Why verify an AI-generated database query against the schema?|Which database details should you confirm before trusting generated SQL?|How can a plausible generated query refer to the wrong database structure?
8|package hallucination|A package hallucination occurs when an AI invents a library or gives an incorrect package name.|What is a package hallucination?|How can an AI assistant mislead a programmer about a dependency?|When does an AI package suggestion count as a hallucination?
8|assert security properties|Write tests that check required behavior directly, such as denying access to a user without permission.|How should unit tests check security properties?|What should an authorization test verify for a user without permission?|Which behavior should a test assert for a protected resource?
9|similarity check|Look for distinctive comments or author names and check for matches using a similarity tool or a search for unusual phrases.|How should a developer investigate suspected copying in generated code?|Which clues suggest generated code may reproduce an existing source?|What can you do when AI output looks like a near-verbatim copy?
10|entire tasks asynchronously|A background agent can take on a whole task asynchronously, while an inline assistant suggests code as you type.|How does a background coding agent differ from an inline assistant?|Which kind of coding assistant can work on an entire task asynchronously?|What separates asynchronous coding agents from autocomplete tools?
10|compile the code and run tests|Agents can compile the modified code and run tests to check whether their changes work.|How do coding agents verify changes after editing files?|What checks can a background coding agent run on its work?|Which steps help an agent detect a broken change?
10|deterministic tool|For arithmetic or a well-defined algorithm, a deterministic tool can perform the calculation more reliably than a general language model.|When should an agent use a deterministic tool?|Why delegate an arithmetic calculation to a specialized tool?|Which approach is suitable for an exact calculation in an AI workflow?
11|typical cases, edge cases|An assistant can propose unit tests for normal inputs, boundary cases and error conditions.|Which cases should AI-generated unit tests cover?|How can an assistant help developers test beyond typical inputs?|What kinds of scenarios can automated test generation suggest?
11|without changing behavior|Refactoring improves the internal structure of code while preserving its behavior.|What is refactoring in software maintenance?|Which property should stay the same when AI refactors code?|How does refactoring improve code without changing what it does?
""".strip().splitlines()

def main():
    source = ROOT / "book_sources" / 'Beyond_Vibe_Coding_From_Coder_to_AI_Era_Developer_Addy_Osmani_Z.epub'
    with zipfile.ZipFile(source) as book:
        chapters = {f: ' '.join(' '.join(ET.fromstring(book.read(f)).itertext()).split())
                    for f in (f'OEBPS/ch{i:02}.html' for i in range(1,12))}
    title = "Beyond Vibe Coding"
    prior = ROOT / 'data/learn_to_code_sft_v1'
    old = read(prior / 'manifest.json')
    sets = {name: [] for name in ('train_new','validation_held_cards','validation_paraphrases','validation_seen')}
    for index, line in enumerate(CARDS):
        chapter, anchor, answer, *questions = line.split('|')
        href = f'OEBPS/ch{int(chapter):02}.html'
        passage = chapters[href]
        assert anchor in passage and len(questions) == 3
        for variant, question in enumerate(questions):
            scope = 'validation_held_cards' if int(chapter) in {6, 8, 9, 11} else 'validation_paraphrases' if variant == 2 else 'train_new'
            prompt = f'In {title}, {question[0].lower()}{question[1:]}' if variant == 0 else question
            messages = [dict(role=role,content=value) for role,value in zip(('system','user','assistant'),(old['system'],prompt,answer))]
            row = dict(id=f'beyond-vibe-{chapter}-{index}-{variant}',group_id=f'beyond-vibe-{chapter}-{index}',book_key='beyond-vibe',chapter=int(chapter),epub_href=href,evidence_anchor=anchor,
                       approved_for_training=scope=='train_new', split='train' if scope=='train_new' else 'validation',messages=messages)
            sets[scope].append(row)
            if scope == 'train_new' and variant == 0:
                sets['validation_seen'].append(dict(row,split='validation',approved_for_training=False))
    previous = ROOT/'data/prompt_engineering_sft_v1/training.jsonl'
    selected = [r for r in rows(previous) if r['book_key'] != 'prompt-engineering' or r['id'].endswith('-0')]
    sets['training'] = sets['train_new'] + selected
    sets['validation_retention'] = rows(prior/'validation_retention.jsonl')
    extra = [ROOT/f for f in ['data/prompt_engineering_sft_v1/validation_held_cards.jsonl', 'data/ai_coders_sft_v1/validation_held_cards.jsonl', 'data/creativity_code_sft_v1/validation_held_cards.jsonl', 'data/learn_to_code_sft_v1/validation_held_cards.jsonl', 'data/llm_projects_sft_v1/validation_held_cards.jsonl', 'data/neuron_brain_sft_v1/validation_held_cards.jsonl', 'data/os_concepts_sft_v1/validation_held_cards.jsonl', 'data/programmers_brain_sft_v1/validation_held_cards.jsonl', 'data/quantum_concepts_sft_v1/validation_held_cards.jsonl', 'data/ruby_language_sft_v1/validation_held_cards.jsonl', 'data/rust_language_sft_v1/validation_held_cards.jsonl', 'data/secret_life_sft_v1/validation_held_cards.jsonl', 'data/we_programmers_sft_v1/validation_held_cards.jsonl']]
    for f in extra:
        groups = {}
        for r in rows(f):
            if r['book_key'] in {item['book_key'] for item in selected}:
                groups.setdefault(r['group_id'], r)
        sets['validation_retention'].extend(list(groups.values())[:2])
    out = ROOT/'data/beyond_vibe_sft_v1'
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
                    evaluation_note='Separate-chapter held cards, reserved wordings, seen examples and earlier-book retention are evaluated separately. Lower loss does not establish factual accuracy.')
    save(out/'manifest.json',manifest)
    lines = ['# '+title]
    for scope in ('train_new','validation_paraphrases','validation_held_cards'):
        lines.append('## '+scope.replace('_',' ').title())
        for r in sets[scope]:
            _, q, ans = r['messages']
            lines.append(f"**Chapter {r['chapter']} · {q['content']}**\n\n{ans['content']}\n\nSource: `{r['epub_href']}` (anchor: {r['evidence_anchor']})")
    (out/'questions.md').write_text('\n\n'.join(lines),encoding='utf8')
    print({k:len(v) for k,v in sets.items()})

if __name__ == '__main__':
    main()








