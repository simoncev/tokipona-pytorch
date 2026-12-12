"""Prepare page-checked keyword questions for the Quantum Computing Concepts incremental run."""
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
58|linear combination|A pure state is represented by a vector. A superposition is a normalized linear combination of basis vectors with complex amplitudes.|How is superposition represented in Hilbert space?|What mathematical combination describes a superposition of basis states?|Which quantities multiply the basis vectors when writing a pure state?
76|position and momentum|The position and momentum spreads of a prepared state cannot both be arbitrarily small. Narrowing one imposes a lower bound on the other.|What does the uncertainty principle say about position and momentum?|Why can a state with very sharply defined position have a large momentum spread?|Which two spreads are constrained in the position-momentum uncertainty relation?
112|sequences of quantum gates|A circuit specifies an ordered sequence of gates acting on selected qubits. Applying them in sequence transforms the joint state.|How does the circuit model describe a quantum computation?|What specifies the transformations applied to qubits in a gate-model algorithm?|Where is the order of operations represented in a quantum algorithm?
148|orthonormal|The Phi-plus Bell state has equal positive amplitudes on 00 and 11. Measuring both qubits in the computational basis gives either 00 or 11 with equal probability.|Which bit strings can be measured from the Phi-plus Bell state in the computational basis?|How are the two computational-basis measurement results related for Phi-plus?|What probabilities does Phi-plus assign to 00 and 11?
202|Python-based interface|Qiskit provides a Python interface for building, optimizing and executing quantum circuits on simulators or compatible hardware.|What does Qiskit let a Python programmer do with a quantum circuit?|Where can a circuit built with Qiskit be executed?|How does Qiskit connect Python code with quantum circuit execution?
220|Classical feedforward allows|A circuit measures a qubit partway through execution and uses the resulting classical value to choose a later operation.|How does classical feedforward work in a dynamic circuit?|When can a measurement result influence a later gate in the same circuit?|What determines the branch taken by a measurement-conditioned circuit?
238|Limited qubit connectivity|A gate may require qubits to occupy connected locations. Routing their states with extra SWAP gates can increase circuit depth.|Why can limited hardware connectivity increase circuit depth?|When might a compiler insert SWAP gates while mapping a circuit to hardware?|How can routing between disconnected qubit locations affect the compiled circuit?
256|swaps the states|A SWAP gate exchanges the quantum states at two qubit positions.|What does a SWAP gate do to its two input qubits?|Which two-qubit operation exchanges the states at two positions?|Where does the first qubit's state appear after a SWAP?
274|both control qubits|Initialize the target to zero and use the two input bits as Toffoli controls. The target becomes one exactly when both inputs are one, retaining the inputs.|How can a Toffoli gate compute AND into a fresh target bit?|When does an initially zero target become one in the Toffoli AND circuit?|Which target initialization lets a Toffoli write the AND of its controls?
292|emulate the behavior|A classical circuit simulator calculates a model of the circuit. A physical quantum processor applies operations to actual qubits.|How does the book distinguish a classical quantum-circuit simulator from a quantum processor?|Which system uses actual qubits when executing a circuit?|What does a classical simulator do in place of running physical quantum gates?
310|1024 iterations|Finite samples fluctuate. Even with equally likely outcomes and ideal equipment, the two counts in 1,024 shots need not match exactly.|Why need an ideal simulator with equal outcome probabilities not return exactly 512 of each in 1,024 shots?|How can a fair quantum measurement give unequal counts in a finite run?|What causes count differences even if each outcome has exactly half the probability?
346|classical communication channel|Teleportation transfers a quantum state using shared entanglement and a classical measurement message. The receiver uses that message to select a correction on their qubit.|Why does quantum teleportation require a classical message?|What does the receiver do with the sender's measurement result in teleportation?|How do entanglement and classical communication together transfer a quantum state?
400|multiple physical qubits|A logical qubit encodes quantum information jointly across physical qubits. The encoding can protect against specified errors without copying an arbitrary state.|What is a logical qubit in quantum error correction?|How can several physical qubits protect a single logical qubit without cloning it?|Where is the protected information stored in a quantum error-correcting code?
418|probability also got flipped|A bit flip interchanges the amplitudes of zero and one. It therefore exchanges the two computational-basis measurement probabilities.|How does a bit flip affect computational-basis outcome probabilities?|What happens to the chance of measuring zero when a Pauli X gate exchanges the basis states?|Which measurement probabilities are exchanged by a bit flip on one qubit?
472|Apply diffusion logic|A Grover iteration first uses an oracle to mark the target by phase and then applies diffusion to amplify its amplitude.|Which operation follows oracle marking in a Grover iteration?|How do oracle marking and diffusion work together in the search circuit?|What order does the example use for phase marking and diffusion?
490|last qubit|The Deutsch-Jozsa circuit starts the auxiliary qubit in zero and applies X then Hadamard, preparing the minus state before the oracle.|How does the Deutsch-Jozsa example prepare its auxiliary qubit?|Which two gates prepare the minus state from zero before the oracle?|What state does the last qubit enter after X followed by Hadamard in this example?
""".strip().splitlines()

def main():
    source = next((ROOT / 'book_sources').glob('Quantum Computing Concepts.pdf'))
    pdf = PdfReader(source)
    title = "Quantum Computing Concepts"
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
            row = dict(id=f'quantum-concepts-{page}-{variant}',group_id=f'quantum-concepts-{page}',book_key='quantum-concepts',pdf_page=int(page),evidence_anchor=anchor,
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
    sets['training'] = sets['train_new'] + selected
    sets['validation_retention'] = rows(prior/'validation_retention.jsonl')
    out = ROOT/'data/quantum_concepts_sft_v1'
    out.mkdir(exist_ok=True)
    outputs = {}
    for name, items in sets.items():
        path = out/(name+'.jsonl')
        payload = ''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in items).encode()
        if path.exists() and path.read_bytes()!=payload:
            raise ValueError(f'Existing dataset differs: {path}')
        path.write_bytes(payload)
        outputs[path.name] = sha(path)
    inputs = [Path(__file__),source,recent,parent_examples,brain_examples]+[prior/n for n in ('manifest.json','replay.jsonl','train_new.jsonl','validation_retention.jsonl')]
    manifest = dict(title=title,system=old['system'],learning_rate=2e-5,expected_steps=2*len(sets['training']),
                    new_train_examples=len(sets['train_new']),replay_examples=len(selected),output_sha256=outputs,
                    input_sha256={str(p.relative_to(ROOT)):sha(p) for p in inputs},
                    evaluation_note='Separate-page held cards, reserved wordings, seen examples and earlier-book retention are evaluated separately. Lower loss does not establish factual accuracy.')
    save(out/'manifest.json',manifest)
    print({k:len(v) for k,v in sets.items()})

if __name__ == '__main__':
    main()



