"""Advance dialogue one page at a time and stop at a choice (yellow rows) or after N pages; tiles the last 12 distinct frames.
py -3.11 tools/autoplay.py [--load S | --scene CODE] [--save S] [--pages N] [--wait MS]"""
import sys,subprocess,time; from PIL import Image; import numpy as np
D=['py','-3.11','E:/Emu/DuckStationAI/duck.py']; L='E:/Emu/DuckStationAI/latest.png'
g=lambda k,d:sys.argv[sys.argv.index(k)+1] if k in sys.argv else d
def run(*x):
    r=subprocess.run(D+list(x),capture_output=True,text=True)
    if r.returncode: raise SystemExit(r.stderr[-300:])
def choice(a):
    """choice rows are yellow text in the dialogue window (normal text is white)"""
    w=a[190:236,24:300]; return ((w[...,0]>180)&(w[...,1]>180)&(w[...,2]<90)).sum()>60
if '--load' in sys.argv: run('load',g('--load',''))
if '--scene' in sys.argv: run('load','1'); run('debug','write','800f0204',int(g('--scene','')).to_bytes(4,'little').hex()); run('act','--fast','circle:80','wait:2600')
F=[]; t=time.time(); hit=None
for i in range(int(g('--pages','60'))):
    run('act','--fast','circle:50',f"wait:{g('--wait','450')}"); I=Image.open(L).convert('RGB').resize((320,240)); a=np.asarray(I).astype(int)
    if not F or abs(a-np.asarray(F[-1]).astype(int)).mean()>.4: F.append(I.copy())
    if choice(a): hit=i; break
if '--save' in sys.argv: run('save',g('--save',''))
F=F[-12:]; O=Image.new('RGB',(4*324,-(-len(F)//4)*244),(60,0,60))
for k,f in enumerate(F): O.paste(f,(k%4*324,k//4*244))
O.save(g('--out','work/source/prev.png')); print('choice at page' if hit is not None else 'no choice in',hit if hit is not None else i+1,'pages; %.0fs'%(time.time()-t))
