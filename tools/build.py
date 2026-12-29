"""Build the patched discs. py -3.11 tools/build.py [--disc 1|2|both] [--out DIR]
Inputs: work/source (originals), work/translation/en/text/<entry>.json {offset: text}, exe.json {addr: text},
        work/translation/en/images/<entry>.bin (whole entry), <entry>.<item>.tim / battle.<item>.tim (raw TIM inside containers)."""
import sys,os,json,struct,ctypes,shutil,glob,re; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from hexbin import Arc; import vwf,ike
from extract import refs,BASE
import nested
TR='work/translation/en'; LIMIT=35*2048
ecc=ike.native('ecc')
BATTLE=[1568,1570,1571]+list(range(1573,1585))     # containers holding items 1006-1008, 1012
def al(n): return (n+3)&~3
class Pool:
    """first-fit allocator over free (addr,size) extents, 4-aligned, with string dedupe"""
    def __init__(s,ext):
        ext=sorted(ext); s.x=[]
        for a,z in ext:
            if s.x and s.x[-1][0]+s.x[-1][1]>=a: s.x[-1][1]=max(s.x[-1][1],a+z-s.x[-1][0])
            else: s.x.append([a,z])
        s.seen={}
    def put(s,b):
        if b in s.seen: return s.seen[b],False
        n=al(len(b)+1)
        for e in s.x:
            if e[1]>=n: a=e[0]; e[0]+=n; e[1]-=n; s.seen[b]=a; return a,True
        return None,False
def set_ref(buf,h,l,t):
    hi=(t+0x8000)>>16&0xffff; struct.pack_into('<H',buf,h,hi); struct.pack_into('<H',buf,l,t&0xffff)
def rebuild(n,b,tr):
    d=json.load(open(f'work/source/script/{n}.json',encoding='utf-8')); buf=bytearray(b)
    S={**d['strings'],**d['ptronly']}; use={o:t for o,t in tr.items() if t is not None}
    free=[]
    for o in use:
        z=al(S[o]['len']+1); free.append((int(o),z)); buf[int(o):int(o)+z]=bytes(z)
    end=al(len(buf)); buf+=bytes(LIMIT-len(buf)); P=Pool(free+[(end,LIMIT-end)]); top=len(b)
    _,R=refs(bytes(b)); byhi={}
    for h,l,t in R: byhi.setdefault(h,[]).append(l)
    for o,t in sorted(use.items(),key=lambda k:-len(k[1])):
        e=vwf.enc(t); a,new=P.put(e)
        if a is None: raise SystemExit(f'entry {n}: overlay full')
        if new: buf[a:a+len(e)+1]=e+b'\0'; top=max(top,a+len(e)+1)
        for h,l in S[o].get('refs',[]):
            if len(byhi[h])!=1: raise SystemExit(f'entry {n}: shared lui at {h:x}')
            set_ref(buf,h,l,BASE+a)
        for p in S[o].get('ptr',[]): struct.pack_into('<I',buf,p,BASE+a)
    return bytes(buf[:max(al(top),len(b))])
def build_exe(exe):
    x=bytearray(exe); off=lambda a:a-0x80010000+0x800
    def put(a,b): x[off(a):off(a)+len(b)]=b
    fr=vwf.patch_exe(put); f=f'{TR}/text/exe.json'
    if os.path.exists(f):
        E=json.load(open('work/source/script/exe.json',encoding='utf-8')); tr=json.load(open(f,encoding='utf-8'))
        free=[(fr,vwf.AREA_END-fr)]
        for a in tr: z=al(E[a]['len']+1); free.append((int(a,16),z)); put(int(a,16),bytes(z))
        P=Pool(free)
        for a,t in sorted(tr.items(),key=lambda k:-len(k[1])):
            e=vwf.enc(t); q,new=P.put(e)
            if q is None: raise SystemExit('exe string area full')
            if new: put(q,e+b'\0')
            for h,l in E[a]['refs']: set_ref(x,off(h),off(l),q)
            for p in E[a]['ptr']: struct.pack_into('<I',x,off(p),q)
    return bytes(x)
