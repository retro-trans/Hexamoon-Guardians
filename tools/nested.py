"""Nested container access: items(b)->{id:raw item bytes (decompressed)}, replace(b,{id:raw})->new container of identical length."""
import struct,ike
def table(b):
    n=struct.unpack_from('<H',b,2)[0]; t=[struct.unpack_from('<II',b,k*8) for k in range(1,n)]
    ends=sorted({o for _,o in t}|{len(b)}); return [(i,o,ends[ends.index(o)+1] if o<len(b) else o) for i,o in t]
def packed(b): return b[:5]==b'\x9d\x89ike'
def items(b):
    if packed(b): b=ike.dec(b)[0]
    return {i:(ike.dec(b[o:e])[0][:ike.dlen(b[o:e])] if packed(b[o:e]) else b[o:e]) for i,o,e in table(b)}
def replace(b,new):
    if packed(b): raise SystemExit('outer container is compressed')
    x=bytearray(b); d=0
    for i,o,e in table(b):
        if i in new:
            r=new[i]; r=ike.comp(r,header=b[o:e]) if packed(b[o:e]) else r
            if len(r)>e-o: raise SystemExit(f'item {i}: {len(r)}>{e-o}')
            x[o:e]=r+bytes(e-o-len(r)); d+=1
    return bytes(x),d
