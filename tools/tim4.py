"""4bpp TIM helpers: load(bytes)->(index array, setter)"""
import struct,numpy as np
def load(b):
    f=struct.unpack_from('<I',b,4)[0]; o=8
    if f&8: o+=struct.unpack_from('<I',b,o)[0]
    w,h=struct.unpack_from('<2H',b,o+8); o+=12; r=np.frombuffer(b,'u1',w*h*2,o)
    if f&7==0: i=np.stack([r&15,r>>4],-1).reshape(h,w*4).copy()
    else: i=r.reshape(h,w*2).copy()
    def save(i):
        i=i.astype('u1'); d=(i[:,::2]|i[:,1::2]<<4) if f&7==0 else i
        return b[:o]+d.tobytes()+b[o+w*h*2:]
    return i,save
def clut(b):
    n=struct.unpack_from('<2H',b,16); return np.frombuffer(b,'<u2',n[0]*n[1],20).reshape(n[1],n[0])
