"""Playtest driver (own headless DuckStation session). Every capture is kept as RUN/raw/NNNNN.png; a contact sheet goes to RUN/sheet.png.
py -3.11 tools/pt.py start CUE | stop | save N | load N
py -3.11 tools/pt.py do [--fast] "circle wait:900" "down wait:300" ...      one capture per quoted step
py -3.11 tools/pt.py pages N [--max SEC]                                   advance dialogue page by page; stops at choices, menus, battles
py -3.11 tools/pt.py skip SEC [MS]                                         hold R1 (text skip) in short steps; stops at a choice, menu or battle turn
py -3.11 tools/pt.py wait SEC [MS] [--skip]                                run until the player's battle turn, dialogue or a save prompt
py -3.11 tools/pt.py fight N [--max SEC] [--heal] [--dir right,up]         play N battle turns: Normal attack on an adjacent enemy, else wait
py -3.11 tools/pt.py units                   list living battle units with grid position and health
py -3.11 tools/pt.py add ID STAGE SCREEN ROUTE [--note T] [--bug B01 --result before|failed|verified]   archive capture ID in the gallery"""
import sys,os,time,subprocess,glob,json; sys.path.insert(0,'E:/Emu/DuckStationAI')
import duck,bridge; from bridge import key,tap; from PIL import Image,ImageDraw; import numpy as np
RUN=os.environ.get('PTRUN','work/playtests/HexamoonGuardians-20261229'); GAL=os.environ.get('PTGALLERY',os.path.expanduser('~/.claude/skills/playtest-retro-trans-game/scripts/gallery.py'))
def build(): return open(RUN+'/build.txt').read().strip()
def cli(*x): subprocess.run([sys.executable,'E:/Emu/DuckStationAI/duck.py',*x],check=True)
def hwnd():
    bridge.lock(); bridge.desktop(); p=int(duck.PIDFILE.read_text()); return bridge.wait_for(lambda:duck.game_window(p),8)
def nid(): return 1+max([int(os.path.basename(f)[:-4]) for f in glob.glob(RUN+'/raw/*.png')] or [0])
SHOTS=str(bridge.ROOT/'screenshots')
def shot(h):       # like bridge.shot, but lists names only: the shared folder holds thousands of old files
    old=set(os.listdir(SHOTS)); tap(h,119)
    def new():
        for f in os.listdir(SHOTS):
            if f in old or not f.endswith('.png'): continue
            try:
                with open(SHOTS+'/'+f,'rb') as g: d=g.read()
            except OSError: continue
            if d.endswith(b'IEND\xaeB`\x82'): return SHOTS+'/'+f
    return bridge.wait_for(new,20)
def cap(h):
    p=shot(h); n=nid(); im=Image.open(p).convert('RGB'); im.load(); im.save(f'{RUN}/raw/{n:05d}.png'); os.remove(p); return n,im.resize((320,240)) if im.size!=(320,240) else im
def act(h,s,fast=True):
    if fast: key(h,116,True)
    try: tap(h,32); duck.play(h,[duck.parse_action(x) for x in s.split()])
    finally:
        if fast: key(h,116,False)
        duck.freeze(h)
