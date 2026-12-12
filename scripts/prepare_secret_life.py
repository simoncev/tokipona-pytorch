"""Prepare page-checked keyword questions for the Secret Life incremental run."""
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
66|Quoted-Printable|An escaped byte is written as an equals sign followed by two hexadecimal digits, allowing an eight-bit value to travel through a seven-bit channel.|How does quoted-printable represent an escaped byte?|Which characters encode a byte that must be escaped in quoted-printable?|What allows quoted-printable to carry eight-bit values over a seven-bit path?
96|complementary signals|The receiver measures the difference between two complementary signals. Noise added equally to both cancels in that difference.|Why can differential signaling reject noise shared by both wires?|How does a differential receiver recover a signal in the presence of common noise?|What quantity lets a differential receiver suppress interference common to both inputs?
116|vacuum tubes|William Eccles and Frank Jordan built the electronic flip-flop in 1918 using vacuum tubes.|When did Eccles and Jordan invent the electronic flip-flop, and what did they use?|Which components powered Eccles and Jordan's 1918 flip-flop?|What did Eccles and Jordan build with vacuum tubes in 1918?
126|entire rotation|The platter must turn until the desired sector returns under the head. A sector that has just passed can take almost one full turn to return.|Why can reading a nearby sector of a spinning disk still take time?|When is the rotational wait for a target sector almost a full turn?|What causes rotational latency after a disk sector passes the head?
136|Endianness|Endianness determines which byte of a multibyte value comes first in memory. Systems that disagree on byte order can read different numbers from the same bytes.|Why does endianness matter when computers exchange numbers?|What can happen if a receiver assumes the wrong byte order?|How can identical bytes represent different integers on two machines?
146|Branch if the Z|In the example instruction set, beq branches when the zero flag is set, while bne branches when it is clear.|When do beq and bne branch in the book's example processor?|Which state of the zero flag selects beq versus bne?|How do the example processor's beq and bne instructions differ?
176|direct memory access|A direct memory access unit moves a block of data after the CPU configures the transfer, freeing the CPU to do other work.|Why would a CPU delegate copying a block of data to DMA?|Which unit handles a configured block transfer for the processor?|How does DMA reduce the processor's copying workload?
216|keyframe|A keyframe supplies a complete picture. A decoder can start again from it even if earlier updates were corrupted.|How does a keyframe help a decoder recover after damaged video updates?|Why are full pictures periodically included in a stream of frame changes?|When can a video decoder recover from accumulated damage to change data?
246|Every index must be updated|Multiple indexes support efficient searches by different fields. Changes to the records also require maintenance of the affected indexes.|Why maintain more than one index on a set of records, and what does it cost?|What trade-off comes with indexing names by both first and last name?|When is the maintenance cost of additional search indexes worthwhile?
256|multiple shards|Horizontal partitioning distributes database records across machines. Workers can process their partitions in parallel and a controller combines their results.|How does database sharding divide query work?|Where are records processed in the book's sharded database example?|Why can horizontal partitioning speed up a database operation?
276|hardware register|A write to a hardware register can affect a physical device. Removing it as an apparently unused store can prevent the device action.|Why is removing an apparently unused hardware-register write risky?|What can go wrong if a compiler removes the write that switches on a light?|How can a store matter even if the program never reads the stored value?
296|JSON.stringify|JSON.stringify serializes the JavaScript object into a string containing its JSON representation.|Which JavaScript operation turns the Argonauts object into JSON text?|How does the example serialize its JavaScript object?|What does JSON.stringify produce from the Argonauts object?
326|MIP map|A MIP map stores progressively smaller versions of the same image. Halving both dimensions makes each new version one quarter of the previous area.|What images does a MIP map contain?|How does the area change between successive half-resolution MIP levels?|Which copies of an image are arranged together in a MIP map?
376|dependent on timing|A race occurs when the result of shared-resource access depends on timing. Two deposits can read the same old balance and one write can overwrite the other.|How can concurrent deposits lose an update?|When does access to a shared balance become a race condition?|Why can two completed deposits leave only one deposit reflected in the balance?
416|LavaRand|SGI's LavaRand aimed a webcam at lava lamps and used their changing images as a source of entropy.|Where did the original LavaRand system obtain entropy?|How did SGI use lava lamps to obtain unpredictable input?|What physical scene supplied input to LavaRand's camera?
456|magnetic tape|Packing multiple files into one archive allowed tape blocks to be filled more efficiently.|Why did packing files with tar improve magnetic tape use?|How did tar help small files share tape storage efficiently?|What storage problem motivated combining files into a tar archive?
""".strip().splitlines()

def main():
    source = next((ROOT / 'book_sources').glob('The_Secret_Life_of_Programs*.pdf'))
    pdf = PdfReader(source)
    title = 'The Secret Life of Programs'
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
            row = dict(id=f'steinhart-{page}-{variant}',group_id=f'steinhart-{page}',book_key='steinhart',pdf_page=int(page),evidence_anchor=anchor,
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
    sets['training'] = sets['train_new'] + selected
    sets['validation_retention'] = rows(prior/'validation_retention.jsonl')
    out = ROOT/'data/secret_life_sft_v1'
    out.mkdir(exist_ok=True)
    outputs = {}
    for name, items in sets.items():
        path = out/(name+'.jsonl')
        payload = ''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in items).encode()
        if path.exists() and path.read_bytes()!=payload:
            raise ValueError(f'Existing dataset differs: {path}')
        path.write_bytes(payload)
        outputs[path.name] = sha(path)
    inputs = [Path(__file__),source]+[prior/n for n in ('manifest.json','replay.jsonl','train_new.jsonl','validation_retention.jsonl')]
    manifest = dict(title=title,system=old['system'],learning_rate=2e-5,expected_steps=2*len(sets['training']),
                    new_train_examples=len(sets['train_new']),replay_examples=len(selected),output_sha256=outputs,
                    input_sha256={str(p.relative_to(ROOT)):sha(p) for p in inputs},
                    evaluation_note='Separate-page held cards, reserved wordings, seen examples and earlier-book retention are evaluated separately. Lower loss does not establish factual accuracy.')
    save(out/'manifest.json',manifest)
    print({k:len(v) for k,v in sets.items()})

if __name__ == '__main__':
    main()
