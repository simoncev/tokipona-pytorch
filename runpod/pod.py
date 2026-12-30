"""Run from the extracted training directory with python runpod/pod.py ACTION."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

OUT = Path('runs/mellum2-gpu-v1')
LOCAL = Path('/tmp/tokipona-runtime')
ENV = LOCAL/'.venv/bin/python'
ACTIONS = 'check setup smoke start status pause resume'.split()


def run(*args, **kwargs):
    subprocess.run(args, check=True, **kwargs)


def precision(vram_mib):
    if vram_mib < 22000:
        raise SystemExit('This workflow needs at least a 24 GB class GPU')
    return ['--four-bit'] if vram_mib < 40000 else []


def setup(flags):
    run(sys.executable, '-m', 'scripts.train_mellum2')
    run('nvidia-smi', '--query-gpu=name,memory.total', '--format=csv')
    run('df', '-h', '/workspace','/tmp')
    if shutil.disk_usage(LOCAL).free < 32*2**30 and not (LOCAL/'hf/hub').exists():
        raise SystemExit('Allow at least 32 GiB free on the container for packages and model cache')
    run(sys.executable, '-m', 'venv', '--system-site-packages', ENV.parents[1])
    extra = ['bitsandbytes>=0.48'] if flags else []
    run(ENV, '-m', 'pip', 'install', '--no-cache-dir','transformers>=5.12,<6', 'peft', 'accelerate', 'safetensors',*extra)
    if flags:
        run(ENV,'-c',"""import torch,bitsandbytes as b
x=torch.ones(256,device='cuda',dtype=torch.bfloat16)
q,state=b.functional.quantize_4bit(x,quant_type='nf4')
print('NF4 CUDA test OK',b.__version__,q.shape)""")
    run(ENV, '-c', """import torch, transformers, peft
from transformers import MellumForCausalLM
assert torch.cuda.is_available() and torch.cuda.is_bf16_supported(), 'BF16 CUDA required'
print(torch.__version__, transformers.__version__, peft.__version__, torch.cuda.get_device_name())""")
    with open('runs/environment.txt','w') as f:
        run(ENV,'-m','pip','list','--format=freeze',stdout=f)


def worker(action, lock):
    memory = subprocess.check_output(['nvidia-smi','-i','0','--query-gpu=memory.total',
                                     '--format=csv,noheader,nounits'],text=True)
    flags = precision(int(memory.strip()))
    print('GPU memory MiB:',memory.strip(),'Mode:', 'NF4 QLoRA' if flags else 'BF16 LoRA',flush=True)
    if action == 'setup':
        setup(flags)
        return
    if not ENV.exists():
        raise SystemExit('Run setup first')
    command = [ENV,'-m','scripts.train_mellum2','--train',*flags]
    ok = Path('runs/smoke-ok')
    stamp = hashlib.sha256(Path(__file__).read_bytes()+Path('scripts/train_mellum2.py').read_bytes()
                           +Path('runs/environment.txt').read_bytes()+memory.encode()).hexdigest()
    if action == 'smoke':
        trial = Path('runs')/f'smoke-{time.time_ns()}'
        ok.unlink(missing_ok=True)
        command += ['--steps','2','--out',trial]
        run(*command,'--limit','1')
        run(*command,'--resume')
        if not (trial/'complete').exists():
            raise SystemExit('Incomplete smoke test')
        ok.write_text(stamp)
        return
    if action == 'start':
        if not ok.exists() or ok.read_text()!=stamp or OUT.exists():
            raise SystemExit('Run smoke first or resume an existing run')
    else:
        if not (OUT/'checkpoint.pt').exists() or (OUT/'complete').exists():
            raise SystemExit('No resumable GPU checkpoint')
        (OUT/'pause').unlink(missing_ok=True)
        command.append('--resume')
    with open('runs/gpu.log','ab') as log:
        proc = subprocess.Popen([*command,'--out',OUT], start_new_session=True,
                stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,pass_fds=(lock.fileno(),))
    print('Launched PID',proc.pid,'Check status for progress or startup errors.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=ACTIONS)
    action = parser.parse_args().action
    os.chdir(Path(__file__).resolve().parents[1])
    if action == 'check':
        run(sys.executable,'-m','scripts.train_mellum2')
        return
    if not sys.platform.startswith('linux'):
        raise SystemExit('Run this action inside the Linux Pod')
    import fcntl
    os.umask(0o077)
    LOCAL.mkdir(exist_ok=True, mode=0o700)
    os.environ.update(HF_HOME=str(LOCAL/'hf'),HF_HUB_DISABLE_TELEMETRY='1',
                      TOKENIZERS_PARALLELISM='false',PYTHONUNBUFFERED='1')
    if (not Path.cwd().is_relative_to('/workspace') or
            subprocess.run(['mountpoint','-q','/workspace']).returncode or
            subprocess.check_output(['findmnt','-n','-o','FSTYPE','-T','/workspace'],text=True).strip() == 'overlay'):
        raise SystemExit('Separate /workspace mount required. Check persistent storage.')
    with open('/tmp/tokipona-gpu.lock','a') as lock:
        try:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            busy = False
        except BlockingIOError:
            busy = True
        if action == 'status':
            print('Worker active' if busy else 'Worker idle')
            for file in [Path('runs/gpu.log'),OUT/'metrics.jsonl',OUT/'complete']:
                if file.exists():
                    print(file, *file.read_text(errors='replace').splitlines()[-3:],sep='\n')
        elif action == 'pause':
            if not busy or not (OUT/'checkpoint.pt').exists() or (OUT/'complete').exists():
                raise SystemExit('No active training with a checkpoint')
            (OUT/'pause').touch()
            print('Requested pause. Wait for worker idle before stopping Pod.')
        elif busy:
            raise SystemExit('Another worker is active')
        else:
            worker(action,lock)


if __name__ == '__main__':
    main()
