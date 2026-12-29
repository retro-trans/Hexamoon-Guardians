"""Verify a built disc against its original. py -3.11 tools/verify.py [--dir work/output] [--disc 1|2]
Checks: untouched sectors identical, EDC/ECC of every changed sector (and of original sectors, to prove the routine),
archive index bounds/overlap, every script and exe record re-read through its code reference, images, leftover Japanese, no-op rebuild."""
import sys,os,json,struct,ctypes,glob,re; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, vwf, nested
from hexbin import Arc; from extract import refs,BASE; import build
arg=lambda k,d:sys.argv[sys.argv.index(k)+1] if k in sys.argv else d
D=arg('--dir','work/output'); d=arg('--disc','1'); TR='work/translation/en'; bad=[]
def err(*a): bad.append(a); print('FAIL',*a) if len(bad)<30 else None
A=np.memmap(f'Hexamoon Guardians (Japan) (Disc {d}).bin',np.uint8,'r').reshape(-1,2352); N=np.memmap(f'{D}/Hexamoon Guardians (English) (Disc {d}).bin',np.uint8,'r').reshape(-1,2352)
if A.shape!=N.shape: err('size',A.shape,N.shape)
ch=np.concatenate([np.flatnonzero((A[i:i+20000]!=N[i:i+20000]).any(1))+i for i in range(0,len(A),20000)])
print('disc',d,'sectors',len(A),'changed',len(ch),'range',ch.min(),ch.max())
ok=lambda s:(24<=s<224) or (225<=s<225+81759)
if not all(ok(s) for s in ch): err('changed sector outside exe/HEXAMOON.BIN',[int(s) for s in ch if not ok(s)][:5])
def eccok(r):
    c=(ctypes.c_ubyte*2352).from_buffer_copy(bytes(r)); b=bytes(c); build.ecc.fix(c); return bytes(c)==b
rng=np.random.default_rng(1); smp=rng.choice(np.arange(225,225+81759),300,replace=False)
print('original sectors that pass the ECC routine:',sum(eccok(A[s]) for s in smp),'/ 300')
e=[int(s) for s in ch if not eccok(N[s])]; print('changed sectors with bad EDC/ECC:',len(e)); [err('ecc',s) for s in e[:5]]
if any((A[s][:24]!=N[s][:24]).any() for s in ch): err('sector headers changed')
def user(M,l,n): return M[l:l+n,24:2072].tobytes()
hb=user(N,225,81759); tmp=f'work/source/verify_{d}.bin'; open(tmp,'wb').write(hb)
a=Arc('work/source/disc1/HEXAMOON.BIN'); b=Arc(tmp)
if len(a.e)!=len(b.e): err('entry count')
ex=sorted((s,(z+2047)//2048,i) for i,(_,s,z) in enumerate(b.e) if z)
for p,q in zip(ex,ex[1:]):
    if p[0]+p[1]>q[0] and p[0]!=q[0]: err('overlap',p,q)
for i,(p,q) in enumerate(zip(a.e,b.e)):
    if p[0]!=q[0]: err('id',i)
IMG={int(os.path.basename(f)[:-4]):open(f,'rb').read() for f in glob.glob(f'{TR}/images/*.bin')}
redrawn={a.get(n):v for n,v in IMG.items()}; copies={m:redrawn[a.get(m)] for m in range(1471) if m not in IMG and a.get(m) in redrawn}; IMG.update(copies)   # same picture under another id
touched=set(copies)|set(range(1429,1567))|{89}|set(build.BATTLE)|{int(re.match(r'(\d+)',os.path.basename(f))[1]) for f in glob.glob(f'{TR}/images/[0-9]*')}
same=sum(a.get(i)==b.get(i) for i in range(len(a.e)) if i not in touched); tot=sum(i not in touched for i in range(len(a.e))); print(f'untouched archive entries identical: {same}/{tot}')
if same!=tot: err('untouched entries differ')
JP=re.compile('[ぁ-んァ-ヶ一-龥]{2,}'); n=0; left=[]; dev=[]
for k in range(1471,1567):
    o=a.get(k); c=b.get(k)
    r=build.rebuild(k,o,{})
    if r[:len(o)]!=o or any(r[len(o):]) or len(r)-len(o)>3: err('no-op rebuild differs',k)
    f=f'{TR}/text/{k}.json'
    if len(c)>build.LIMIT: err('overlay too large',k)
    if not os.path.exists(f): dev.append(k); (c==o) or k==1493 or err('entry changed without text',k); continue
    t=json.load(open(f,encoding='utf-8')); s=json.load(open(f'work/source/script/{k}.json',encoding='utf-8')); S={**s['strings'],**s['ptronly']}
    if set(t)!={x for x in S if x in t}: err('ids',k)
    left+= [(k,x,S[x]['jp'][:20]) for x in S if x not in t and JP.search(S[x]['jp'])]
    W=struct.unpack('<%dI'%(len(c)//4),c[:len(c)//4*4]); new={(h,l):v for h,l,v in refs(c)[1]}
    for i,v in t.items():
        want=vwf.enc(v); tg=[new.get((h,l)) for h,l in S[i].get('refs',[])]+[W[p//4] for p in S[i].get('ptr',[])]
        if not tg: err('no reference',k,i)
        for g in tg:
            if g is None or c[g-BASE:c.find(b'\0',g-BASE)]!=want: err('text',k,i,g)
        n+=1
print('overlays without text file (developer tests, stubs):',dev)
print('script records re-read:',n,'| Japanese records without translation:',len(left),left[:5])
x=user(N,24,200); E=json.load(open('work/source/script/exe.json',encoding='utf-8')); T=json.load(open(f'{TR}/text/exe.json',encoding='utf-8')); off=lambda q:q-0x80010000+0x800
for i,v in T.items():
    want=vwf.enc(v)
    for h,l in E[i]['refs']:
        hi=struct.unpack_from('<H',x,off(h))[0]; lo=struct.unpack_from('<h',x,off(l))[0]; g=(hi<<16)+lo
        if x[off(g):x.find(b'\0',off(g))]!=want: err('exe',i,hex(g))
    for p in E[i]['ptr']:
        g=struct.unpack_from('<I',x,off(p))[0]
        if x[off(g):x.find(b'\0',off(g))]!=want: err('exe ptr',i,hex(g))
print('exe records re-read:',len(T),'| exe records kept:',len(E)-len(T))
m=len(IMG); t=0
for i,v in IMG.items():
    if b.get(i)!=v: err('image',i)
for f in glob.glob(f'{TR}/images/*.tim'):
    g=re.match(r'(battle|\d+)\.(\d+)\.tim',os.path.basename(f)); v=open(f,'rb').read()
    for i in (build.BATTLE if g[1]=='battle' else (int(g[1]),)):
        t+=1
        if build.nested.items(b.get(i)).get(int(g[2]))!=v: err('container image',i,g[2])
print('container images verified:',t,'| identical copies redrawn:',sorted(copies))
print('whole-entry images verified:',m); a.b.close(); b.b.close(); a.f.close(); b.f.close(); os.remove(tmp)
print('RESULT:','PASS' if not bad else f'{len(bad)} FAILURES'); sys.exit(bool(bad))
