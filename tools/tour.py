"""Scene tour: start any scene from the load list (emulator slot 1, made by tools/jump.py) and tile the first pages.
py -3.11 tools/tour.py [--tiles N] [--presses N] CODE ...   -> work/source/tour/<code>.png (scene code = overlay id, see docs/debug_tools.md)"""
import sys,os,subprocess,time; from PIL import Image
D=['py','-3.11','E:/Emu/DuckStationAI/duck.py']; L='E:/Emu/DuckStationAI/latest.png'; ADDR='800f0204'
def run(*x):
    r=subprocess.run(D+list(x),capture_output=True,text=True)
    if r.returncode: raise RuntimeError((r.stderr or r.stdout)[-200:])
a=sys.argv[1:]; tiles=6; pr=4
while a[0].startswith('--'):
    if a[0]=='--tiles': tiles=int(a[1])
    else: pr=int(a[1])
    a=a[2:]
os.makedirs('work/source/tour',exist_ok=True)
for c in a:
    t=time.time(); F=[]
    try:
        run('load','1'); run('debug','write',ADDR,int(c).to_bytes(4,'little').hex()); run('act','--fast','circle:80','wait:2600'); F.append(Image.open(L).convert('RGB').resize((320,240)))
        for i in range(tiles-1): run('act','--fast',*(['circle:40','wait:90']*pr)); F.append(Image.open(L).convert('RGB').resize((320,240)))
    except RuntimeError as e: print(c,'ERROR',e)
    O=Image.new('RGB',(3*322,-(-tiles//3)*242),(60,0,60))
    for k,f in enumerate(F): O.paste(f,(k%3*322,k//3*242))
    O.save(f'work/source/tour/{c}.png'); print(c,'%.0fs'%(time.time()-t),flush=True)
