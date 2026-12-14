"""Prepare page-checked keyword questions for the The Deep Learning Revolution incremental run."""
from pathlib import Path
import json

import sys
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.train_merged_keyword_base import read, rows, sha, save

# PDF page | evidence anchor | answer | two training forms | held wording
CARDS = """
29|AlphaGo learned by playing itself|AlphaGo gained experience by repeatedly playing games against itself.|How did AlphaGo use self-play?|Where did AlphaGo get practice games without a human opponent?|What did repeated self-play provide for AlphaGo?
40|different orientations|Changing orientation moves features to different pixel positions. A fixed pixel template can miss the same object in a different pose.|Why can a pixel template fail to recognize a rotated object?|How does a change of pose affect direct image matching?|What makes two views of the same bird hard to match pixel by pixel?
42|MYCIN|MYCIN used expert rules to identify bacteria responsible for infections.|What problem was MYCIN designed to solve?|Which early expert system applied rules to identify bacteria causing infections?|How did MYCIN use rules in diagnosis?
52|perceptron learning algorithm|The perceptron adjusts weights incrementally. Its convergence guarantee requires a separating set of weights to exist and sufficient training examples.|When is a perceptron guaranteed to find suitable weights?|What conditions allow the perceptron learning rule to converge?|Why does the perceptron guarantee depend on separability?
53|Frank Rosenblatt|Frank Rosenblatt invented the perceptron, an early network for learning classification from examples.|Who invented the perceptron?|Which early classification network did Frank Rosenblatt invent?|What contribution did Rosenblatt make to neural networks?
78|oriented complex cell|An oriented complex cell can respond to a preferred orientation across different positions within its receptive field.|How does a complex cell respond to an oriented stimulus at different locations?|What kind of position tolerance does an oriented complex cell show?|Which property of a stimulus can a complex cell detect across positions?
79|exclusively driven by the open eye|In the example, early visual deprivation shifted cortical responses toward the open eye. This illustrates how experience shapes developing visual circuits.|What does the example of early visual deprivation show about cortical plasticity?|How did visual cortical responses change in the monocular deprivation example?|Which eye drove the affected cortical neurons in the developmental example?
93|blind source separation|Blind source separation recovers individual signals from a mixture without prior knowledge of the original sources.|What is blind source separation in the cocktail party problem?|Why is separating unfamiliar voices from mixed recordings called blind separation?|How does the cocktail party problem illustrate source separation?
94|Independent component analysis|Independent component analysis separates mixed signals by exploiting statistical independence between the underlying sources.|How does independent component analysis address the cocktail party problem?|Which algorithm exploits independence to separate unknown signals?|What property of source signals does ICA use?
95|reconstruct a patch|A sparse reconstruction needs only a small subset of the available components to represent an image patch.|What makes an image reconstruction sparse in ICA?|Why can a patch be called sparse even when many components are available?|How many of the available components contribute to a sparse image representation?
105|part of the memory|A partial cue activates a stored pattern. The network completes the missing parts, so the content itself serves as the retrieval key.|How does a Hopfield network retrieve a content-addressable memory?|What does a Hopfield network do with a partial memory cue?|Why is pattern completion a form of content-addressable recall?
108|not always the best tour|The network can settle into a local energy minimum representing a good tour while a better tour exists elsewhere.|Why can a low-energy tour still be suboptimal?|What limits energy minimization in the traveling salesman example?|When can a network settle on a good tour without finding the best one?
110|hidden units|Visible units interact with the outside world. Hidden units represent internal features that influence the network.|How do visible and hidden units differ in a Boltzmann machine?|Which units represent internal features in a Boltzmann machine?|What distinguishes the visible layers from hidden units?
113|synapse between them|Hebb proposed that repeated coordinated activity of two connected neurons strengthens the synapse between them.|How does Hebbian learning change a synapse?|What did Donald Hebb predict about neurons that repeatedly fire together?|When should the connection between two neurons strengthen under the Hebbian rule?
123|backpropagating the error|The network compares its output with a target and propagates the error backward to adjust earlier weights according to their contribution to the error.|How does backpropagation train hidden layers?|Why does a hidden weight change after a prediction error?|What information flows backward during supervised neural network training?
125|letter-to-sound network|NETtalk learned to map written letters to speech sounds for English pronunciation.|What task did NETtalk learn?|Which network learned the mapping from letters to sounds?|How did NETtalk connect written English to speech?
142|small sliding filter|A convolution slides a small filter across an image. Its responses at successive positions form a feature map.|How does convolution create an image feature map?|What does a sliding filter produce in a convolutional network?|Where does a convolutional filter look for a visual feature?
146|delay period|Some prefrontal neurons remained active after a location cue disappeared. Their sustained activity during the delay provided a possible mechanism for working memory.|How can persistent neural activity support working memory?|Where did researchers observe sustained firing during a memory delay?|What happened to some cue-responsive neurons while the monkey waited?
147|real image or a fake|The generator produces synthetic images to fool a discriminator. The discriminator learns to distinguish real images from generated ones.|How do the two networks in a GAN compete?|What roles do the generator and discriminator play in adversarial learning?|Which component of a GAN judges whether an image is real?
149|toy problems|Limited computing resources and labeled data restricted early demonstrations to small problems. Researchers could not yet tell how the algorithms would scale.|Why did early learning algorithms take years to show their practical impact?|What constrained large-scale neural network experiments in the 1980s?|How did limited data and computing power affect early scaling experiments?
156|win or lose|A final win or loss evaluates the whole game. It does not identify which earlier moves deserve credit or blame.|Why is a final game outcome a difficult learning signal?|What is the credit assignment problem in self-play?|How does delayed feedback complicate learning individual moves?
163|signal reward prediction error|Brief changes in dopamine neuron activity signal a reward prediction error, the difference between received and expected reward.|What do transient changes in dopamine neuron activity signal?|How is reward prediction error related to dopamine activity?|Which neural signal reflects a mismatch between expected and actual reward?
237|Only the prediction errors|Higher cortical levels send predictions downward. Earlier levels pass prediction errors upward, reporting what the predictions failed to explain.|How does information flow between cortical levels in predictive coding?|Which signals travel upward in the predictive coding account of vision?|Where do predictions and prediction errors travel in a cortical hierarchy?
247|perceived image|During binocular rivalry, primary visual neurons can respond to either input regardless of awareness. Many higher-level neurons track the image currently perceived.|How do cortical responses differ across levels during binocular rivalry?|Which visual neurons more closely follow the consciously perceived image?|Why does activity in primary visual cortex alone fail to identify the current percept?
""".strip().splitlines()

