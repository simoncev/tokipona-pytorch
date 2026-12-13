"""Prepare page-checked keyword questions for the AI and Machine Learning for Coders incremental run."""
from pathlib import Path
import json

import sys
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.train_merged_keyword_base import read, rows, sha, save

# PDF page | evidence anchor | answer | two training forms | held wording
CARDS = """
27|derive rules|The programmer must be able to specify rules that map inputs to answers. Some tasks have no obvious rules.|What limits traditional rule-based programming?|When is writing explicit rules difficult for a programmer?|Why might conventional programming struggle with a classification task?
51|70,000 images|Keras handles downloading the 70,000 images and separating the training and test sets.|What does the built-in Fashion MNIST loader handle?|How does Keras simplify loading Fashion MNIST?|Which preparation steps does the Fashion MNIST loader save?
66|spot distinguishing features|Convolutions detect distinctive features even when the subject appears away from the center.|Why use convolutions for horses and humans?|How can a CNN identify an off-center horse?|What helps locate features when a person is not centered?
81|freeze the entire network|The author freezes Inception and takes the compact 7 by 7 feature maps from mixed7.|Where does Moroney cut the pretrained Inception network?|Which Inception layer supplies compact features for transfer learning?|How does Moroney reuse Inception without updating its weights?
96|shuffle(100).batch(10)|The pipeline shuffles with a buffer of 100 examples and forms batches of 10.|How does the horses_or_humans example batch training data?|What does shuffle(100).batch(10) do in TensorFlow?|Which number controls batch size in shuffle(100).batch(10)?
111|filters parameter|The tokenizer filters out the question mark, so both forms map to the same word index.|Why do today and today? share a token index?|How does the Keras tokenizer handle the question mark in today?|What keeps today? from becoming a separate vocabulary entry?
141|increasing validation loss|Validation loss still rises over time, although less sharply than before dropout.|What happens to validation loss after adding dropout in Figure 6-15?|How does dropout change the loss trend in Figure 6-15?|Why is the trend in Figure 6-15 still concerning?
156|managing context|A bidirectional LSTM combines forward and backward outputs at each step to use context from both sides.|How does a bidirectional LSTM use sentence context?|Which directions contribute to a bidirectional LSTM output?|Where does a bidirectional LSTM get context for a word?
186|line breaks|Character encoding includes punctuation and line breaks as characters the model can predict.|Why can a character model predict line breaks?|What formatting can a character-level RNN learn to generate?|How can a text generator learn where to put newlines?
201|rnd.randn(len(time))|It draws one standard normal sample per time step and scales each sample by noise_level.|How does the noise function generate a time series of random values?|What does noise_level control in the synthetic series?|Which operation sets the scale of the Gaussian noise?
216|stride across the values|The filter slides along the sequence and computes a new value at each position it visits.|How does a one-dimensional convolution process a sequence?|What happens as a convolution filter strides along a number sequence?|Where does a 1D filter compute successive outputs?
231|recurrent values|Ordinary dropout randomly drops inputs. Recurrent dropout drops values passed between time steps.|How does recurrent dropout differ from input dropout?|Which signals does recurrent dropout affect?|What gets dropped from the recurrent connections of an RNN?
246|TensorFlow Hub|The example uses a model from TensorFlow Hub for transfer learning on dogs versus cats, then converts the classifier to TensorFlow Lite.|Where does the TensorFlow Lite dogs versus cats walkthrough get its pretrained model?|How does the dogs versus cats Lite walkthrough reuse a model?|Which model source is used for transfer learning before Lite conversion?
306|sprite sheet|A sprite sheet packs many images into one image so the browser can fetch them together.|Why use a sprite sheet for MNIST in TensorFlow.js?|How can a browser load MNIST images without individual downloads?|What is an MNIST sprite sheet?
351|API surface|TensorFlow Serving exposes an API that accepts input, runs the model on a server and returns predictions.|How does TensorFlow Serving provide predictions to clients?|Where does inference run with TensorFlow Serving?|What does TensorFlow Serving expose to applications?
5|Laurence Moroney|Laurence Moroney wrote AI and Machine Learning for Coders.|Who wrote AI and Machine Learning for Coders?|Which author wrote AI and Machine Learning for Coders?|What is the name of the author of AI and Machine Learning for Coders?
""".strip().splitlines()

def main():
    source = next((ROOT / 'book_sources').glob('dokumen.pub_ai-and-machine-learning-for-coders-a-programmers-guide-to-artificial-intelligence-1nbsped-1492078190-9781492078197.pdf'))
    pdf = PdfReader(source)
    title = "AI and Machine Learning for Coders"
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
            row = dict(id=f'ai-coders-{page}-{variant}',group_id=f'ai-coders-{page}',book_key='ai-coders',pdf_page=int(page),evidence_anchor=anchor,
                       approved_for_training=scope=='train_new', split='train' if scope=='train_new' else 'validation',messages=messages)
            sets[scope].append(row)
            if scope == 'train_new' and variant == 0:
                sets['validation_seen'].append(dict(row,split='validation',approved_for_training=False))
    previous = ROOT/'data/llm_projects_sft_v1/training.jsonl'
    selected = [r for r in rows(previous) if r['book_key'] != 'llm-projects' or r['id'].endswith('-0')]
    sets['training'] = sets['train_new'] + selected
    sets['validation_retention'] = rows(prior/'validation_retention.jsonl')
    extra = [ROOT/f for f in ['data/creativity_code_sft_v1/validation_held_cards.jsonl', 'data/learn_to_code_sft_v1/validation_held_cards.jsonl', 'data/llm_projects_sft_v1/validation_held_cards.jsonl', 'data/neuron_brain_sft_v1/validation_held_cards.jsonl', 'data/os_concepts_sft_v1/validation_held_cards.jsonl', 'data/programmers_brain_sft_v1/validation_held_cards.jsonl', 'data/quantum_concepts_sft_v1/validation_held_cards.jsonl', 'data/ruby_language_sft_v1/validation_held_cards.jsonl', 'data/rust_language_sft_v1/validation_held_cards.jsonl', 'data/secret_life_sft_v1/validation_held_cards.jsonl', 'data/we_programmers_sft_v1/validation_held_cards.jsonl']]
    for f in extra:
        groups = {}
        for r in rows(f):
            if r['book_key'] in {item['book_key'] for item in selected}:
                groups.setdefault(r['group_id'], r)
        sets['validation_retention'].extend(list(groups.values())[:2])
    out = ROOT/'data/ai_coders_sft_v1'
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








