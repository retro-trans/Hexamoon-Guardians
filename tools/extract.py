"""Extract every string of the 96 script overlays + SLPS exe, in code (play) order, with speaker/voice/flow context.
Output: work/source/script/<entry>.json (local only, contains Japanese). Usage: py -3.11 tools/extract.py"""
import sys,os,struct,json,re; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from hexbin import Arc
BASE=0x800de480
SPK={}
def exe_speakers():
    sav=sys.argv; sys.argv=['x','n']; import xref; sys.argv=sav
    for pc,t,op in xref.refs():
        if 0x80073504<=t<0x800735d8 and 0x80048ee0<=pc<0x800499c0:
            o=t-xref.BASE; SPK[xref.fnstart(pc)]=xref.B[o:xref.B.find(b'\0',o)].decode()
PRINT=0x8001a2a0; VOICE=0x8001a1c0; BTN=0x80048d14; WAIT=0x8002ea24
def isstr(b,o):
    """string start test: aligned, printable cp932, NUL terminated"""
    if o%4 or o>=len(b) or b[o]==0: return None
    e=b.find(b'\0',o)
    if e<0: return None
    s=b[o:e]
    if o>4 and b[o-1]!=0 and not (b[o-1]==0x80 and b[o-2] in(0x0d,0x0e,0x0f)): return None   # 0x800Dxxxx-0x800Fxxxx = end of a jump table
    try: t=s.decode('cp932')
    except UnicodeDecodeError: return None
    if any(ord(c)<0x20 or 0xff61<=ord(c)<=0xff9f for c in t): return None
    if len(s)<2 and not s.isalpha(): return None
    return t
def refs(b,base=BASE,start=0,end=None):
    """lui/addiu pointer pairs: list of (hi_off, lo_off, target). Tracks registers linearly."""
    W=struct.unpack('<%dI'%(len(b)//4),b[:len(b)//4*4]); hi={}; out=[]
    for k in range(start//4,(end or len(b))//4):
        x=W[k]; op=x>>26; rs=x>>21&31; rt=x>>16&31; im=x&0xffff; s=im-65536 if im&0x8000 else im
        if op==15 and rs==0: hi[rt]=(im,k*4)
        elif op==9:
            if rs in hi: out.append((hi[rs][1],k*4,((hi[rs][0]<<16)+s)&0xffffffff))
            if rt!=rs or rs not in hi: hi.pop(rt,None)
            elif rt==rs: hi.pop(rt,None)
        elif op in(32,33,34,35,36,37,38,8,10,11,12,13,14): hi.pop(rt,None)
        elif op==0 and x&63 not in(8,): hi.pop(x>>11&31,None)
    return W,out
def extract(n,b):
    W,R=refs(b); strs={}
    for h,l,t in R:
        o=t-BASE
        if 0<=o<len(b):
            s=isstr(b,o)
            if s is not None and not re.fullmatch(r'[\x21-\x7e]?',s): strs.setdefault(o,[]).append((h,l))
    # pointer tables (word-aligned absolute pointers in data)
    ptr={}
    for k,x in enumerate(W):
        o=x-BASE
        if 4<=o<len(b) and o%4==0:
            s=isstr(b,o)
            if s and any(ord(c)>0x7f for c in s): ptr.setdefault(o,[]).append(k*4)
    lo={l:(t-BASE) for h,l,t in R}
    ev=[]; spk=None; vo=None; a0=None; tgt=set()
    for k,x in enumerate(W):
        op=x>>26
        if op in(4,5,6,7): tgt.add(k*4+4+(((x&0xffff)^0x8000)-0x8000)*4)
        elif op==2: tgt.add(((x&0x3ffffff)<<2|0x80000000)-BASE)
    for k,x in enumerate(W):
        pc=k*4
        if pc in tgt and strs: ev.append(dict(k='label',at=pc))
        op=x>>26
        if pc in lo and lo[pc] in strs: ev.append(dict(k='str',at=pc,o=lo[pc],spk=spk,vo=vo))
        if op==9 and (x>>16&31)==4 and (x>>21&31)==0: a0=x&0xffff
        if op==3:
            t=(x&0x3ffffff)<<2|0x80000000
            if t in SPK: spk=SPK[t]; ev.append(dict(k='spk',at=pc,v=spk))
            elif t==VOICE: vo=a0; ev.append(dict(k='voice',at=pc,v=vo))
            elif t==BTN: ev.append(dict(k='btn',at=pc))
            elif t==PRINT: ev.append(dict(k='print',at=pc))
            else: ev.append(dict(k='call',at=pc,v='%x'%t))
        if x==0x03e00008: ev.append(dict(k='ret',at=pc)); spk=None
        if 4<=op<=7: ev.append(dict(k='br',at=pc))
    return dict(entry=n,size=len(b),strings={o:dict(jp=isstr(b,o),len=b.find(b'\0',o)-o,refs=r,ptr=ptr.get(o,[])) for o,r in sorted(strs.items())},
        ptronly={o:dict(jp=isstr(b,o),len=b.find(b'\0',o)-o,ptr=p) for o,p in sorted(ptr.items()) if o not in strs},events=ev)
if __name__=='__main__':
    exe_speakers(); a=Arc('work/source/disc1/HEXAMOON.BIN'); os.makedirs('work/source/script',exist_ok=True)
    K=re.compile(rb'(?:[\x81-\x84\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]|[\x20-\x7e]){2,}\0')
    tot=0; miss=0; ns=0; ps=0
    for n in range(1471,1567):
        b=a.get(n); d=extract(n,b); d['id']=a.e[n][0]
        json.dump(d,open(f'work/source/script/{n}.json','w',encoding='utf-8'),ensure_ascii=False)
        ns+=len(d['strings']); ps+=len(d['ptronly'])
        # completeness: text-looking aligned strings in the pre-code pool never referenced
        cov=set(map(int,d['strings']))|set(map(int,d['ptronly']))
        u=[]
        for m in K.finditer(b):
            o=m.start()
            while o%4: o+=1
            s=isstr(b,o) if o<m.end() else None
            if s and o not in cov and re.search('[ぁ-んァ-ヶ一-龥]{2}',s): u.append((hex(o),s[:24]))
        if u: miss+=len(u); print(n,d['id'],'unreferenced',len(u),u[:4])
    print('strings',ns,'ptr-only',ps,'unref',miss)
