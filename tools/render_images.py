"""Decode every TIM in HEXAMOON.BIN (top level and nested containers) to PNG + build contact sheets."""
import sys,struct,hashlib,json,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from hexbin import Arc; import ike, numpy as np
from PIL import Image, ImageDraw
from multiprocessing import Pool
A=None
def get(n):
    global A
    if A is None: A=Arc('work/source/disc1/HEXAMOON.BIN')
    return A.e[n][0],A.get(n)
def tim(b):
    if len(b)<20 or struct.unpack_from('<I',b)[0]!=0x10: return None
    f=struct.unpack_from('<I',b,4)[0]
    if f&~15: return None
    o=8; pal=None; m=f&7
    if f&8:
        z,x,y,w,h=struct.unpack_from('<I4H',b,o)
        if z!=12+w*h*2 or o+z>len(b): return None
        pal=np.frombuffer(b,'<u2',w*h,o+12).reshape(h,w); cl=(x,y,w,h); o+=z
    else: cl=None
    if o+12>len(b): return None
    z,x,y,w,h=struct.unpack_from('<I4H',b,o)
    if z!=12+w*h*2 or w*h==0 or o+z>len(b) or m>2: return None
    raw=np.frombuffer(b,'u1',w*h*2,o+12)
    def rgb(c): return np.stack([(c&31)<<3,(c>>5&31)<<3,(c>>10&31)<<3],-1).astype('u1')
    if m==0: i=np.stack([raw&15,raw>>4],-1).reshape(h,w*4); p=pal[0][:16] if pal is not None else np.arange(16)*0x842
    elif m==1: i=raw.reshape(h,w*2); p=np.resize(pal.reshape(-1),256) if pal is not None else (np.arange(256)>>3)*0x421
    if m==2: im=rgb(np.frombuffer(raw.tobytes(),'<u2').reshape(h,w).astype(int))
    else: im=rgb(np.asarray(p).astype(int))[np.minimum(i,len(p)-1)]
    return im,dict(mode=m,clut=cl,x=x,y=y,w=w,h=h,end=o+z)
def walk(b,path,out):
    raw=b
    if b[:5]==b'\x9d\x89ike': b=ike.dec(b)[0]
    t=tim(b)
    if t: out.append((path,t[0],t[1])); return
    if len(b)>16 and b[:2]==b'\0\0':
        n=struct.unpack_from('<H',b,2)[0]          # container: (count<<16,0) then (id,offset)*(count-1)
        if 1<n<600 and n*8<=len(b):
            tb=[struct.unpack_from('<II',b,k*8) for k in range(1,n)]; offs=[o for _,o in tb]
            if all(n*8<=o<=len(b) for o in offs) and offs==sorted(offs):
                for k,(i,o) in enumerate(tb): walk(b[o:offs[k+1] if k+2<n else len(b)],path+[i],out)
def job(n):
    i,b=get(n); out=[]; walk(b,[n],out); r=[]
    for p,im,meta in out:
        h=hashlib.md5(im.tobytes()).hexdigest()[:10]; f=f'work/source/img/{h}.png'
        if not os.path.exists(f): Image.fromarray(im).save(f)
        r.append(dict(path=p,id=i,hash=h,**meta))
    return r
if __name__=='__main__':
    a,z=int(sys.argv[1]),int(sys.argv[2]); N=list(range(a,z)); 
    with Pool(4) as p: R=[x for r in p.imap(job,N,chunksize=32) for x in r]
    json.dump(R,open('work/source/images_%d.json'%a+'','w'))
    print(len(R),'tims',len({x['hash'] for x in R}),'unique'); from collections import Counter
    c=[0,1471,1567,1568,1830,3577,3585]
    print(Counter(max(k for k in range(7) if c[k]<=x['path'][0]) for x in R), Counter((x['mode'],x['w'],x['h']) for x in R).most_common(12))
