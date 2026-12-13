"""Prepare page-checked keyword questions for the Prompt Engineering for Generative AI incremental run."""
from pathlib import Path
import json

import sys
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.train_merged_keyword_base import read, rows, sha, save

# PDF page | evidence anchor | answer | two training forms | held wording
CARDS = """
25|Divide Labor|Give direction, specify format, provide examples, evaluate quality, and divide labor into steps.|What are the five principles of prompting?|Which five principles do Phoenix and Taylor recommend for prompt engineering?|How do the authors summarize their five prompting principles?
29|context a human|Imagine briefing a person on the same task and supply the background that person would need.|How can a human brief help improve a prompt?|What context should a prompt writer include when briefing a model?|How can you spot missing context in a task description?
37|no examples zero-shot|A zero-shot prompt asks for a task without showing any worked examples.|What is zero-shot prompting?|When is a prompt considered zero-shot?|Which prompting approach omits demonstrations?
41|rating system|Compare responses to the same tasks with and without examples. Rate them and decide whether the improvement justifies the extra tokens.|How can you test whether examples justify their cost?|When is the extra length of few-shot prompts worthwhile?|How could a thumbs-up rating help evaluate adding demonstrations?
62|WordPiece|Byte-Pair Encoding, WordPiece and SentencePiece are three ways to break text into tokens.|Which three tokenization methods are discussed?|What are three methods of splitting text into tokens for NLP?|Which alternatives for tokenization do the authors list?
100|isolate specific textual features|Text style unbundling separates features such as tone, length, vocabulary and structure so a writer can reuse them in new content.|What is text style unbundling?|How can you reuse a writing style on a different topic?|Which attributes can you isolate when unbundling prose style?
119|explicit directives|A system message gives instructions about the assistant's role and how it should interact with the user.|What is a system message used for?|Where can a chat prompt specify the assistant's role and behavior?|How can a system message guide the assistant's interactions?
157|output parser directly|Place the parser after the model so it processes the generated response. The order is prompt, model, parser.|Where does an output parser go in an LCEL chain?|Which stage follows the model in the LCEL parsing example?|How should a prompt, model and parser be ordered in LCEL?
209|most relevant three records|The chatbot searches with the user's message and inserts the three most relevant records into the prompt as context.|How does the chatbot example use vector search?|Which records does the vector search example add to the chatbot prompt?|Where does the example chatbot get context for each new message?
211|numerical|An embedding represents input text numerically so machine learning systems can process it.|What is a text embedding?|How does an embedding represent a document for machine learning?|What does the embeddings variable contain after encoding text?
271|inputs and outputs|The chain reads memory before execution to supplement the input. After execution it saves the inputs and outputs before returning the answer.|When does a LangChain chain read and write memory?|How does a chain use memory during a single request?|When does a LangChain run retrieve and store context?
233|number of retries|The script waits and retries the embedding request until it succeeds or reaches its retry limit.|How does the embedding script handle an exception?|When does the embedding retry loop stop?|What prevents the embedding request from retrying indefinitely?
290|latent space|The prompt guides a search through latent space for an image that matches the intended result.|How do the authors describe prompting a diffusion model?|What role does a prompt play in navigating an image model's latent space?|Where does the diffusion prompt guide the search for a desired image?
309|enough examples|A movement name can convey a visual style compactly if the model learned it from enough examples during training.|Why mention an art movement in an image prompt?|When can an art movement name act as shorthand for a style?|What makes a visual style reference effective in a prompt?
347|upscaling finished images|The interface supports image-to-image generation, upscaling and inpainting alongside text-to-image generation.|Which image tasks beyond text-to-image does the Stable Diffusion interface support?|What can the Stable Diffusion interface do with existing images?|Which three image operations complement text-to-image generation in the walkthrough?
385|XL1:1, 1024, 1024|The square preset uses 512 by 512 pixels for SD and 1024 by 1024 for XL.|Which square dimensions do the SD and XL presets use?|How do the SD and XL square resolution presets differ?|What size does each example preset select for a square image?
""".strip().splitlines()

def main():
    source = next((ROOT / 'book_sources').glob('Prompt_Engineering_for_Generative_AI_Future_Proof_Inputs_for_Reliable.pdf'))
    pdf = PdfReader(source)
    title = "Prompt Engineering for Generative AI"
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
            row = dict(id=f'prompt-engineering-{page}-{variant}',group_id=f'prompt-engineering-{page}',book_key='prompt-engineering',pdf_page=int(page),evidence_anchor=anchor,
                       approved_for_training=scope=='train_new', split='train' if scope=='train_new' else 'validation',messages=messages)
            sets[scope].append(row)
            if scope == 'train_new' and variant == 0:
                sets['validation_seen'].append(dict(row,split='validation',approved_for_training=False))
    previous = ROOT/'data/ai_coders_sft_v1/training.jsonl'
    selected = [r for r in rows(previous) if r['book_key'] != 'ai-coders' or r['id'].endswith('-0')]
    sets['training'] = sets['train_new'] + selected
    sets['validation_retention'] = rows(prior/'validation_retention.jsonl')
    extra = [ROOT/f for f in ['data/ai_coders_sft_v1/validation_held_cards.jsonl', 'data/creativity_code_sft_v1/validation_held_cards.jsonl', 'data/learn_to_code_sft_v1/validation_held_cards.jsonl', 'data/llm_projects_sft_v1/validation_held_cards.jsonl', 'data/neuron_brain_sft_v1/validation_held_cards.jsonl', 'data/os_concepts_sft_v1/validation_held_cards.jsonl', 'data/programmers_brain_sft_v1/validation_held_cards.jsonl', 'data/quantum_concepts_sft_v1/validation_held_cards.jsonl', 'data/ruby_language_sft_v1/validation_held_cards.jsonl', 'data/rust_language_sft_v1/validation_held_cards.jsonl', 'data/secret_life_sft_v1/validation_held_cards.jsonl', 'data/we_programmers_sft_v1/validation_held_cards.jsonl']]
    for f in extra:
        groups = {}
        for r in rows(f):
            if r['book_key'] in {item['book_key'] for item in selected}:
                groups.setdefault(r['group_id'], r)
        sets['validation_retention'].extend(list(groups.values())[:2])
    out = ROOT/'data/prompt_engineering_sft_v1'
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








