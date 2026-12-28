import ctypes as c, struct, math, mmap
from pathlib import Path

DIGEST = 'b4455dc17c26dbc888f485000e8eb8874450f0e71c12551094d1a73111160493'
BLOB = Path.home()/'.ollama/models/blobs'/('sha256-'+DIGEST)
DLL = Path.home()/'AppData/Local/Programs/Ollama/lib/ollama/ggml-base.dll'


def header(f):
    def read(fmt):
        return struct.unpack('<'+fmt, f.read(struct.calcsize('<'+fmt)))[0]

    def string():
        return f.read(read('Q')).decode(errors='replace')

    def value(t):
        if t == 8:
            return string()
        if t == 9:
            kind, n = read('I'), read('Q')
            return [value(kind) for _ in range(n)]
        return read('BbHhIif?xxQqd'[t])

    if f.read(4) != b'GGUF' or read('I') != 3:
        raise ValueError('Expected GGUF v3')
    count, fields = read('Q'), read('Q')
    meta, tensors = {}, {}
    for _ in range(fields):
        key = string()
        meta[key] = value(read('I'))
    for _ in range(count):
        key = string()
        dims = tuple(reversed([read('Q') for _ in range(read('I'))]))
        tensors[key] = (dims, read('I'), read('Q'))
    align = meta.get('general.alignment', 32)
    return meta, tensors, (f.tell()+align-1)//align*align


class Weights:
    """Read only the pinned local GGUF. Expand a single matrix at a time."""
    def __init__(self):
        import hashlib
        with BLOB.open('rb') as f:
            if hashlib.file_digest(f, 'sha256').hexdigest() != DIGEST:
                raise ValueError('Wrong or damaged Mellum2 Instruct Q6_K')
            f.seek(0)
            self.meta, self.tensors, self.start = header(f)
            self.buf = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_COPY)
        dll = c.CDLL(str(DLL))
        self.formats = {14: (256, 210, dll.dequantize_row_q6_K),
                        8: (32, 34, dll.dequantize_row_q8_0)}
        for _, _, func in self.formats.values():
            func.argtypes = (c.c_void_p, c.c_void_p, c.c_int64)
            func.restype = None

    def matrix(self, name, idx=None):
        import torch
        shape, kind, pos = self.tensors[name+'.weight']
        offset = self.start + pos
        if kind == 0:
            return torch.frombuffer(self.buf, count=math.prod(shape), offset=offset,
                                    dtype=torch.float32).view(shape)
        block, size, unpack = self.formats[kind]
        if idx is not None:
            if not 0 <= idx < shape[0]:
                raise IndexError(idx)
            shape = shape[1:]
            offset += idx * (math.prod(shape)//block) * size
        n = math.prod(shape)
        if n % block or offset + n//block*size > len(self.buf):
            raise ValueError(name)
        out = torch.empty(shape)
        unpack(c.addressof(c.c_char.from_buffer(self.buf, offset)), out.data_ptr(), n)
        return out
