"""Hold R1 (the game's own text skip) from the start of a scene; it halts at choices, battles and save prompts.
py -3.11 tools/skip.py [--hold MS] CODE ...  -> work/source/skip/<code>.png: six frames; emulator slot 6 = end of the last scene"""
import sys,os,subprocess,time; from PIL import Image
D=['py','-3.11','E:/Emu/DuckStationAI/duck.py']; L='E:/Emu/DuckStationAI/latest.png'
def run(*x):
    r=subprocess.run(D+list(x),capture_output=True,text=True)
    if r.returncode: raise RuntimeError((r.stderr or r.stdout)[-200:])
a=sys.argv[1:]; H=2000
if a[0]=='--hold': H=int(a[1]); a=a[2:]
os.makedirs('work/source/skip',exist_ok=True)
for c in a:
    t=time.time(); F=[]
    run('load','1'); run('debug','write','800f0204',int(c).to_bytes(4,'little').hex()); run('act','--fast','circle:80','wait:2600')
    for i in range(6): run('act','--fast',f'r1:{H}','wait:200'); F.append(Image.open(L).convert('RGB').resize((320,240)))
    run('save','6'); O=Image.new('RGB',(966,484),(60,0,60))
    for k,f in enumerate(F): O.paste(f,(k%3*322,k//3*242))
    O.save(f'work/source/skip/{c}.png'); print(c,'%.0fs'%(time.time()-t),flush=True)
