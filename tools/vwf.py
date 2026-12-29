"""Latin font + VWF hooks. English char c is stored as the single byte c|0x80 (0xA0-0xFE)."""
import struct,numpy as np
from PIL import Image,ImageDraw,ImageFont
import keystone
CELL0=1323          # first reclaimed kanji cell (bitplane 3 of the font page)
AREA=0x80011bbe; AREA_END=0x80012772
EXTRA={'\u2014':0x7f}  # em dash occupies DEL
F=ImageFont.truetype('C:/Windows/Fonts/tahoma.ttf',11)
def glyph(c):
    im=Image.new('1',(16,12)); d=ImageDraw.Draw(im); d.fontmode='1'
    if c=='\u2014': d.line((0,6,8,6),fill=1); return np.array(im)[:,:12].astype('u1'),10
    d.text((1,-1),c,font=F,fill=1); a=np.array(im).astype('u1')
    xs=np.where(a.any(0))[0]
    if c==' ': return a[:,:12],3
    a=np.roll(a,-xs[0],1); return a[:,:12],min(12,xs[-1]-xs[0]+2)
G={}
for i in range(0x20,0x7f): G[chr(i)]=glyph(chr(i))
G['\u2014']=glyph('\u2014')
W={c:g[1] for c,g in G.items()}; W['.']=3
def width(s):
    import re
    return max(sum(W.get(c,12) for c in l) for l in re.sub(r'\{[^}]*\}','',s).split('@'))
def enc(s):
    """text -> bytes. '@' = newline control, {X} = raw control code."""
    out=bytearray(); i=0
    while i<len(s):
        c=s[i]
        if c=='{': j=s.index('}',i); out+=s[i+1:j].encode('ascii'); i=j+1; continue
        if c=='@': out.append(0x40)
        elif c in EXTRA: out.append(EXTRA[c]|0x80)
        elif 0x20<=ord(c)<0x7f: out.append(ord(c)|0x80)
        elif ord(c)>0xff or c in '×÷°±': out+=c.encode('cp932')   # full-width symbols kept in the font table (index < 254)
        else: raise ValueError(f'char {c!r} not in font: {s!r}')
        i+=1
    return bytes(out)
def patch_font(tim):
    b=bytearray(tim); o=8+struct.unpack_from('<I',b,8)[0]+12
    for q in range(0x60):
        c='\u2014' if q==0x5f else chr(0x20+q); a=G[c][0]; k=(CELL0+q)%441; p=(CELL0+q)//441; X,Y=k%21*12,k//21*12
        for y in range(12):
            for x in range(12):
                m=o+(Y+y)*128+(X+x)//2; sh=p+4*((X+x)&1); b[m]=b[m]&~(1<<sh)|(int(a[y,x])<<sh)
    return bytes(b)
def asm(src,addr):
    ks=keystone.Ks(keystone.KS_ARCH_MIPS,keystone.KS_MODE_MIPS32|keystone.KS_MODE_LITTLE_ENDIAN)
    return bytes(ks.asm('.set noreorder\n.set noat\n'+src,addr)[0])
def patch_exe(put):
    """put(addr,bytes) writes into the exe. Returns first free address after the hook code/tables."""
    put(AREA,b'\xff\xff'); p=AREA+2
    tab=bytes([W[chr(0x20+q)] if q<0x5f else W['\u2014'] for q in range(0x60)]); T=p; put(T,tab); p+=0x60
    # advance hook: v1=glyph code, a0=x, a1=type, a2=ctx -> v0=new x (without letter spacing); preserves a2,a3
    H=p; hi=(T+0x8000)>>16; lo=T&0xffff; lo=lo-65536 if lo&0x8000 else lo
    code=asm(f'''
      addiu $v0,$v1,-0x8140
      beqz $v0,digit
      li $t0,0x10
      li $t0,0x824f
      subu $v0,$v1,$t0
      sltiu $t1,$v0,10
      bnez $t1,digit
      addiu $t0,$v0,0x10
      sltiu $t1,$v1,0x100
      beqz $t1,wide
      addiu $t0,$v1,-0xa0
      lbu $t1,0x182($gp)
      nop
      andi $t1,$t1,1
      beqz $t1,digit
      nop
      sw $zero,0x1a0($gp)
    digit:
      lui $t1,{hi}
      addu $t1,$t1,$t0
      lbu $t1,{lo}($t1)
      jr $ra
      addu $v0,$a0,$t1
    wide:
      li $t0,3
      bne $a1,$t0,done
      addiu $v0,$a0,12
      addiu $v0,$a0,18
    done:
      jr $ra
      nop
    '''.replace('addiu $v0,$v1,-0x8140','ori $v0,$zero,0x8140\n subu $v0,$v1,$v0'),H); put(H,code); p=H+len(code)
    put(0x8002d7c8,asm(f'jal {H}\nlhu $v1,0($s1)\nlhu $v1,0xc($a2)\nnop\nnop\nnop',0x8002d7c8))
    # glyph index hook at the head of 0x8002d2d0: single-byte codes and fullwidth digits bypass the table search
    L=p; code=asm(f'''
      andi $a0,$a0,0xffff
      sltiu $v0,$a0,0x100
      bnez $v0,latin
      addiu $t0,$a0,{CELL0-0xa0}
      li $v0,0x824f
      subu $v0,$a0,$v0
      sltiu $v1,$v0,10
      bnez $v1,latin
      addiu $t0,$v0,{CELL0+0x10}
      move $t1,$zero
      lui $v0,0x8001
      j 0x8002d2dc
      nop
    latin:
      j 0x8002d368
      lui $v0,0x4a4d
    ''',L); put(L,code); p=L+len(code)
    put(0x8002d2d4,asm(f'j {L}\nnop',0x8002d2d4))
    # parser: bytes >=0xA0 are one-byte codes. Original: v0=a2&ff; v1=[a0]; v0=v0<<8|v1 ... a0+1 stored at 8002e66c/70
    P=p; code=asm('''
      andi $v0,$a2,0xff
      sltiu $v1,$v0,0xa0
      beqz $v1,one
      nop
      lbu $v1,0($a0)
      sll $v0,$v0,8
      j 0x8002e63c
      or $v0,$v0,$v1
    one:
      j 0x8002e63c
      addiu $a0,$a0,-1
    ''',P); put(P,code); p=P+len(code)
    put(0x8002e62c,asm(f'j {P}\nnop',0x8002e62c))
    return (p+3)&~3
