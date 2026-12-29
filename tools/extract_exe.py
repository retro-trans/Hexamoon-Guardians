"""Extract Japanese strings of the main executable -> work/source/script/exe.json"""
import sys,json,re,struct; sys.path.insert(0,'tools')
from extract import isstr,refs
B=open('work/source/disc1/SLPS_026.41','rb').read()[0x800:]; A=0x80010000
W,R=refs(B,A,start=0x4acc); r={}; p={}
for h,l,t in R: r.setdefault(t-A,[]).append((h+A,l+A))
for k,x in enumerate(W):
    if x-A in range(0,len(B)): p.setdefault(x-A,[]).append(k*4+A)
out={}; un=[]
# rodata strings plus the small-data section (Yes/No, chapter save names)
for m in [*re.finditer(rb'[^\0]{3,}',B[:0x4acc]),*re.compile(rb'[^\0]{2,}').finditer(B,0x63340,0x63500)]:
    o=m.start(); 
    if 0x19c0<=o<0x2774: continue
    while o%4: o+=1
    s=isstr(B,o)
    if s and re.search('[^\x00-\x7f]',s):
        if o in r or o in p: out[f'{o+A:x}']=dict(jp=s,len=m.end()-o,refs=r.get(o,[]),ptr=p.get(o,[]))
        else: un.append((hex(o+A),s))
json.dump(out,open('work/source/script/exe.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
print(len(out),'exe strings; unreferenced:',un)
