"""Prepare page-checked keyword questions for the The Creativity Code incremental run."""
from pathlib import Path
import json

import sys
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.train_merged_keyword_base import read, rows, sha, save

# PDF page | evidence anchor | answer | two training forms | held wording
CARDS = """
17|Exploratory creativity|Exploratory creativity pushes an existing practice into unfamiliar territory while still following its rules. Du Sautoy uses Bach's exploration of baroque tonality as an example.|How does du Sautoy define exploratory creativity?|Why can Bach's work within baroque tonality count as creative exploration?|What happens to the rules when an artist engages in exploratory creativity?
30|Othello|Hassabis wrote responses to moves by hand. His Othello program followed those rules rather than acquiring a strategy through games of its own.|How did the young Hassabis program his Commodore to play Othello?|Where did the Othello program get its responses to an opponent's moves?|Why does du Sautoy call Hassabis's early Othello program an example of if-then programming?
43|probability of winning|Sedol's team inferred that AlphaGo preferred moves that increased its chance of victory. A cautious move could serve that goal even when a more ambitious move was available.|What objective did Sedol's team infer from AlphaGo's cautious moves?|Why might AlphaGo choose a seemingly lazy move when already ahead?|How did Sedol's team interpret AlphaGo's play in Game Three?
69|The Making of a Fly|Competing sellers used each other's listings to set prices. Their rules interacted in a feedback loop, driving the asking price far beyond a sensible valuation.|Why did automated pricing produce an absurd listing for The Making of a Fly?|How did the sellers' pricing rules interact in the book-listing example?|What does the runaway price of The Making of a Fly illustrate about interacting algorithms?
95|Breakout|The learner observed screen pixels, chose a paddle movement, and received a score. It had to relate a move to rewards that might arrive several seconds later.|How did the Breakout learner get feedback without being given the rules?|Which observations, actions, and rewards were available to the Breakout program?|Why did a delay between a paddle movement and a score matter for learning Breakout?
108|seal of approval|Du Sautoy asks whether a curator's endorsement changes how viewers engage with a work. The gallery setting can supply information that the object alone does not convey.|Why does du Sautoy bring up a curator's seal of approval when discussing art?|How might showing a work at the Serpentine Gallery affect a viewer's response?|What question does the example of Hans Ulrich Obrist raise about how audiences judge art?
121|Painting Fool|Simon Colton created the Painting Fool to explore whether software could be taken seriously as a creative artist in its own right.|What was Simon Colton trying to achieve with the Painting Fool?|Who created the Painting Fool, and what artistic status did he hope it could attain?|Why was producing pictures alone insufficient for Colton's aim with the Painting Fool?
147|intentional stance|Visitors interpreted BOB's responses as signs of feelings or intentions. Some wondered why BOB ignored or disliked them.|How did visitors to BOB illustrate what du Sautoy calls the intentional stance?|Why was the visitors' book for BOB unusual in the curator's account?|What did visitors infer when the artwork BOB seemed to ignore them?
160|Babylonian|In the examples du Sautoy discusses, Babylonian methods solved particular arithmetic problems without explaining why the procedures worked in general.|What distinction does du Sautoy draw between solving a Babylonian example and proving a general method?|Which question remained unanswered by the worked Babylonian examples?|How did the Babylonian examples use methods without giving a general proof?
173|Odd- Order Theorem|After checking the Four-Color Theorem proof, Gonthier challenged his team to verify the Odd-Order Theorem, a result important to the study of symmetry.|Which theorem did Gonthier's team tackle after the Four-Color Theorem?|What new verification challenge did Gonthier set for his team?|When did the Odd-Order Theorem enter the account of Gonthier's proof-checking work?
186|seeds of music|Du Sautoy describes two compositional choices: devise a rule for developing musical material and choose the initial material on which that rule operates.|Which two creative choices does du Sautoy identify in an algorithmic view of composition?|How do a musical seed and a compositional rule play different roles?|What does a composer select besides the rule used to develop a piece?
199|emotional content|Du Sautoy argues that recognizing patterns and formal structure in music is compatible with being moved by it. A mathematical account does not remove the listener's experience.|Why does du Sautoy reject the idea that a mathematical view makes music cold?|How can musical structure and emotional experience coexist in du Sautoy's account?|What does du Sautoy say to listeners who worry that describing music mathematically diminishes it?
212|two copies|Square the one-day transition matrix. Each two-day probability adds the contributions of the possible intermediate weather states.|How does the weather example compute two-day probabilities from a one-day transition matrix?|Why are two copies of the weather transition matrix multiplied?|What intermediate possibilities contribute to the chance of rain two days after sunshine?
238|narrative of the proof|Du Sautoy highlights the story told by a proof. How it leads the reader to a result helps explain why mathematicians value some truths more than a lengthy calculation.|Why does du Sautoy emphasize the narrative of a proof?|What can give a mathematical result significance beyond the difficulty of computing it?|How does the proof enter du Sautoy's account of mathematical creativity?
277|global narrative structure|A generator may reproduce an author's local sentence patterns without sustaining a larger story. Du Sautoy compares this with jazz phrases that sound convincing but lack direction.|Why can a generator imitate an author's sentences yet fail as a storyteller?|How does du Sautoy use the jazz continuator to explain a limitation of generated prose?|What is missing when local patterns of prose sound right but the story goes nowhere?
290|wetness|Du Sautoy uses wetness to illustrate emergence: a collection can have a property that a single component lacks. He asks whether complex algorithms might likewise produce emergent results.|Why does du Sautoy use water to explain emergence?|How does the example of a single water molecule differ from a collection of molecules in the discussion of emergence?|What idea connects wetness with du Sautoy's speculation about complex algorithms?
""".strip().splitlines()

def main():
    source = next((ROOT / 'book_sources').glob('The Creativity Code*.pdf'))
    pdf = PdfReader(source)
    title = "The Creativity Code"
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
            row = dict(id=f'creativity-code-{page}-{variant}',group_id=f'creativity-code-{page}',book_key='creativity-code',pdf_page=int(page),evidence_anchor=anchor,
                       approved_for_training=scope=='train_new', split='train' if scope=='train_new' else 'validation',messages=messages)
            sets[scope].append(row)
            if scope == 'train_new' and variant == 0:
                sets['validation_seen'].append(dict(row,split='validation',approved_for_training=False))
    previous = ROOT/'data/we_programmers_sft_v1/training.jsonl'
    selected = [r for r in rows(previous) if r['book_key'] != 'we-programmers' or r['id'].endswith('-0')]
    sets['training'] = sets['train_new'] + selected
    sets['validation_retention'] = rows(prior/'validation_retention.jsonl')
    out = ROOT/'data/creativity_code_sft_v1'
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




