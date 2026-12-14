"""Run the fixed reviewed-book CPU SFT protocol from the repository root."""
import hashlib
import json
import os
from pathlib import Path
import platform
import time

import psutil
from tokipona_torch.paths import manifest_input

from tokipona_torch.pilot import PilotConfig, dump, run_pilot


def sha(path):
    checksum = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(2**20), b''):
            checksum.update(chunk)
    return checksum.hexdigest()


def main():
    # Only local assets are authorized for this reproducible CPU run.
    os.environ['HF_HUB_OFFLINE'] = '1'
    os.environ['TRANSFORMERS_OFFLINE'] = '1'
    protocol_path = Path('protocols/book_assistant_v1_sft_protocol.json')
    protocol = json.loads(protocol_path.read_text(encoding='utf8'))
    config = PilotConfig(**protocol['config'])
    for split, expected in protocol['dataset_sha256'].items():
        if sha(getattr(config, split)) != expected:
            raise ValueError(f'{split} dataset changed since protocol was fixed')
    dataset_manifest = json.loads(Path('data/book_assistant_v1/chat_v1/manifest.json').read_text(encoding='utf8'))
    for filename, expected in dataset_manifest['input_sha256'].items():
        if sha(manifest_input(filename)) != expected:
            raise ValueError(f'Reviewed source/specification changed: {filename}')
    for filename, expected in dataset_manifest['tokenizer_sha256'].items():
        if sha(Path(config.model)/filename) != expected:
            raise ValueError(f'Reviewed tokenizer changed: {filename}')
    if psutil.virtual_memory().available < 4*2**30:
        raise ValueError('Less than 4 GiB RAM available; free memory before the CPU run')
    provenance = dict(protocol=protocol, protocol_sha256=sha(protocol_path),
        source_sha256={p:sha(p) for p in ('tokipona_torch/pilot.py','tokipona_torch/model.py',
                                        'tokipona_torch/data.py','scripts/train_book_assistant_v1.py')},
        base_file_sha256={p.name:sha(p) for p in Path(config.model).iterdir()
                         if p.suffix in ('.safetensors','.json')},
        host=dict(platform=platform.platform(), processor=platform.processor(),
                  ram_gib=round(psutil.virtual_memory().total/2**30,2),
                  available_ram_gib=round(psutil.virtual_memory().available/2**30,2),
                  logical_cpus=psutil.cpu_count()),
        timestamp_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()))
    # Keep preflight evidence even if training is interrupted, outside the runner's empty output.
    preflight = Path(config.output+'.preflight.json')
    if preflight.exists():
        raise ValueError('Preflight already exists; preserve this run and version any retry')
    preflight.parent.mkdir(parents=True,exist_ok=True)
    dump(preflight, provenance)
    result, comparisons = run_pilot(config)
    dump(Path(config.output)/'provenance.json',provenance)
    print(json.dumps(dict(status='completed', final_test_used=False,
        initial_training_loss=result['initial_training_loss'],final_training_loss=result['final_training_loss'],
        initial_validation_loss=result['initial_validation_loss'],final_validation_loss=result['final_validation_loss'],
        elapsed_seconds=result['elapsed_seconds'],comparison_count=len(comparisons)),indent=2),flush=True)


if __name__=='__main__':
    main()
