"""Static xref helper for SLPS_026.41. Usage: xref.py refs <addr>.. | calls <addr>.. | fn <addr> | str <addr>"""
import sys,struct,re
B=open('work/source/disc1/SLPS_026.41','rb').read()[0x800:]; BASE=0x80010000
W=struct.unpack('<%dI'%(len(B)//4),B)
def refs():
    out=[]; hi={}
    for k,x in enumerate(W):
        op=x>>26; rs=x>>21&31; rt=x>>16&31; im=x&0xffff; s=im-65536 if im&0x8000 else im; pc=BASE+k*4
        if op==15: hi[rt]=(im<<16,pc)
        elif op in(9,32,33,35,36,37,40,41,43) and rs in hi and pc-hi[rs][1]<200:
            out.append((pc,(hi[rs][0]+s)&0xffffffff,op))
            if op!=9 and op<40 and rt in hi: hi.pop(rt)
            elif op==9: hi.pop(rt,None)
        elif x==0x03e00008: hi={}
        elif op==0 and (x>>11&31) in hi and (x&63)!=0x21: hi.pop(x>>11&31,None)
    return out
def fnstart(a):
    k=(a-BASE)//4
    while k>(0x80014acc-BASE)//4 and W[k-2]!=0x03e00008: k-=1
    return BASE+k*4
if __name__=='__main__':
    c=sys.argv[1]; A=[int(x,16) for x in sys.argv[2:]]
    if c=='refs':
        for pc,t,op in refs():
            if t in A: print(f'{pc:08x} -> {t:08x} op{op} fn {fnstart(pc):08x}')
    if c=='calls':
        for k,x in enumerate(W):
            if x>>26==3 and ((x&0x3ffffff)<<2|0x80000000) in A: print(f'{BASE+k*4:08x} jal {((x&0x3ffffff)<<2|0x80000000):08x} in {fnstart(BASE+k*4):08x}')
    if c=='fn':
        import capstone; md=capstone.Cs(capstone.CS_ARCH_MIPS,capstone.CS_MODE_MIPS32|capstone.CS_MODE_LITTLE_ENDIAN); md.skipdata=True
        for a in A:
            s=fnstart(a); e=s; 
            while W[(e-BASE)//4]!=0x03e00008: e+=4
            r={pc:t for pc,t,_ in refs() if s<=pc<=e}
            for i in md.disasm(B[s-BASE:e+8-BASE],s): print(f'{i.address:08x}: {i.mnemonic:8}{i.op_str}'+(f'   ; {r[i.address]:08x}' if i.address in r else ''))
            print()
