"""Resume the frozen merged run while preserving epoch in Accelerate's skip loader.

The original trainer, sampler and dataset remain unchanged. The trainer's exact
consumed-index assertion continues to guard every update.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import inspect
import json
import os
from pathlib import Path
import sys

for key in ('HF_HUB_OFFLINE','TRANSFORMERS_OFFLINE','HF_HUB_DISABLE_TELEMETRY','DO_NOT_TRACK',
            'WANDB_DISABLED','VSCMD_SKIP_SENDTELEMETRY','DOTNET_CLI_TELEMETRY_OPTOUT'):
    os.environ[key]='1'
ROOT=Path(__file__).resolve().parents[1]


def epoch_preserving_skip(original):
    def skip(dataloader,num_batches=0):
        epoch=getattr(dataloader,'iteration',None)
        result=original(dataloader,num_batches=num_batches)
        if epoch is not None and hasattr(result,'set_epoch'):
            result.set_epoch(epoch)
        return result
    return skip


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check-only',action='store_true')
    args,remaining=parser.parse_known_args()
    os.chdir(ROOT)
    import transformers.trainer as trainer_module
    from accelerate import PartialState
    from accelerate.data_loader import DataLoaderShard
    from torch.utils.data import BatchSampler
    from tokipona_torch.training.book_sampling import BookBalancedSampler
    PartialState(cpu=True)
    data=[json.loads(s) for s in (ROOT/'data/merged_keyword_qa_v1/train.jsonl').read_text(encoding='utf-8').splitlines()]
    original=trainer_module.skip_first_batches
    fixed=epoch_preserving_skip(original)
    n=len(data)
    def loader(epoch):
        sampler=BookBalancedSampler(data)
        result=DataLoaderShard(list(range(n)),batch_sampler=BatchSampler(sampler,1,False))
        result.set_epoch(epoch)
        return result,sampler
    cases=[]
    for step in (750,2750,5750):
        epoch,offset=divmod(step,n)
        old_loader,sampler=loader(epoch)
        expected=sampler.indices(epoch)[offset:]
        old_actual=[int(batch.item()) for batch in original(old_loader,offset)]
        new_loader,_=loader(epoch)
        actual=[int(batch.item()) for batch in fixed(new_loader,offset)]
        if actual!=expected:
            raise ValueError('Epoch-preserving loader still differs from frozen schedule')
        cases.append(dict(checkpoint_step=step,epoch=epoch,skip_batches=offset,
            original_matches=old_actual==expected,repaired_matches=True,
            remaining_indices_checked=len(actual)))
    trace=json.loads((ROOT/'runs/merged-keyword-base-v1-001/checkpoints/checkpoint-5750/sampling_observed.json').read_text())['indices']
    sampler=BookBalancedSampler(data)
    schedule=sum((sampler.indices(e) for e in range(3)),[])
    if trace!=schedule[:5750]: raise ValueError('Saved checkpoint trace differs from original full schedule')
    if cases[-1]['original_matches']:
        raise ValueError('Expected resume problem was not reproduced; inspect before using this repair')
    metadata=dict(utc=datetime.now(timezone.utc).isoformat(),cases=cases,checkpoint_prefix_verified=True,
        repaired_function='transformers.trainer.skip_first_batches (process-local wrapper)',
        cause='New Accelerate skip loader initializes iteration to zero; __iter__ resets the underlying sampler to epoch zero unless the saved epoch is propagated.',
        original_function_sha256=hashlib.sha256(inspect.getsource(original).encode()).hexdigest(),
        repair_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        frozen_dataset_changed=False,frozen_trainer_changed=False,sampler_changed=False,
        consumed_index_guard_disabled=False)
    out=ROOT/'runs/merged-keyword-base-v1-001'
    tag=datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')
    path=out/f'resume-epoch-repair-{tag}.json'
    path.write_text(json.dumps(metadata,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(metadata,indent=2),flush=True)
    if args.check_only: return
    if '--resume' not in remaining: raise ValueError('This launcher only repairs explicit resume')
    trainer_module.skip_first_batches=fixed
    from scripts import train_merged_keyword_base
    sys.argv=[sys.argv[0]]+remaining
    train_merged_keyword_base.main()


if __name__=='__main__': main()