def sheet(F,cols=6):
    W,H=322,254; S=Image.new('RGB',(cols*W,-(-len(F)//cols)*H),(60,0,60)); d=ImageDraw.Draw(S)
    for k,(n,i) in enumerate(F): S.paste(i,(k%cols*W,k//cols*H+12)); d.text((k%cols*W+2,k//cols*H),str(n),fill=(255,255,0))
    S.save(RUN+'/sheet.png')
def icon(a): r=a[221:237,300:317]; w=a[235:239,100:290]; return bool(w.mean()<75 and w.std()<40) and ((r[...,0]>110)&(r[...,2]<110)&(r[...,0]-r[...,2]>50)).sum()>14
def choice(a): w=a[190:236,24:300]; return ((w[...,0]>180)&(w[...,1]>180)&(w[...,2]<60)).sum()>80
def menu(a): r=a[41:43,24:88]; return bool((abs(r-r.mean()).max()<14) and 90<r.mean()<170) # save prompt highlight bar
_T=None
def turn(a):
    global _T
    if _T is None: _T=np.asarray(Image.open(RUN+'/turn.png').convert('RGB')).astype(int)
    r=a[27:37,194:237]; m=_T.mean(2)>150; return bool((r.mean(2)[m]>140).mean()>.85 and (r.mean(2)[_T.mean(2)<60]<90).mean()>.85)
def tmpl(a,x,y):
    turn(a); r=a[y:y+10,x:x+43]; m=_T.mean(2)>150; return bool((r.mean(2)[m]>140).mean()>.8 and (r.mean(2)[_T.mean(2)<60]<95).mean()>.8)
def lab(a,x0,y0): return any(tmpl(a,x0+dx,y0+dy) for dx in range(-3,4) for dy in range(-4,5))
def target(a): return lab(a,18,199)          # left status box = an enemy is under the attack cursor
def acted(a): return lab(a,194,199) and not target(a)   # only my status box at the bottom: the unit has acted, or picks a direction
def fight(h,N,mx,heal,dirs=('left','up','right','down')):
    t=time.time(); F=[]; prev=None; same=0; done=0
    while done<N and time.time()-t<mx:
        n,i=cap(h); x=np.asarray(i).astype(int)
        if icon(x) or menu(x): F.append((n,i)); return 'dialogue or menu',F
        if turn(x):
            F.append((n,i)); done+=1; same=0
            if heal: act(h,'circle:60 wait:200 down:60 wait:120 down:60 wait:120 circle:60 wait:400 circle:60 wait:900'); heal=False; continue
            hit=False
            for k,d in enumerate(dirs):
                act(h,'circle:60 wait:200 down:60 wait:120 circle:60 wait:250 circle:60 wait:250 '+d+':60 wait:420'); n,i=cap(h); x=np.asarray(i).astype(int)
                if target(x): F.append((n,i)); act(h,'circle:60 wait:250 circle:60 wait:500'); hit=True; break
                os.remove(f'{RUN}/raw/{n:05d}.png'); act(h,'cross:60 wait:150 '*4)
            if not hit: act(h,'circle:60 wait:200 up:60 wait:120 circle:60 wait:250 circle:60 wait:400')
            prev=None; continue
        os.remove(f'{RUN}/raw/{n:05d}.png')
        if acted(x): act(h,'circle:60 wait:350'); same=0; prev=None; continue
        if prev is not None and np.abs(x-prev)[60:].mean()<1.2: same+=1
        else: same=0
        prev=x
        if same>=3: act(h,'circle:60 wait:300'); same=0; prev=None   # direction prompt or a waiting result
        else: act(h,'start:45 wait:350')     # start skips attack movies
    return 'stopped',F
def units():          # battle unit table in RAM (read only): 0x800736C0, 32 bytes each
    import struct
    r=subprocess.run([sys.executable,'E:/Emu/DuckStationAI/duck.py','debug','read','800736c0','512'],capture_output=True,text=True,check=True); d=json.loads(r.stdout)
    b=bytes.fromhex(next(v for v in d.values() if isinstance(v,str) and len(v)>=1024).replace(' ',''))
    for k in range(16):
        v=struct.unpack_from('<16h',b,k*32); x,y,hp,dmg,gone=v[2],v[3],v[10],v[11],v[14]
        if hp>0 and not gone: print(f'unit {k}: x {x} y {y} health {hp} last damage {dmg}')
if __name__=='__main__':
    a=sys.argv[1:]; c=a.pop(0)
    if c=='start': cli('start','--debug',a[0])
    elif c in('stop',): cli('stop')
    elif c in('save','load'): cli(c,a[0])
    elif c=='units': units()
    elif c=='do':
        fast='--fast' in a; a=[x for x in a if x!='--fast']; h=hwnd(); F=[]
        for s in a: act(h,s,fast); F.append(cap(h))
        sheet(F,min(6,len(F))); print([n for n,_ in F])
    elif c=='pages':
        N=int(a[0]); mx=float(a[a.index('--max')+1]) if '--max' in a else 100; h=hwnd(); t=time.time(); F=[]; idle=0; why='pages done'
        while len(F)<N:
            if time.time()-t>mx: why='time'; break
            act(h,'circle:45 wait:130' if idle==0 else 'wait:260'); n,i=cap(h); x=np.asarray(i).astype(int)
            if choice(x) and not icon(x): F.append((n,i)); why='choice'; break
            if icon(x): 
                if not F or abs(x-np.asarray(F[-1][1]).astype(int))[:221].mean()>.05: F.append((n,i))
                else: os.remove(f'{RUN}/raw/{n:05d}.png')
                idle=0
            else:
                idle+=1
                if idle%6==1 and idle<40: F.append((n,i))
                else: os.remove(f'{RUN}/raw/{n:05d}.png')
                if menu(x) or turn(x): why='menu' if menu(x) else 'turn'; F.append((n,i)) if os.path.exists(f'{RUN}/raw/{n:05d}.png') else None; break
                if idle>=36: why='no dialogue'; break
        sheet(F); print(why,len(F),'captures',F[0][0],'-',F[-1][0],'%.0fs'%(time.time()-t))
    elif c=='skip':   # skip SEC [HOLD MS]: the game's text skip (R1) in short holds; stops at a choice, menu, battle turn or when nothing changes
        mx=float(a[0]); ms=a[1] if len(a)>1 else '260'; h=hwnd(); t=time.time(); F=[]; why='time'; prev=None; same=0; k=0
        while time.time()-t<mx:
            act(h,f'r1:{ms} wait:60'); n,i=cap(h); x=np.asarray(i).astype(int); k+=1
            why='choice' if choice(x) and not icon(x) else 'menu' if menu(x) else 'turn' if turn(x) else 'time'
            same=same+1 if prev is not None and np.abs(x-prev).mean()<.05 else 0; prev=x
            if why!='time' or k%8==1: F.append((n,i))
            else: os.remove(f'{RUN}/raw/{n:05d}.png')
            if why!='time': break
            if same>=40: why='nothing changes'; break
        sheet(F,8); print(why,k,'steps',F[0][0],'-',F[-1][0],'%.0fs'%(time.time()-t))
    elif c=='wait':   # run until the player's turn, dialogue or a save prompt; wait SEC [MS per sample]
        mx=float(a[0]); ms=a[1] if len(a)>1 else '350'; h=hwnd(); t=time.time(); F=[]; why='time'; last=None; prev=None; same=0
        while time.time()-t<mx:
            act(h,('start:45 ' if '--skip' in a else '')+'wait:'+ms,'--slow' not in a); n,i=cap(h); x=np.asarray(i).astype(int)
            if prev is not None and np.abs(x-prev)[90:].mean()<1.2:
                same+=1; os.remove(f'{RUN}/raw/{n:05d}.png')
                if same>=7: why='nothing changes'; break
            else: same=0; F.append((n,i))
            prev=x
            k='turn' if turn(x) else 'dialogue' if icon(x) else 'menu' if menu(x) else 'acted' if acted(x) else None
            if k and k==last: why=k; break
            last=k
        if len(F)>48: keep=set(np.linspace(0,len(F)-1,48).astype(int)); F=[f for q,f in enumerate(F) if q in keep]
        sheet(F,8); print(why,F[0][0],'-',F[-1][0],'%.0fs'%(time.time()-t))
    elif c=='fight':  # fight N [--max SEC] [--heal]: attack an adjacent enemy with Normal, else wait
        mx=float(a[a.index('--max')+1]) if '--max' in a else 80; h=hwnd(); w,F=fight(h,int(a[0]),mx,'--heal' in a,a[a.index('--dir')+1].split(',') if '--dir' in a else ('left','up','right','down')); n,i=cap(h); F.append((n,i)); sheet(F,min(8,len(F))); print(w,F[0][0],'-',n)
    elif c=='add':
        n,st,sc,ro=a[:4]; subprocess.run([sys.executable,GAL,RUN,'add',f'{RUN}/raw/{int(n):05d}.png','--stage',st,'--screen',sc,'--route',ro,'--build',build(),*a[4:]],check=True,stdout=subprocess.DEVNULL)
