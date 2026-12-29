"""check.py <entry>...|all : completeness, codes, charset and rendered width of translations"""
import sys,json,os,re; sys.path.insert(0,'tools'); import vwf
from worklist import rows,SKIP
A=sys.argv[1:]; bad=0; done=tot=0
for n in (range(1471,1567) if A==['all'] else map(int,A)):
    if n in SKIP: continue
    r={o:(sp,t) for x in rows(n) if isinstance(x,tuple) for o,sp,t,_,_ in [x]}; tot+=len(r)
    f=f'work/translation/en/text/{n}.json'
    if not os.path.exists(f):
        if r and A!=['all']: print(n,'missing file'); bad+=1
        continue
    T=json.load(open(f,encoding='utf-8')); done+=len(set(T)&{str(o) for o in r})
    for o in r:
        if str(o) not in T: print(n,o,'MISSING'); bad+=1; continue
        jp,en=r[o][1],T[str(o)]
        if re.findall(r'\{.*?\}',jp)!=re.findall(r'\{.*?\}',en): print(n,o,'CODES',en); bad+=1
        try: vwf.enc(en)
        except Exception as e: print(n,o,'CHAR',e); bad+=1; continue
        lim=230 if '{N' in jp else 300
        if vwf.width(en)>lim: print(n,o,'WIDE',vwf.width(en),'>',lim,en); bad+=1
        if en.count('@')>max(jp.count('@'),1 if '{N' in jp else 0): print(n,o,'LINES',en); bad+=1
        if re.search('[^\x00-\x7e\u2014♪]',en): print(n,o,'JP/odd char',en); bad+=1
        if not re.sub(r'\{.*?\}','',en).strip(): print(n,o,'EMPTY'); bad+=1
    for k in set(T)-{str(o) for o in r}: print(n,k,'UNKNOWN ID'); bad+=1
print(f'{done}/{tot} rows, {bad} problems')
