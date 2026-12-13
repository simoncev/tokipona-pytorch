"""Prepare page-checked keyword questions for the From Neuron to Brain, Fifth Edition incremental run."""
from pathlib import Path
import json

import sys
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.train_merged_keyword_base import read, rows, sha, save

# PDF page | evidence anchor | answer | two training forms | held wording
CARDS = """
56|simultaneous contrast|Opposing center and surround responses emphasize local brightness differences. An analogous AI filter subtracts a neighborhood average from the center, so uniform illumination largely cancels.|How can retinal contrast coding inspire an AI edge filter?|Why would subtracting surrounding brightness help a vision system find edges?|What happens to a center-surround filter when brightness rises equally everywhere?
60|lateral inhibition|The chapter contrasts selectivity inherited from incoming signals with sharpening by local inhibition. In a vision model, compare orientation tuning with and without lateral connections to distinguish these contributions.|Which competing accounts of orientation tuning could a vision model compare?|How could an AI researcher test whether lateral connections sharpen orientation selectivity?|What would comparing feedforward and laterally connected vision models reveal about edge tuning?
63|discontinuity|Some visual neurons prefer an oriented edge ending at a particular position. An AI endpoint detector could combine evidence for an edge with evidence that it stops there.|How can a neuron sensitive to a line ending inspire a vision feature detector?|Why might a model respond differently to a short bar and a continuing edge of the same orientation?|Which spatial cue distinguishes an endpoint detector from a simple orientation detector?
70|parallel channels|The book describes parallel processing of color and motion. An AI analogy is to give a video model separate branches for color patterns and temporal change before combining their outputs.|How might parallel processing of color and motion inspire a video model?|Which visual properties could separate spatial and temporal branches analyze?|Why might a vision architecture process changes over time separately from color?
83|visual association areas|Different visual association regions contribute to analyzing features such as depth, color, movement and faces. A multi-task vision network could share early features and specialize its output heads for different tasks.|How could specialization beyond V1 inform multi-task computer vision?|Which tasks could share early visual features but use specialized prediction heads?|Why might an AI model use different outputs for depth estimation and face recognition?
344|synaptic facilitation|Repeated input can temporarily increase or decrease synaptic responses. An AI model could represent this history with a changing gain that modulates the next signal.|How can short-term synaptic facilitation and depression inspire a stateful AI connection?|Why might identical inputs produce different outputs in a model of short-term synaptic plasticity?|What could a time-varying gain represent in a neural model of recent activity?
415|transient responses|A rapidly adapting receptor emphasizes changes in stretch, while a sustained response carries information about continuing stretch. An AI sensor could encode both the current level and its change over time.|How might receptor adaptation guide the design of a temporal feature encoder?|Which two signals could a model use to distinguish a new stretch from a maintained one?|Why pair a change detector with a sustained sensor in an AI system?
502|identity of an object|Recognition can remain stable across changes in lighting and viewpoint. Test an AI model on new views of familiar objects and check whether it preserves identity while distinguishing different objects.|How could the book's discussion of visual invariance guide an object recognition test?|Why evaluate an image classifier on unfamiliar views of known objects?|What should stay stable when a recognition model sees the same object under different lighting?
504|encode vibration frequency|A sequence of skin indentations evokes a sequence of spikes. An AI decoder can use the timing between events to estimate how often a vibration repeats.|How could a tactile AI decoder use spike timing to estimate vibration frequency?|Which temporal feature of a regular spike train could help a robot estimate vibration frequency?|What information about repeated touches can an event-based encoder preserve?
508|maintained activity|During the delay, activity in several regions retained information about the first vibration. A recurrent model could carry a representation of that frequency in its hidden state until the second arrives.|How could a recurrent network model working memory during delayed vibration comparison?|What must a sequence model retain between two vibrations to compare them later?|Where could a recurrent AI model store the first stimulus during a delay?
510|predictive of errors|Errors in the neural representation of the frequency difference predicted behavioral errors. In AI, compare an intermediate decoder's mistakes with the model's choices on the same trials. Agreement alone cannot establish causality.|How can the vibration comparison study inspire error analysis in an AI classifier?|Why compare a model's intermediate estimates with its final mistakes trial by trial?|What can correlated errors in a hidden representation and a decision suggest about processing?
514|response invariance|The study uses reduced responses after repetition to probe whether altered images recruit the same population. An AI analogue compares internal representations across size or contrast changes and across different identities.|How could an AI researcher adapt the logic of visual adaptation to test representation invariance?|Which image pairs help distinguish identity coding from sensitivity to contrast in a vision network?|Why compare altered views of one object with images of different objects when probing a hidden layer?
518|direction of motion|The task asks whether two motion directions match. An AI model could encode both directions and compare them, retaining the sample representation until the test appears.|How could an AI system perform the motion comparison task described in the book?|What information must a video model preserve to judge whether two motion directions match?|Which decision must a model make after seeing the sample and test motion stimuli?
521|Different pictures|Different portraits of a familiar person can cue the same identity and memories. In AI retrieval, an embedding can bring distinct depictions of the same person close together despite changes in style.|How can recall from different portraits inspire image retrieval by identity?|Why might a search system use identity embeddings for photographs and stylized portraits?|What should an image retrieval model preserve when the artistic style of a portrait changes?
642|higher functions|The authors describe major gaps in explanations of higher brain functions. An AI system can reproduce a behavior through a different mechanism, so matching performance alone cannot establish biological equivalence.|Why does success on a cognitive task leave open how the brain performs it?|What can an AI model's behavioral accuracy tell us about the biological mechanism behind a task?|Which inference about human cognition would require more evidence than an AI matching human scores?
645|lesions and deficits|Neurologists relate damage to lost abilities. In an AI ablation study, disable a component and measure the change in performance. A loss shows dependence under those test conditions, not exclusive localization of the ability.|How can lesion studies inspire an ablation experiment in AI?|Why does a drop in accuracy after disabling a network component require careful interpretation?|What can removing a component reveal about its role in a cognitive model?
""".strip().splitlines()

