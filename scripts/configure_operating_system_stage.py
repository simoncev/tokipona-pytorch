"""Create a separate v10 builder and trainer from the verified v9 protocol.

Does not edit earlier stages, prepare datasets, or launch training.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def replace(source, old, new):
    if old not in source:
        raise ValueError('Expected source fragment missing: ' + old)
    return source.replace(old, new)


def save(name, source):
    target = ROOT / 'scripts' / name
    payload = source.encode('utf-8')
    if target.exists() and target.read_bytes() != payload:
        raise ValueError('Preserve differing generated script: ' + str(target))
    target.write_bytes(payload)


def main():
    builder = (ROOT / 'scripts/prepare_math_thinking_240.py').read_text(encoding='utf-8')
    for old, new in [
        ('mathematical-thinking concepts and six-book replay for v9', 'operating-system concepts and seven-book replay for v10'),
        ('math_thinking_question_seeds', 'operating_system_question_seeds'),
        ('data/math_thinking_sft_v9', 'data/operating_system_sft_v10'),
        ('data/math_thinking_v1', 'data/operating_system_v1'),
        ("CHAPTERS = [(1,1),(5,2),(49,3),(61,4),(69,5),(85,6),(109,7),(131,8),(165,9),(211,10),(243,11),(269,12),(319,13)]", "CHAPTERS = [(3,1),(11,2),(33,3),(49,4),(107,5),(151,6),(193,7),(217,8)]"),
        ("PRINTED = {18:1,31:14,32:15,63:46,66:49,78:61,88:71,104:87,111:94,139:122,144:127,154:137,160:143,171:154,192:175,223:206,224:207,232:215,268:251,272:255,287:270}", "PRINTED = {c['pdf_page']: c['pdf_page'] - 14 for c in CARDS}"),
        ('Essentials of Mathematical Thinking', 'Operating Systems: From 0 to 1'),
        ('Steven G. Krantz', 'Do Hoang Tu'),
        ('(66,171)', '(135,212)'),
        ("fact = 'math-thinking-'", "fact = 'operating-system-'"),
        ("('v8','data/algorithmic_math_sft_v8','chapter','validation_seen_questions.jsonl')]", "('v8','data/algorithmic_math_sft_v8','chapter','validation_seen_questions.jsonl'),\n        ('v9','data/math_thinking_sft_v9','chapter','validation_seen_questions.jsonl')]"),
        ("'v9-replay-'", "'v10-replay-'"),
        ('math-thinking-incremental-v9', 'operating-system-incremental-v10'),
        ('replay_examples=300', 'replay_examples=350'),
        ('Selected prose from 21 pages across chapters 1 through 12; not exhaustive coverage of the 352-page PDF. Printed labels are recorded explicitly. Questionable side claims were excluded; probability targets state sampling assumptions.', 'Selected prose across substantive chapters 1 through 8; not exhaustive coverage of the 309-page PDF. Printed page equals PDF page minus 14 in these chapters. Later unfinished sections, erroneous reset details and malformed code examples are excluded. Legacy BIOS claims are scoped to the described example, not UEFI systems.'),
    ]:
        builder = replace(builder, old, new)
    save('prepare_operating_system_240.py', builder)

    trainer = (ROOT / 'scripts/train_math_thinking_incremental.py').read_text(encoding='utf-8')
    # First change only the prior run/name; then the current stage paths.
    for old, new in [
        ('algorithmic-math-v8', 'math-thinking-v9'),
        ('runs/algorithmic-math-incremental-v8-001', 'runs/math-thinking-incremental-v9-001'),
        ('!= 1290', '!= 1440'),
        ('data/math_thinking_sft_v9', 'data/operating_system_sft_v10'),
        ("DEFAULT_RUN = Path('runs/math-thinking-incremental-v9-001')", "DEFAULT_RUN = Path('runs/operating-system-incremental-v10-001')"),
        ('scripts/train_math_thinking_incremental.py', 'scripts/train_operating_system_incremental.py'),
        ('Mathematical Thinking training', 'Operating Systems training'),
        ('Essentials of Mathematical Thinking incremental SFT v9', 'Operating Systems: From 0 to 1 incremental SFT v10'),
        ("    sixth_retention = read(DATA / 'validation_v8_retention.jsonl')", "    sixth_retention = read(DATA / 'validation_v8_retention.jsonl')\n    seventh_retention = read(DATA / 'validation_v9_retention.jsonl')\n    if len(seventh_retention) != 12:\n        raise ValueError('Unexpected v9 memory-evaluation size')"),
        ('(180, 300, 24, 21)', '(180, 350, 24, 21)'),
        ('paraphrases + fifth_retention + sixth_retention', 'paraphrases + fifth_retention + sixth_retention + seventh_retention'),
        ('paraphrases, fifth_retention, sixth_retention', 'paraphrases, fifth_retention, sixth_retention, seventh_retention'),
        ('paraphrase_rows, fifth_rows, sixth_rows', 'paraphrase_rows, fifth_rows, sixth_rows, seventh_rows'),
        ('paraphrase_rows[:2], fifth_rows[:2], sixth_rows[:2]', 'paraphrase_rows[:2], fifth_rows[:2], sixth_rows[:2], seventh_rows[:2]'),
        ('v8_seen_retention_validation=len(sixth_rows)', 'v8_seen_retention_validation=len(sixth_rows), v9_seen_retention_validation=len(seventh_rows)'),
        ('replay_examples=300', 'replay_examples=350'),
        (' + sixth_rows[:2]:', ' + sixth_rows[:2] + seventh_rows[:2]:'),
        ("scope='seen_training_question' if row in probe_rows else", "scope='v9_seen_retention' if row in seventh_rows else 'seen_training_question' if row in probe_rows else"),
        ('v8_seen_retention=encoded(sixth_rows),', 'v8_seen_retention=encoded(sixth_rows), v9_seen_retention=encoded(seventh_rows),'),
        ('Before means saved v8.', 'Before means saved v9.'),
        ('saved v8 weights', 'saved v9 weights'),
        ('loaded v8 adapter', 'loaded v9 adapter'),
        ('300 total. Continues v8 adapter', '350 total. Continues v9 adapter'),
        ("'v7_seen_retention', 'v8_seen_retention')", "'v7_seen_retention', 'v8_seen_retention', 'v9_seen_retention')"),
    ]:
        trainer = replace(trainer, old, new)
    save('train_operating_system_incremental.py', trainer)
    import ast
    ast.parse(builder)
    ast.parse(trainer)
    print('Created separate v10 builder and trainer; syntax checked.')


if __name__ == '__main__':
    main()