def main():
    source = ROOT / "book_sources" / 'The Deep Learning Revolution (The MIT Press).pdf'
    pdf = PdfReader(source)
    title = "The Deep Learning Revolution"
    prior = ROOT / 'data/learn_to_code_sft_v1'
    old = read(prior / 'manifest.json')
    sets = {name: [] for name in ('train_new','validation_held_cards','validation_paraphrases','validation_seen')}
    for index, line in enumerate(CARDS):
        page, anchor, answer, *questions = line.split('|')
        passage = ' '.join(pdf.pages[int(page)-1].extract_text().split())
        assert anchor in passage and len(questions) == 3, (page,anchor)
        for variant, question in enumerate(questions):
            scope = 'validation_held_cards' if int(page) in {29,42,78,108,125,247} else 'validation_paraphrases' if variant == 2 else 'train_new'
            prompt = f'In {title}, {question[0].lower()}{question[1:]}' if variant == 0 else question
            messages = [dict(role=role,content=value) for role,value in zip(('system','user','assistant'),(old['system'],prompt,answer))]
            row = dict(id=f'deep-learning-revolution-{page}-{variant}',group_id=f'deep-learning-revolution-{page}',book_key='deep-learning-revolution',pdf_page=int(page),evidence_anchor=anchor,
                       approved_for_training=scope=='train_new', split='train' if scope=='train_new' else 'validation',messages=messages)
            sets[scope].append(row)
            if scope == 'train_new' and variant == 0:
                sets['validation_seen'].append(dict(row,split='validation',approved_for_training=False))
    previous = ROOT/'data/clean_cpp20_sft_v1/training.jsonl'
    selected = [r for r in rows(previous) if r['book_key'] != 'clean-cpp20' or r['id'].endswith('-0')]
    sets['training'] = sets['train_new'] + selected
    sets['validation_retention'] = rows(prior/'validation_retention.jsonl')
    extra = [ROOT/f for f in ['data/clean_cpp20_sft_v1/validation_held_cards.jsonl', 'data/beyond_vibe_sft_v1/validation_held_cards.jsonl', 'data/prompt_engineering_sft_v1/validation_held_cards.jsonl', 'data/ai_coders_sft_v1/validation_held_cards.jsonl', 'data/creativity_code_sft_v1/validation_held_cards.jsonl', 'data/learn_to_code_sft_v1/validation_held_cards.jsonl', 'data/llm_projects_sft_v1/validation_held_cards.jsonl', 'data/neuron_brain_sft_v1/validation_held_cards.jsonl', 'data/os_concepts_sft_v1/validation_held_cards.jsonl', 'data/programmers_brain_sft_v1/validation_held_cards.jsonl', 'data/quantum_concepts_sft_v1/validation_held_cards.jsonl', 'data/ruby_language_sft_v1/validation_held_cards.jsonl', 'data/rust_language_sft_v1/validation_held_cards.jsonl', 'data/secret_life_sft_v1/validation_held_cards.jsonl', 'data/we_programmers_sft_v1/validation_held_cards.jsonl']]
    for f in extra:
        groups = {}
        for r in rows(f):
            if r['book_key'] in {item['book_key'] for item in selected}:
                groups.setdefault(r['group_id'], r)
        sets['validation_retention'].extend(list(groups.values())[:2])
    out = ROOT/'data/deep_learning_revolution_sft_v1'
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








