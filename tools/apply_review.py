"""Merge review fixes: work/translation/en/review/<entry>.json {id: new English} -> text/<entry>.json, then run the checker on those entries.
py -3.11 tools/apply_review.py <entry> ...   Every id must already exist; prints how many rows changed."""
import sys,json,subprocess
T='work/translation/en/'
for n in sys.argv[1:]:
    t=json.load(open(f'{T}text/{n}.json',encoding='utf-8')); r=json.load(open(f'{T}review/{n}.json',encoding='utf-8')); bad=[k for k in r if k not in t]
    if bad: raise SystemExit(f'{n}: unknown ids {bad[:9]}')
    c=sum(t[k]!=v for k,v in r.items()); t.update(r); json.dump(t,open(f'{T}text/{n}.json','w',encoding='utf-8'),ensure_ascii=False,indent=0); print(n,len(r),'fixes,',c,'changed')
sys.exit(subprocess.run([sys.executable,'tools/check.py',*sys.argv[1:]]).returncode)
