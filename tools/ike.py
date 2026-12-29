"""Codec for the archive's 9D 89 'ike' LZ blocks (run with 64-bit Python: py -3.11). The C sources are compiled with gcc on first use."""
import ctypes,os,subprocess
def native(name):
    """load tools/NAME.dll; build it from NAME.c when it is missing or older than the source"""
    h=os.path.dirname(os.path.abspath(__file__)); c,d=f'{h}/{name}.c',f'{h}/{name}.dll'
    if not os.path.exists(d) or os.path.getmtime(d)<os.path.getmtime(c): subprocess.run([os.environ.get('CC','gcc'),'-O2','-shared','-static-libgcc','-o',d,c],check=True)
    return ctypes.CDLL(d)
_c=native('ikec')
def dec(b):
    """-> (0x80000 bytes, output size), or b itself when it is not compressed"""
    if b[:5]!=b'\x9d\x89ike': return b
    o=ctypes.create_string_buffer(0x80000); n=_c.iked(bytes(b),len(b),o,0x80000)
    if n<0: raise ValueError('damaged ike data')
    return o.raw,n
def comp(b,depth=400,header=None):
    o=ctypes.create_string_buffer(len(b)*9//8+64); n=_c.ikec(bytes(b),len(b),o,depth); r=bytearray(o.raw[:n])
    if header: r[5:10]=header[5:10]      # keep the original header's unused fields
    if dec(bytes(r))[0][:len(b)]!=bytes(b): raise RuntimeError('ike round trip failed')
    return bytes(r)
def dlen(h): return h[11]|h[12]<<8|(h[10]>>2)<<16
