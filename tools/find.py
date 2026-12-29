"""Find a record: py -3.11 tools/find.py "displayed text" | ENTRY:ID   (searches English and local Japanese; newline and spacing ignored)"""
import sys,json,glob,os,re; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import vwf; from hexbin import Arc
q=sys.argv[1]; N=lambda s:re.sub(r'\{[^}]*\}|[\s@]','',s).lower(); A=Arc('work/source/disc1/HEXAMOON.BIN'); c=0
for f in sorted(glob.glob('work/translation/en/text/*.json')):
    n=os.path.basename(f)[:-5]; t=json.load(open(f,encoding='utf-8')); s=json.load(open(f'work/source/script/{n}.json',encoding='utf-8')); S={**s['strings'],**s['ptronly']} if 'strings' in s else s
    sp={str(e['o']):e.get('spk') for e in s.get('events',[]) if e['k']=='str'} if 'events' in s else {}
    for k,v in t.items():
        if f'{n}:{k}'==q or (':' not in q or not q[0].isdigit()) and (N(q) in N(v) or N(q) in N(S[k]['jp'])):
            c+=1; w=max(vwf.width(re.sub(r'\{[^}]*\}','',l)) for l in v.split('@'))
            print(f"{n}:{k}  scene {A.e[int(n)][0] if n!='exe' else 'EXE'}  speaker {sp.get(k)}  {w}px\n   EN {v}\n   JP {S[k]['jp']}")
            if c>=20: raise SystemExit('... more')
print(c,'found')
