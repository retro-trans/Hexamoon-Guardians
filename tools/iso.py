"""Read-only MODE2/2352 ISO9660 reader. Usage: python tools/iso.py <bin> [outdir]"""
import sys, os, struct
class Disc:
    def __init__(s, path): s.f = open(path,'rb'); s.n = os.path.getsize(path)//2352
    def raw(s, lba): s.f.seek(lba*2352); return s.f.read(2352)
    def sec(s, lba): return s.raw(lba)[24:24+2048]
    def read(s, lba, size):
        n=(size+2047)//2048; s.f.seek(lba*2352); b=s.f.read(n*2352)
        return b''.join(b[i*2352+24:i*2352+24+2048] for i in range(n))[:size]
    def walk(s):
        p=s.sec(16); root=p[156:190]
        out=[]
        def rec(lba,size,path):
            d=s.read(lba,size); i=0
            while i<len(d):
                l=d[i]
                if l==0: i=(i//2048+1)*2048; continue
                e=d[i:i+l]; nl=e[32]; nm=e[33:33+nl]
                L,S=struct.unpack_from('<I',e,2)[0],struct.unpack_from('<I',e,10)[0]
                if nm not in(b'\0',b'\1'):
                    n=path+nm.decode('ascii','replace').split(';')[0]
                    xa=e[33+nl+(1-nl%2):]; attr=struct.unpack_from('>H',xa,4)[0] if len(xa)>=14 else 0
                    out.append((n,L,S,bool(e[25]&2),attr,lba,i))
                    if e[25]&2: rec(L,S,n+'/')
                i+=l
        rec(struct.unpack_from('<I',root,2)[0],struct.unpack_from('<I',root,10)[0],'')
        return out
if __name__=='__main__':
    d=Disc(sys.argv[1]); p=d.sec(16); print('vol',p[8:40],p[40:72],'sectors',d.n,'pvdsize',struct.unpack_from('<I',p,80)[0])
    for n,L,S,dr,a,_,_ in d.walk():
        print(f'{L:7d} {S:10d} {a:04x} {"D" if dr else " "} {n}')
        if len(sys.argv)>2 and not dr and not a&0x2000 and L+S//2048<=d.n:
            o=os.path.join(sys.argv[2],n); os.makedirs(os.path.dirname(o),exist_ok=True); open(o,'wb').write(d.read(L,S))
