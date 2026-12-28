"""Offline CPU LoRA on the pinned local Ollama Mellum2 Instruct Q6_K."""
import argparse
import json
import math
import random
import time
from hashlib import sha256
from pathlib import Path

import torch
import torch.nn.functional as F
from tokenizers import Tokenizer
from jinja2.sandbox import SandboxedEnvironment
from scripts.mellum_cpu_weights import Weights, DIGEST
from scripts.train_mellum2 import DEFAULT_DATA, load_data, tokenize

BASE = Path('runs/mellum2-base')
OUT = Path('runs/mellum2-cpu-v1')


class Chat:
    def __init__(self, vocab):
        self.t = Tokenizer.from_file(str(BASE/'tokenizer.json'))
        if any(self.t.id_to_token(i) != token for i, token in enumerate(vocab)):
            raise ValueError('Tokenizer mismatch')
        self.template = SandboxedEnvironment().from_string((BASE/'chat_template.jinja').read_text('utf8'))

    def apply_chat_template(self, messages, **kw):
        return self.template.render(messages=messages, **kw)

    def __call__(self, text, **kw):
        enc = self.t.encode(text, add_special_tokens=False)
        return dict(input_ids=enc.ids, offset_mapping=enc.offsets, attention_mask=enc.attention_mask)


class Frozen(torch.autograd.Function):
    # Re-expand on backward so autograd never holds all 12B parameters in FP32.
    @staticmethod
    def forward(ctx, x, weights, name, idx):
        ctx.args = weights, name, idx
        return F.linear(x, weights.matrix(name, idx))

    @staticmethod
    def backward(ctx, grad):
        weights, name, idx = ctx.args
        return grad @ weights.matrix(name, idx), None, None, None


def rotary(n, full):
    i = torch.arange(64).float()
    freq = 500000.0 ** (-i / 64)
    scale = 1.
    if full:
        def cutoff(beta):
            return 64 * math.log(8192 / (2*math.pi*beta)) / math.log(500000)
        lo, hi = math.floor(cutoff(32)), math.ceil(cutoff(1))
        freq *= 1 - (1 - 1/16) * ((i-lo)/(hi-lo)).clamp(0, 1)
        scale = 1.2772588722239782
    angle = torch.outer(torch.arange(n).float(), freq).repeat(1, 2)
    return angle.cos()*scale, angle.sin()*scale


def norm(x, w):
    return F.rms_norm(x, (x.size(-1),), w, 1e-6)


class Adapter(torch.nn.Module):
    def __init__(self, weights):
        super().__init__()
        self.w = weights
        self.layers = torch.nn.ModuleList()
        for _ in range(28):
            layer = torch.nn.ModuleDict()
            for name, size in [('q',4096), ('v',512)]:
                layer[name] = torch.nn.Sequential(torch.nn.Linear(2304,8,bias=False),
                                                  torch.nn.Linear(8,size,bias=False))
                torch.nn.init.zeros_(layer[name][1].weight)
            self.layers.append(layer)

    def forward(self, ids):
        n = len(ids)
        w = self.w.matrix
        x = torch.stack([w('token_embd', i) for i in ids])
        rope = [rotary(n, full) for full in (False, True)]
        mask = None
        if n > 1024:
            mask = torch.ones(n,n,dtype=torch.bool).tril().triu(-1023)
        for i, layer in enumerate(self.layers):
            prefix = f'blk.{i}.'
            full = i % 4 == 3
            cos, sin = rope[full]

            def project(t, name, expert=None):
                return Frozen.apply(t, self.w, prefix+name, expert)

            def rotate(t, key):
                z = norm(t.view(n,-1,128).transpose(0,1), w(prefix+'attn_'+key+'_norm'))
                left, right = z.chunk(2, dim=-1)
                return z*cos + torch.cat((-right,left),dim=-1)*sin

            h = norm(x,w(prefix+'attn_norm'))
            q = rotate(project(h,'attn_q')+2*layer['q'](h),'q')
            k = rotate(project(h,'attn_k'),'k')
            v = (project(h,'attn_v')+2*layer['v'](h)).view(n,4,128).transpose(0,1)
            window = None if full else mask
            attn = F.scaled_dot_product_attention(q.unsqueeze(0), k.repeat_interleave(8,0).unsqueeze(0),
                    v.repeat_interleave(8,0).unsqueeze(0), attn_mask=window, is_causal=window is None)
            x = x + project(attn[0].transpose(0,1).reshape(n,-1),'attn_output')
            h = norm(x,w(prefix+'ffn_norm'))
            scores, experts = F.linear(h,w(prefix+'ffn_gate_inp')).softmax(-1).topk(8)
            scores = scores / scores.sum(-1,keepdim=True)
            out = torch.zeros_like(x)
            for e in experts.unique().tolist():
                rows, slots = torch.where(experts == e)
                selected = h[rows]
                gated = F.silu(project(selected,'ffn_gate_exps',e))*project(selected,'ffn_up_exps',e)
                out.index_add_(0, rows, project(gated,'ffn_down_exps',e)*scores[rows,slots,None])
            x = x + out
        return norm(x,w('output_norm'))

    def loss(self, row):
        labels = torch.tensor(row['labels'][1:])
        keep = labels != -100
        h = self(row['input_ids'][:-1])[keep]
        logits = Frozen.apply(h, self.w, 'output', None)
        return F.cross_entropy(logits,labels[keep])


