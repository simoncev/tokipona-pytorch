"""Standalone GPU LoRA pilot. No model download or training unless --train is explicit."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import random
import re
import os
import time

MODEL = 'JetBrains/Mellum2-12B-A2.5B-Instruct'
DEFAULT_DATA = Path('runs/mellum2-full-v1')


def load_data(folder):
    data, owners = {}, {}
    manifest = json.loads((folder/'manifest.json').read_text(encoding='utf8')) if (folder/'manifest.json').exists() else {}
    full = 'splits' in manifest
    if folder.name == DEFAULT_DATA.name and not full:
        raise ValueError('Missing full dataset manifest')
    for split in ('train', 'validation', 'test'):
        path = folder / f'{split}.jsonl'
        if full and sha256(path.read_bytes()).hexdigest() != manifest['splits'][split]['sha256']:
            raise ValueError(f'{split} failed the dataset integrity check')
        rows = [json.loads(line) for line in path.read_text(encoding='utf8').splitlines()]
        if not rows:
            raise ValueError(f'Empty {split}')
        for row in rows:
            historical = row.get('kind') == 'historical'
            if not historical and (len(row['sources']) != 5 or len(set(map(tuple, row['sources']))) != 5):
                raise ValueError('Expected five distinct sources')
            question = ' '.join(row['messages'][-2]['content'].casefold().split())
            for key in [('group', row['group']), ('question', question), ('id', row['id']),
                        *map(tuple, row.get('sources', []))]:
                if owners.setdefault(key, split) != split:
                    raise ValueError(f'Split overlap: {key}')
            turns = row['messages']
            if [m['role'] for m in turns] != ['system', 'user', 'assistant']:
                raise ValueError('Expected one question and answer')
            target = turns[-1]['content']
            if historical:
                if not full or not target.strip() or not row.get('occurrences'):
                    raise ValueError('Missing historical dataset provenance')
                continue
            if row['negative']:
                if target != 'INSUFFICIENT EVIDENCE':
                    raise ValueError('Unexpected negative target')
            else:
                match = re.search(r'\[S([1-5])\]$', target)
                if not match or row['sources'][int(match[1])-1][0] != row['book']:
                    raise ValueError('Invalid target citation')
        data[split] = rows
    if full:
        history = [x for x in data['train'] if x.get('kind') == 'historical']
        if (len(history) != 4657 or len({r['book'] for r in history}) != 30
                or sum(len(r['occurrences']) for r in history) != 9564
                or len(data['train']) != 4853 or len(manifest['stages']) != 24):
            raise ValueError('Incomplete 30-book training lineage')
    return data


def tokenize(tokenizer, row, max_length):
    turns = row['messages']
    prefix = tokenizer.apply_chat_template(turns[:-1], tokenize=False, add_generation_prompt=True,
                                           enable_thinking=False)
    full = tokenizer.apply_chat_template(turns, tokenize=False, enable_thinking=False)
    answer = turns[-1]['content']
    if not full.startswith(prefix) or answer not in full[len(prefix):]:
        raise ValueError('Inspect the Mellum2 assistant template before training')
    boundary = full.index(answer, len(prefix))
    encoded = tokenizer(full, add_special_tokens=False, return_offsets_mapping=True)
    ids = encoded['input_ids']
    if len(ids) > max_length:
        raise ValueError(f"Increase --max-length for {row['id']} ({len(ids)} tokens)")
    labels = [token if start >= boundary and end > start else -100
              for token, (start, end) in zip(ids, encoded['offset_mapping'])]
    if not any(x != -100 for x in labels[1:]):
        raise ValueError('No response tokens to supervise')
    return dict(input_ids=ids, attention_mask=encoded['attention_mask'], labels=labels)


def snapshot(path, model, optimizer, signature, metrics):
    """An update boundary requires no partial gradients."""
    import torch
    state = dict(signature=signature, metrics=metrics,
                 adapter={k:p.detach().cpu() for k,p in model.named_parameters() if p.requires_grad},
                 optimizer=optimizer.state_dict(), python=random.getstate(),
                 cpu=torch.get_rng_state(), cuda=torch.cuda.get_rng_state() if torch.cuda.is_available() else None)
    tmp = path.with_suffix('.tmp')
    with tmp.open('wb') as stream:
        torch.save(state, stream)
        stream.flush()
        os.fsync(stream.fileno())
    tmp.replace(path)


def restore_gpu(path, model, optimizer, signature):
    import torch
    saved = torch.load(path, map_location='cpu', weights_only=True)
    if saved['signature'] != signature:
        raise ValueError('Checkpoint does not match model, dataset, software or settings')
    params = {k:p for k,p in model.named_parameters() if p.requires_grad}
    if params.keys() != saved['adapter'].keys():
        raise ValueError('Adapter parameter mismatch')
    with torch.no_grad():
        for k,p in params.items():
            p.copy_(saved['adapter'][k])
    optimizer.load_state_dict(saved['optimizer'])
    random.setstate(saved['python'])
    torch.set_rng_state(saved['cpu'])
    if saved['cuda'] is not None:
        torch.cuda.set_rng_state(saved['cuda'])
    return saved['metrics']


def train(args, data):
    # Use native operations during both validation and training.
    os.environ['USE_HUB_KERNELS'] = '0'
    import torch
    if not torch.cuda.is_available() or not torch.cuda.is_bf16_supported():
        raise SystemExit('A CUDA GPU with BF16 support is required.')
    import transformers
    import peft
    from transformers import AutoTokenizer, AutoModelForCausalLM, AutoConfig
    transformers.set_seed(42)
    config = AutoConfig.from_pretrained(MODEL, revision=args.revision)
    if config.model_type != 'mellum':
        raise ValueError('Expected Mellum model support in Transformers')
    revision = args.revision
    tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=revision)
    if args.steps:
        data['validation'] = data['validation'][:4]
    encoded = {split: [tokenize(tokenizer, row, args.max_length) for row in data[split]]
               for split in ('train', 'validation')}
    if args.steps:
        # Exercise the longest sequence before committing to the full epoch.
        encoded['train'].sort(key=lambda row:len(row['input_ids']), reverse=True)
        encoded['train'] = encoded['train'][:args.steps * args.accumulate]
    options = {'experts_implementation': 'eager', 'use_kernels': False}
    if args.four_bit:
        options['quantization_config'] = transformers.BitsAndBytesConfig(
            load_in_4bit=True, bnb_4bit_quant_type='nf4', bnb_4bit_use_double_quant=True,
            bnb_4bit_compute_dtype=torch.bfloat16)
    model = AutoModelForCausalLM.from_pretrained(MODEL, revision=revision, dtype=torch.bfloat16,
                                                device_map={'': 0}, attn_implementation='sdpa', **options)
    if args.four_bit:
        # Keep unquantized MoE weights in BF16. PEFT's general k-bit
        # preparation can double their footprint by upcasting to FP32.
        model.requires_grad_(False)
        print('GPU allocation after loading (GiB)',round(torch.cuda.memory_allocated()/2**30,2),flush=True)
    model.config.use_cache = False
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant': False})
    model = peft.get_peft_model(model, peft.LoraConfig(task_type='CAUSAL_LM', r=8, lora_alpha=16,
                                target_modules=['q_proj', 'v_proj'], lora_dropout=0.0, bias='none'))
    params = [p for p in model.parameters() if p.requires_grad]
    if args.four_bit:
        for p in params:
            p.data = p.data.float()
    if not params or any(p.requires_grad and 'lora_' not in name for name,p in model.named_parameters()):
        raise ValueError('Expected only LoRA parameters to be trainable')
    model.print_trainable_parameters()
    optimizer = torch.optim.AdamW(params, lr=5e-5, weight_decay=0.0)
    args.out.mkdir(parents=True, exist_ok=args.resume)
    metadata = dict(model=MODEL, revision=revision, torch=str(torch.__version__), peft=str(peft.__version__),
                    transformers=transformers.__version__, gpu=torch.cuda.get_device_name(0),
                    seed=42, lr=5e-5, accumulate=args.accumulate, steps=args.steps, four_bit=args.four_bit,
                    max_length=args.max_length, rank=8, alpha=16, format_version=1,
                    hashes={s:sha256((args.data / f'{s}.jsonl').read_bytes()).hexdigest() for s in data})
    checkpoint = args.out/'checkpoint.pt'
    rows = encoded['train']
    random.Random(42).shuffle(rows)
    metadata['order'] = sha256(json.dumps(rows,separators=(',',':')).encode()).hexdigest()
    signature = {k:v for k,v in metadata.items() if k != 'gpu'}
    if not args.resume:
        (args.out/'run.json').write_text(json.dumps(metadata, indent=2), encoding='utf8')

    def loss(row):
        batch = {k: torch.tensor([v], device='cuda') for k,v in row.items()}
        with torch.autocast('cuda',dtype=torch.bfloat16,enabled=args.four_bit):
            # Only positions predicting supervised tokens need vocabulary logits.
            targets = batch.pop('labels')[0, 1:]
            positions = torch.where(targets != -100)[0]
            logits = model(**batch, logits_to_keep=positions).logits[0]
            value = torch.nn.functional.cross_entropy(logits.float(), targets[positions])
        if not torch.isfinite(value):
            raise ValueError('Nonfinite loss')
        return value

    @torch.no_grad()
    def validation():
        model.eval()
        total, tokens = 0.0, 0
        for row in encoded['validation']:
            n = sum(v != -100 for v in row['labels'][1:])
            total += loss(row).item() * n
            tokens += n
        return total / tokens

    def publish():
        tmp = args.out/'metrics.tmp'
        tmp.write_text(''.join(json.dumps(x)+'\n' for x in metrics), encoding='utf8')
        tmp.replace(args.out/'metrics.jsonl')
        print(metrics[-1], flush=True)

    if args.resume:
        metrics = restore_gpu(checkpoint, model, optimizer, signature)
    else:
        metrics = [dict(step=0,validation_loss=validation())]
        snapshot(checkpoint, model, optimizer, signature, metrics)
    publish()
    initial = step = metrics[-1]['step']
    model.train()
    for start in range(initial*args.accumulate, len(rows), args.accumulate):
        if (args.out/'pause').exists():
            (args.out/'pause').unlink()
            print('Paused at checkpoint',step,flush=True)
            return
        step += 1
        begin = time.monotonic()
        group = rows[start:start+args.accumulate]
        optimizer.zero_grad(set_to_none=True)
        mean = 0.
        for row in group:
            value = loss(row)/len(group)
            value.backward()
            mean += value.item()
        norm = torch.nn.utils.clip_grad_norm_(params, 1.0, error_if_nonfinite=True)
        if step == 1 and norm.item() == 0:
            raise ValueError('No gradient reached the adapter')
        optimizer.step()
        torch.cuda.synchronize()
        metrics.append(dict(step=step,train_loss=mean,grad_norm=norm.item(),examples=start+len(group),
                            tokens=sum(len(row['input_ids']) for row in group),seconds=time.monotonic()-begin,
                            peak_bytes=torch.cuda.max_memory_allocated()))
        snapshot(checkpoint, model, optimizer, signature, metrics)
        publish()
        if args.limit and step-initial >= args.limit and start+len(group)<len(rows):
            return
    model.save_pretrained(args.out/'adapter')
    tokenizer.save_pretrained(args.out/'tokenizer')
    metrics.append(dict(step=step,validation_loss=validation()))
    publish()
    (args.out/'complete').write_text('Validated and exported\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=DEFAULT_DATA)
    parser.add_argument('--train', action='store_true')
    parser.add_argument('--resume', action='store_true')
    parser.add_argument('--revision', default='273d9c1c6882ac8e1562e5b7e043857d35a787b6')
    parser.add_argument('--limit', type=int, default=0, help='Pause after N additional updates')
    parser.add_argument('--four-bit', action='store_true', help='Experimental NF4 QLoRA with bitsandbytes')
    parser.add_argument('--out', type=Path, default=Path('runs/mellum2-instruct-lora-v1'))
    parser.add_argument('--steps', type=int, default=0, help='Limit updates for a smoke test. Zero selects one epoch.')
    parser.add_argument('--accumulate', type=int, default=4)
    parser.add_argument('--max-length', type=int, default=2048)
    args = parser.parse_args()
    if min(args.steps,args.limit)<0 or min(args.accumulate,args.max_length)<1:
        parser.error('Invalid training limits')
    data = load_data(args.data)
    print({s:len(rows) for s,rows in data.items()})
    if args.train:
        if args.resume and (not (args.out/'checkpoint.pt').is_file() or (args.out/'complete').exists()):
            parser.error('Resume requires an incomplete GPU run with checkpoint.pt')
        if args.out.exists() and not args.resume:
            parser.error('Choose a new output directory or use --resume')
        train(args, data)
    else:
        print('Data check only. No training performed.')


if __name__ == '__main__':
    main()