def main():
    disc=sys.argv[sys.argv.index('--disc')+1] if '--disc' in sys.argv else 'both'; out=sys.argv[sys.argv.index('--out')+1] if '--out' in sys.argv else 'work/output'
    os.makedirs(out,exist_ok=True); a=Arc('work/source/disc1/HEXAMOON.BIN'); ch={}  # sector->2048 bytes (relative to HEXAMOON.BIN)
    def sect(l,b):
        for i in range(0,len(b),2048): ch[l+i//2048]=b[i:i+2048].ljust(2048,b'\0')
    ch_idx={}
    # cat 1: repack
    ov={}; ndone=0
    for n in range(1471,1567):
        f=f'{TR}/text/{n}.json'; b=a.get(n)
        if os.path.exists(f):
            tr=json.load(open(f,encoding='utf-8')); b=rebuild(n,b,tr); ndone+=len(tr)
        ov[n]=b
    # entries 1429-1566 (title cards, a few images, all overlays) are packed as one region; every reader goes through the index
    FIRST=1429; rep={int(re.match(r'(\d+)',os.path.basename(f))[1]):open(f,'rb').read() for f in glob.glob(f'{TR}/images/*.bin')}
    same={}                                    # the archive stores some pictures under several ids: redraw every identical copy
    for n in range(0,FIRST): same.setdefault(a.get(n),[]).append(n)
    for n in list(rep):
        for m in same.get(a.get(n),[]):
            if m not in rep: rep[m]=rep[n]; print(f'  copy {n} -> {m}')
    for n in range(FIRST,1471): ov[n]=rep.pop(n,None) or a.get(n)
    lo,hi=a.e[FIRST][1],a.e[1567][1]; need=sum((len(b)+2047)//2048 for b in ov.values())
    if need>hi-lo: ov[1493]=ov[1493][:2048]; need=sum((len(b)+2047)//2048 for b in ov.values())   # dead overlay
    print(f'strings {ndone}, region {FIRST}-1566: {need}/{hi-lo} sectors')
    if need>hi-lo: raise SystemExit('script region overflow')
    l=lo
    for n in range(FIRST,1567): sect(l,ov[n]); ch_idx[n]=(a.e[n][0],l,len(ov[n])); l+=(len(ov[n])+2047)//2048
    # images
    nest={}                                    # container entry -> {item: raw TIM}
    for f in glob.glob(f'{TR}/images/*.tim'):
        m=re.match(r'(battle|\d+)\.(\d+)\.tim',os.path.basename(f)); t=open(f,'rb').read()
        for n in (BATTLE if m[1]=='battle' else (int(m[1]),)): nest.setdefault(n,{})[int(m[2])]=t
    for n,new in sorted(nest.items()):
        b,d=nested.replace(a.get(n),new)
        if d!=len(new): raise SystemExit(f'container {n}: item missing')
        sect(a.e[n][1],b); ch_idx[n]=(a.e[n][0],a.e[n][1],len(b))
    print('containers patched',len(nest))
    for n,b in [(89,vwf.patch_font(a.get(89))),*sorted(rep.items())]:
        cap=(a.e[n][2]+2047)//2048*2048
        if len(b)>cap: raise SystemExit(f'image {n}: {len(b)} > {cap}')
        sect(a.e[n][1],b); ch_idx[n]=(a.e[n][0],a.e[n][1],len(b))
    head=bytearray(a.b[:a.e[0][1]*2048])
    for n,t in ch_idx.items(): struct.pack_into('<3I',head,28+12*n,*t)
    sect(0,bytes(head))
    for d in ('1','2') if disc=='both' else (disc,):
        src=f'Hexamoon Guardians (Japan) (Disc {d}).bin'; name=f'Hexamoon Guardians (English) (Disc {d})'; dst=f'{out}/{name}.bin'
        shutil.copyfile(src,dst); x=build_exe(open(f'work/source/disc{d}/SLPS_026.4{d}','rb').read())
        W={225+k:v for k,v in ch.items()}
        for i in range(0,len(x),2048): W[24+i//2048]=x[i:i+2048]
        with open(dst,'r+b') as f:
            for lba in sorted(W):
                f.seek(lba*2352); r=bytearray(f.read(2352))
                if r[24:2072]==W[lba]: continue
                r[24:2072]=W[lba]; c=(ctypes.c_ubyte*2352).from_buffer(r); ecc.fix(c); f.seek(lba*2352); f.write(bytes(c))
        open(f'{out}/{name}.cue','w').write(f'FILE "{name}.bin" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n'); print('built',dst)
if __name__=='__main__': main()
