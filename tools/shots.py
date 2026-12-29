"""Emulator helper: run several act steps and tile the results.
py -3.11 tools/shots.py [--load N] [--save N] [--fast] [--out FILE] "circle:120 wait:900" "down wait:300" ...   ('*5 circle:80 wait:700' repeats a step, one tile each)"""
import sys,subprocess,shutil; from PIL import Image,ImageDraw
D=['py','-3.11','E:/Emu/DuckStationAI/duck.py']; L='E:/Emu/DuckStationAI/latest.png'
a=sys.argv[1:]; o='work/source/prev.png'; T=[]; fast=[]; save=None
def run(*x):
    r=subprocess.run(D+list(x),capture_output=True,text=True)
    if r.returncode: raise SystemExit(r.stderr[-400:]+r.stdout[-200:])
S=[]
while a:
    x=a.pop(0)
    if x=='--load': run('load',a.pop(0))
    elif x=='--save': save=a.pop(0)
    elif x=='--fast': fast=['--fast']
    elif x=='--out': o=a.pop(0)
    elif x[0]=='*': n,r=x[1:].split(' ',1); S+=[r]*int(n)
    else: S.append(x)
for s in S: run('act',*fast,*s.split()); T.append(Image.open(L).convert('RGB').copy())
if save: run('save',save)
w=320 if len(T)>4 else 480; h=w*3//4; c=4 if len(T)>4 else max(1,min(len(T),2)); I=Image.new('RGB',(c*(w+4),-(-len(T)//c)*(h+4)),(60,0,60)); d=ImageDraw.Draw(I)
for k,t in enumerate(T): I.paste(t.resize((w,h),Image.LANCZOS),(k%c*(w+4),k//c*(h+4))); d.text((k%c*(w+4)+2,k//c*(h+4)+2),str(k),fill=(255,255,0))
I.save(o)
