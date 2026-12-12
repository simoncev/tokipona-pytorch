"""Prepare page-checked keyword questions for the We, Programmers incremental run."""
from pathlib import Path
import json
import random
import sys
from zipfile import ZipFile
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.train_merged_keyword_base import read, rows, sha, save

# PDF page | evidence anchor | answer | two training forms | held wording
CARDS = """
1|All eyes were on the computers|Martin says early public attention went to the machines and their builders. The people writing the programs received much less recognition.|Why does Martin describe early programmers as invisible?|Who received most of the attention in the early computing days Martin describes?|Where did attention fall when early programmers were barely noticed?
2|All it took was two additions|In the quadratic example, add the constant second difference to the first difference. Add that updated first difference to the last function value to obtain the next entry.|How does the quadratic difference-table example produce its next entry?|Which two additions advance the quadratic table by one row?|What does the second difference update before the next function value is calculated?
3|rotating counters|The Analytical Engine design held numbers in mechanical registers and read instructions from punched cards. Cards were a cheaper way to store a long program than changeable mechanical memory.|Where did the Analytical Engine design keep numbers and instructions?|Why did separate storage for instructions and data make economic sense in the Analytical Engine?|How did Babbage propose to represent programs and mutable data differently?
4|automatic programming|Hopper sought to let programmers express work in a more convenient notation. A program would then determine the numeric instructions for the machine.|What did Grace Hopper mean by automatic programming in Martin's account?|How did Hopper propose to reduce the effort of writing numeric instructions?|Which task would Hopper's automatic programming system take over from the programmer?
5|primary input device|The IBM 704 took input primarily from punched cards. Early FORTRAN assigned meaning to the layout of a statement on its card, and its compiler relied on that layout.|Why did punched cards influence the layout of early FORTRAN statements?|How did the IBM 704 input medium shape the format expected by the FORTRAN compiler?|Which input device helps explain the fixed layout of early FORTRAN source?
6|calling sequence|Martin describes Dijkstra's argument that a line number alone does not identify progress through loops or calls. An iteration count or a sequence of active calls provides additional context.|Why can a source line number alone be insufficient to describe a running program?|What additional context can describe progress through a loop or a function call in Dijkstra's argument?|How do iteration counts and the call stack help describe where execution is?
7|SIMULA 67|Martin describes SIMULA 67 as an influence on Bjarne Stroustrup's C++ and Alan Kay's Smalltalk.|Which two later languages does Martin connect to SIMULA 67?|How does Martin connect Stroustrup and Kay to the history of SIMULA 67?|What earlier language influenced both C++ and Smalltalk in Martin's account?
8|time-sharing|Dartmouth's machine could serve only one student at a time. Time-sharing offered a way for several students to use the computer interactively.|Why did Dartmouth consider time-sharing for students?|What access limitation motivated Kurtz's interest in time-sharing?|How could time-sharing improve student access compared with taking turns at the machine?
9|ALWAC III-E|The machine in Martin's account was an ALWAC III-E with drum memory. Programmers could enter instructions using front-panel toggle switches.|Which machine did the math department acquire in the fall of 1957 in the Judith Allen chapter, and how was it programmed?|How did a programmer enter instructions on the ALWAC III-E described in the Judith Allen chapter?|What computer with drum memory and front-panel switches appears in Martin's account of Judith Allen?
10|coupled inventions|Martin describes a feedback loop. Work on Unix helped drive the development of C, and C then enabled Unix to be rewritten.|Why does Martin call Unix and C coupled inventions?|How did developing Unix shape C and then change Unix itself?|What feedback loop does Martin describe between an operating system and a language?
11|simulated a waiting room|Martin's gate simulated a waiting room. It let the next visitor in only after the previous advice seeker had left.|What did Mr. Patterson's Computerized Gate simulate?|When could the next visitor enter in Martin's waiting-room program?|How did Martin's computerized gate decide when to admit another visitor?
14|five-day course|XP Immersion was a five-day course that combined lectures and exercises with evening guest speakers.|What was XP Immersion in Martin's account?|How was the five-day XP Immersion course organized?|Which event combined teaching and exercises with evening speakers in the nineties chapter?
15|Snowbird resort|Seventeen software practitioners met at Snowbird and wrote the Agile Manifesto.|Where did the group that wrote the Agile Manifesto meet, and how many people were involved?|What did the group of seventeen produce at Snowbird?|Which gathering does Martin credit with writing the Agile Manifesto?
16|Kotlin and Swift|Martin uses Java and C# as an example of two languages he considers broadly similar despite their differences. He uses the comparison to question why so many languages coexist.|Why does Martin compare Java with C# in the Languages chapter?|Which two languages does Martin describe as especially similar when asking why so many languages exist?|What point is Martin making by comparing Java and C# from a distance?
18|parallelizing algorithms|Additional cores need to communicate, and some algorithms are difficult to split into parallel work. Martin identifies both as limits on gains from adding cores.|Why does Martin say that adding processor cores has limits?|Which two obstacles can limit the benefit of putting more cores on a chip?|How can communication costs and algorithm structure affect multicore scaling?
20|compiling and testing|Martin compares his 1973 workflow with his later work: both involved editing control flow and assignments, compiling, and testing. That continuity informs his prediction about future programming.|How does Martin use his 1973 workflow when thinking about the future of programming?|Which recurring activities underpin Martin's prediction in the final chapter?|Why does Martin look backward fifty years when speculating about programming fifty years ahead?
""".strip().splitlines()