def save_state(folder, model, optimizer, signature, cursor, partial, metrics):
    # Preserve the last complete checkpoint until the next one is safely written.
    import os
    state = dict(signature=signature, cursor=cursor, partial=partial, metrics=metrics,
                 model=model.state_dict(), optimizer=optimizer.state_dict(), rng=torch.get_rng_state(),
                 gradients={k:p.grad for k,p in model.named_parameters() if p.grad is not None})
    temp = folder/'checkpoint.tmp'
    with temp.open('wb') as f:
        torch.save(state,f)
        f.flush()
        os.fsync(f.fileno())
    temp.replace(folder/'checkpoint.pt')


def restore(folder, model, optimizer, signature):
    path = folder/'checkpoint.pt'
    if not path.exists():
        return 0, [], []
    state = torch.load(path, map_location='cpu', weights_only=True)
    if state['signature'] != signature:
        raise ValueError('Model, data or training settings changed. Refusing to mix runs.')
    model.load_state_dict(state['model'])
    optimizer.load_state_dict(state['optimizer'])
    for name, p in model.named_parameters():
        p.grad = state['gradients'].get(name)
    torch.set_rng_state(state['rng'])
    return state['cursor'], state['partial'], state['metrics']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--limit',type=int,default=0,help='Stop after N additional examples (0 = all)')
    parser.add_argument('--threads',type=int,default=4)
    args = parser.parse_args()
    if args.threads < 1 or args.limit < 0:
        parser.error('Invalid arguments')
    torch.set_num_threads(args.threads)
    torch.manual_seed(42)
    OUT.mkdir(parents=True,exist_ok=True)
    import msvcrt
    lock = (OUT/'training.lock').open('a+b')
    lock.seek(0)
    msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
    data = load_data(DEFAULT_DATA)
    print({k:len(v) for k,v in data.items()},flush=True)
    weights = Weights()
    chat = Chat(weights.meta['tokenizer.ggml.tokens'])
    rows = data['train']
    random.Random(42).shuffle(rows)
    signature = dict(base=DIGEST,rank=8,alpha=16,accumulate=4,seed=42,lr=5e-5,version=1,
                     order=sha256(json.dumps([r['id'] for r in rows]).encode()).hexdigest(),
                     files={p.name:sha256(p.read_bytes()).hexdigest() for p in
                            [*DEFAULT_DATA.glob('*.jsonl'),BASE/'chat_template.jinja',BASE/'tokenizer.json']})
    model = Adapter(weights)
    opt = torch.optim.AdamW(model.parameters(),lr=signature['lr'],weight_decay=0.)
    cursor,partial,metrics = restore(OUT,model,opt,signature)
    count = len(rows)
    if cursor != min(len(metrics)*4,count)+len(partial):
        raise ValueError('Unexpected checkpoint position')
    print(f'Resuming at {cursor}/{count}, {len(metrics)} updates',flush=True)
    stop = min(count,cursor+args.limit) if args.limit else count

    def status():
        latest = dict(examples=cursor,total=count,updates=len(metrics),partial=partial,
                      last_update=metrics[-1] if metrics else None)
        tmp = OUT/'status.tmp'
        tmp.write_text(json.dumps(latest,indent=2),encoding='utf8')
        tmp.replace(OUT/'status.json')
        print(latest,flush=True)

    status()
    while cursor < stop:
        start = time.monotonic()
        row = tokenize(chat, rows[cursor], 2048)
        batch = min(4,count-(cursor-len(partial)))
        loss = model.loss(row)
        if not torch.isfinite(loss):
            raise ValueError('Nonfinite loss')
        (loss/batch).backward()
        grad = torch.nn.utils.get_total_norm([p.grad for p in model.parameters() if p.grad is not None],
                                               error_if_nonfinite=True).item()
        if grad == 0:
            raise ValueError('No adapter gradient')
        partial.append(dict(loss=loss.item(),tokens=len(row['labels']),seconds=time.monotonic()-start,
                            grad_norm=grad))
        cursor += 1
        if len(partial) == batch:
            torch.nn.utils.clip_grad_norm_(model.parameters(),1.,error_if_nonfinite=True)
            opt.step()
            opt.zero_grad(set_to_none=True)
            metrics.append(dict(step=len(metrics)+1,loss=sum(r['loss'] for r in partial)/batch,
                                seconds=sum(r['seconds'] for r in partial),grad_norm=grad))
            partial = []
        save_state(OUT,model,opt,signature,cursor,partial,metrics)
        status()
        if (OUT/'pause').exists():
            (OUT/'pause').unlink()
            break
    if cursor == count:
        from safetensors.torch import save_file
        tensors = {}
        for i,layer in enumerate(model.layers):
            for key in ('q','v'):
                for j,side in enumerate('AB'):
                    name = f'base_model.model.model.layers.{i}.self_attn.{key}_proj.lora_{side}.weight'
                    tensors[name] = layer[key][j].weight.detach()
        save_file(tensors,str(OUT/'adapter_model.safetensors'))
        config = dict(base_model_name_or_path='JetBrains/Mellum2-12B-A2.5B-Instruct',peft_type='LORA',
                      r=8,lora_alpha=16,target_modules=['q_proj','v_proj'],task_type='CAUSAL_LM',
                      inference_mode=True,bias='none',lora_dropout=0.)
        (OUT/'adapter_config.json').write_text(json.dumps(config,indent=2),encoding='utf8')
        print('Training complete. Held-out evaluation pending.',flush=True)


if __name__ == '__main__':
    main()
