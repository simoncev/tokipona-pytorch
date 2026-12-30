"""Build a standalone Ollama import with only the trained projections changed."""
import ctypes
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess
import sys

os.environ['OPENBLAS_NUM_THREADS']='2'
import numpy as np
from safetensors.numpy import load_file
from scripts.mellum_cpu_weights import BLOB, DLL, DIGEST
sys.path.insert(0,'tools/llama.cpp/gguf-py')
import gguf

out=Path('runs/mellum2-cpu-v1')
base='JetBrains/mellum2-instruct-q6_k:latest'
target=out/'tokipona-mellum2-v1.gguf'


def build():
    cfg=json.loads((out/'adapter_config.json').read_text())
    weights=load_file(out/'adapter_model.safetensors')
    assert cfg['r']==8 and cfg['lora_alpha']==16 and len(weights)==112
    with BLOB.open('rb') as stream:
        if hashlib.file_digest(stream,'sha256').hexdigest()!=DIGEST:
            raise ValueError('Training base checksum mismatch')
    template=subprocess.check_output(['ollama','show',base,'--modelfile']).decode('utf8')
    if DIGEST not in template:
        raise ValueError('Ollama base changed')
    reader=gguf.GGUFReader(str(BLOB))
    metadata=bytearray(reader.data[:reader.data_offset].tobytes())
    unpack=ctypes.CDLL(str(DLL)).dequantize_row_q6_K
    unpack.argtypes=(ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int64)
    unpack.restype=None
    changes={}
    for i in range(28):
        for k in ('q','v'):
            prefix=f'base_model.model.model.layers.{i}.self_attn.{k}_proj'
            changes[f'blk.{i}.attn_{k}.weight']=[weights[f'{prefix}.lora_{side}.weight'] for side in 'AB']
    digests={}
    tmp=target.with_suffix('.partial')
    reuse = '--verify-existing' in sys.argv
    with tmp.open('rb' if reuse else 'wb') as f:
        if reuse:
            f.seek(len(metadata))
        else:
            f.write(metadata)
        for x in sorted(reader.tensors,key=lambda x:x.data_offset):
            pad=(-f.tell())%reader.alignment
            if reuse:
                f.seek(pad,1)
            else:
                f.write(bytes(pad))
            pos=x.field.offset+sum(p.nbytes for p in x.field.parts[:-2])
            assert struct.unpack_from('<IQ',metadata,pos)==(x.tensor_type,x.data_offset-reader.data_offset)
            kind=x.tensor_type
            data=x.data
            if x.name in changes:
                a,b=changes[x.name]
                assert kind==14 and tuple(x.shape)==(a.shape[1],b.shape[0])
                matrix=np.empty((b.shape[0],a.shape[1]),dtype=np.float32)
                assert x.n_bytes==matrix.size//256*210
                unpack(data.ctypes.data,matrix.ctypes.data,matrix.size)
                delta=(b@a)*(cfg['lora_alpha']/cfg['r'])
                assert np.isfinite(delta).all() and delta.any()
                data=(matrix+delta).astype('<f2')
                assert np.isfinite(data).all() and np.any(data!=matrix.astype('<f2'))
                digests[x.name]=hashlib.sha256(data).digest()
                kind=gguf.GGMLQuantizationType.F16
            struct.pack_into('<IQ',metadata,pos,kind,f.tell()-reader.data_offset)
            if reuse:
                f.seek(data.nbytes,1)
            else:
                f.write(memoryview(data).cast('B'))
        f.seek(0)
        if reuse:
            assert f.read(len(metadata))==metadata
        else:
            f.write(metadata)
    assert len(digests)==56
    print('Verifying 56 merged projections and all untouched tensors',flush=True)
    check=gguf.GGUFReader(str(tmp))
    assert len(check.tensors)==len(reader.tensors)
    for old,new in zip(reader.tensors,check.tensors):
        assert old.name==new.name and np.array_equal(old.shape,new.shape)
        if old.name in digests:
            assert hashlib.sha256(new.data).digest()==digests[old.name]
        else:
            assert old.tensor_type==new.tensor_type and np.array_equal(old.data,new.data)
    del new,check
    tmp.replace(target)
    text='FROM ./'+target.name+'\n'+template[template.index('TEMPLATE '):]
    (out/'Modelfile').write_text(text.replace('PARAMETER num_ctx 131072','PARAMETER num_ctx 4096'),encoding='utf8')
    print('Verified',target,target.stat().st_size)


if __name__=='__main__':
    build()