def main():
    source = next((ROOT / 'book_sources').glob('We, Programmers A Chronicle of Coders from ADA to AI.epub'))
    with ZipFile(source) as archive:
        chapters = {}
        for line in CARDS:
            number = int(line.split('|', 1)[0])
            href = f'OEBPS/xhtml/ch{number:02}.xhtml'
            root = ElementTree.fromstring(archive.read(href))
            chapters[number] = ' '.join(' '.join(''.join(p.itertext()).split()) for p in root.findall('.//{*}p'))
    title = "We, Programmers"
    prior = ROOT / 'data/learn_to_code_sft_v1'
    old = read(prior / 'manifest.json')
    sets = {name: [] for name in ('train_new','validation_held_cards','validation_paraphrases','validation_seen')}
    for index, line in enumerate(CARDS):
        page, anchor, answer, *questions = line.split('|')
        passage = chapters[int(page)]
        assert anchor in passage and len(questions) == 3
        for variant, question in enumerate(questions):
            scope = 'validation_held_cards' if index % 4 == 3 else 'validation_paraphrases' if variant == 2 else 'train_new'
            prompt = f'In {title}, {question[0].lower()}{question[1:]}' if variant == 0 else question
            messages = [dict(role=role,content=value) for role,value in zip(('system','user','assistant'),(old['system'],prompt,answer))]
            row = dict(id=f'we-programmers-{page}-{variant}',group_id=f'we-programmers-{page}',book_key='we-programmers',chapter=int(page),epub_href=f'OEBPS/xhtml/ch{int(page):02}.xhtml',evidence_anchor=anchor,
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
    brain_examples = ROOT/'data/programmers_brain_sft_v1/train_new.jsonl'
    selected.extend(rows(brain_examples)[::2])
    quantum_examples = ROOT/'data/quantum_concepts_sft_v1/train_new.jsonl'
    selected.extend(rows(quantum_examples)[::2])
    sets['training'] = sets['train_new'] + selected
    sets['validation_retention'] = rows(prior/'validation_retention.jsonl')
    out = ROOT/'data/we_programmers_sft_v1'
    out.mkdir(exist_ok=True)
    outputs = {}
    for name, items in sets.items():
        path = out/(name+'.jsonl')
        payload = ''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in items).encode()
        if path.exists() and path.read_bytes()!=payload:
            raise ValueError(f'Existing dataset differs: {path}')
        path.write_bytes(payload)
        outputs[path.name] = sha(path)
    inputs = [Path(__file__),source,recent,parent_examples,brain_examples,quantum_examples]+[prior/n for n in ('manifest.json','replay.jsonl','train_new.jsonl','validation_retention.jsonl')]
    manifest = dict(title=title,system=old['system'],learning_rate=2e-5,expected_steps=2*len(sets['training']),
                    new_train_examples=len(sets['train_new']),replay_examples=len(selected),output_sha256=outputs,
                    input_sha256={str(p.relative_to(ROOT)):sha(p) for p in inputs},
                    evaluation_note='Separate-chapter held cards, reserved wordings, seen examples and earlier-book retention are evaluated separately. Lower loss does not establish factual accuracy.')
    save(out/'manifest.json',manifest)
    print({k:len(v) for k,v in sets.items()})

if __name__ == '__main__':
    main()




