"""Write the committable English copies: text/<entry>.json -> work/translation/en/<entry>.en.json, and scan everything git would pick up for
Japanese script text. Run before committing. --restore recreates text/ from the .en.json copies in a fresh clone.
Exit code 1 if a translation row or a tracked file holds a Japanese sentence (names and UI terms are allowed)."""
import sys,os,re,json,glob,fnmatch
T='work/translation/en/'; JP=re.compile('[ぁ-んァ-ヶ一-龥々ー]'); SENT=re.compile('[ぁ-んァ-ヶ一-龥々ー、。！？…「」・～]{19,}')
if '--restore' in sys.argv:
    os.makedirs(T+'text',exist_ok=True); L=glob.glob(T+'*.en.json')
    for f in L: open(T+'text/'+os.path.basename(f).replace('.en.json','.json'),'w',encoding='utf-8').write(open(f,encoding='utf-8').read())
    print('restored',len(L)); sys.exit()
bad=0; n=0
for f in sorted(glob.glob(T+'text/*.json')):
    t=json.load(open(f,encoding='utf-8')); n+=len(t)
    for k,v in t.items():
        if JP.search(v): bad+=1; print('Japanese left:',os.path.basename(f),k)
    json.dump(t,open(T+os.path.basename(f)[:-5]+'.en.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
ig=['work/source/*','work/output/*','work/emulator/*','work/translation/en/text/*','work/translation/en/review/*','*.bin','*.cue','*.dll','*__pycache__*','.git/*','.claude/*']; s=0
for d,_,F in os.walk('.'):
    for x in F:
        p=os.path.relpath(os.path.join(d,x),'.').replace('\\','/')
        if any(fnmatch.fnmatch(p,g) for g in ig) or not p.endswith(('.md','.json','.txt','.py','.c')): continue
        for i,l in enumerate(open(p,encoding='utf-8',errors='replace'),1):
            m=SENT.search(l)
            if m and p!='tools/strip_jp.py': s+=1; print('sentence?',p,i,len(m[0]))
print(n,'rows written; rows with Japanese:',bad,'; suspicious lines in tracked files:',s); sys.exit(bool(bad or s))
