"""House-style pass over text/*.json (run after all agent fixes). Dry run by default; --write applies.
Rulings: 'Wh-What' at sentence start, 'Okay' not 'OK', '*sigh*' lower case, 'Kendo Club'."""
import json,glob,re,os,sys,collections
W='--write' in sys.argv; C=collections.Counter(); S=collections.defaultdict(list)
def stut(v):
    def f(m):
        a,b=m[2],m[3]
        if b.lower().startswith(a.split('-')[-1].lower()+'-') or b.lower()==a.split('-')[-1].lower() or a.split('-')[-1].lower() in('ow','ah','uh','ha','heh'): return m[0]
        return m[1]+a+'-'+b[0].upper()+b[1:] if b[0]==a.split('-')[-1][0].lower() else m[0]
    p=r"((?:^|[.!?~…] |[.!?]@|\}|\.\.\.|' ?|— ?|@)|^ +)((?:[A-Z][a-z]{0,2}-)*[A-Z][a-z]{0,2})-([a-z][a-z']+)"
    return re.sub(p,f,v)
R=[('stutter',stut),('OK',lambda v:re.sub(r'\bOK\b',lambda m:'Okay' if not v[:m.start()].strip(" .'") or v[:m.start()].rstrip()[-1:] in '.!?-@}' else 'okay',v)),('sigh',lambda v:re.sub(r'\*[A-Z][a-z]+\*',lambda m:m[0].lower(),v)),('club',lambda v:re.sub(r'\b(?<!a )(handicrafts|kendo|drama|art|film|computer) club\b',lambda m:m[1].capitalize()+' Club',v))]
for f in sorted(glob.glob('work/translation/en/text/*.json')):
    n=os.path.basename(f)[:-5]; t=json.load(open(f,encoding='utf-8')); ch=False
    if n=='1546': t0={'168','196','228'}
    else: t0=set()
    for k,v in t.items():
        if k in t0: continue      # developer route menu
        w=v
        for name,r in R:
            x=r(w)
            if x!=w: C[name]+=1; S[name].append((n,k,w,x)); w=x
        if w!=v: t[k]=w; ch=True
    if ch and W: json.dump(t,open(f,'w',encoding='utf-8'),ensure_ascii=False,indent=0)
print('WROTE' if W else 'DRY RUN',dict(C))
for n,l in S.items():
    for r in l[::max(1,len(l)//14)][:15]: print(n,r[0]+':'+r[1],r[2][:45],'->',r[3][:45])