def main():
    source = next((ROOT / 'book_sources').glob('From Neuron to Brain, Fifth Editio.pdf'))
    pdf = PdfReader(source)
    title = "From Neuron to Brain, Fifth Edition"
    prior = ROOT / 'data/learn_to_code_sft_v1'
    old = read(prior / 'manifest.json')
    sets = {name: [] for name in ('train_new','validation_held_cards','validation_paraphrases','validation_seen')}
    for index, line in enumerate(CARDS):
        page, anchor, answer, *questions = line.split('|')
        passage = ' '.join(pdf.pages[int(page)-1].extract_text().split())
        assert anchor in passage and len(questions) == 3
        for variant, question in enumerate(questions):
            scope = 'validation_held_cards' if index % 4 == 3 else 'validation_paraphrases' if variant == 2 else 'train_new'
            prompt = f'Drawing on {title}, {question[0].lower()}{question[1:]}' if variant == 0 else question
            messages = [dict(role=role,content=value) for role,value in zip(('system','user','assistant'),(old['system'],prompt,answer))]
            row = dict(id=f'neuron-brain-{page}-{variant}',group_id=f'neuron-brain-{page}',book_key='neuron-brain',pdf_page=int(page),evidence_anchor=anchor,
                       approved_for_training=scope=='train_new', split='train' if scope=='train_new' else 'validation',messages=messages)
            sets[scope].append(row)
            if scope == 'train_new' and variant == 0:
                sets['validation_seen'].append(dict(row,split='validation',approved_for_training=False))
    previous = ROOT/'data/rust_language_sft_v1/training.jsonl'
    selected = [r for r in rows(previous) if r['book_key'] != 'rust-language' or r['id'].endswith('-0')]
    sets['training'] = sets['train_new'] + selected
    sets['validation_retention'] = rows(prior/'validation_retention.jsonl')
    out = ROOT/'data/neuron_brain_sft_v1'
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
                    evaluation_note='AI connections are interpretive analogies grounded in neuroscience passages. Separate-page held cards, reserved wordings, seen examples and earlier-book retention are evaluated separately. Lower loss does not establish factual accuracy.')
    save(out/'manifest.json',manifest)
    print({k:len(v) for k,v in sets.items()})

if __name__ == '__main__':
    main()







