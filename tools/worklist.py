"""Translator worklists: work/source/work/<entry>.txt, play order. Row: id<TAB>speaker<TAB>japanese.
'--' = page break (button wait), '==' = scene/branch label. Leading N##/T#/colour codes are shown and stay as {codes}."""
import json,re,os
NAMES='Daichi Muse Diana Artemis Rune Selene Kaguya Mutsumi Daiba Ashiura Iwama Yagi Shin Urania Ishtar Jersey Doctor Principal Kama LittleGirl Woman Man SteelSoldier Kyuzo Imamiya Inukuma Kurume Yagami Kotani MysteryVoice Janitor Iwata Mafune Serizawa Teacher Chef BoyStudent GirlStudent Everyone BothOfThem Puppet Folgore Amergin MacCool Lynceus Bragan Pryderi Castlion Gwydion VaHara Tyndareus ???'.split()
SKIP={1493,1492,1555,1474,1480,1484,1491,1489}
def codes(j):
    m=re.match(r'(?:N\d\d|T\d|[RGB][0-9A-Fa-f]{2}|!\d+|\*|\^\d\d)*',j); return m[0],j[m.end():]
def rows(n):
    d=json.load(open(f'work/source/script/{n}.json',encoding='utf-8')); out=[]; seen=set(); S=d['strings']
    ev=d['events']
    for i,e in enumerate(ev):
        if e['k']=='str':
            o=e['o']; s=S[str(o)]['jp'] if str(o) in S else S[o]['jp']
            if not re.search('[^\x00-\x7f]',s): continue
            nx=ev[i+1]['k'] if i+1<len(ev) else ''; c,t=codes(s)
            if s.startswith('ＴＡＬＫ') or s.startswith('ｂｔｌ') or s.startswith('ｍａ'): continue
            sp=e['spk'] or ''; sp='-' if sp in('','N99') else NAMES[int(sp[1:])]
            m=re.search(r'N(\d\d)',c)
            if m: sp=NAMES[int(m[1])] if int(m[1])<len(NAMES) else sp
            out.append((o,sp,(('{'+c+'}') if c else '')+t,nx=='print',o in seen)); seen.add(o)
        elif e['k']=='btn' and out and out[-1]!='--': out.append('--')
        elif e['k'] in('label','ret') and out and out[-1]!='==':
            if out[-1]=='--': out[-1]='=='
            else: out.append('==')
    for o,s in d['ptronly'].items():
        if re.search('[^\x00-\x7f]',s['jp']): c,t=codes(s['jp']); out.append((int(o),'table',(('{'+c+'}') if c else '')+t,False,False))
    return out
if __name__=='__main__':
    os.makedirs('work/source/work',exist_ok=True); T=0; rep=0
    for n in range(1471,1567):
        if n in SKIP: continue
        r=rows(n); k=0
        if not any(isinstance(x,tuple) for x in r): continue
        with open(f'work/source/work/{n}.txt','w',encoding='utf-8') as f:
            for x in r:
                if isinstance(x,str): f.write(x+'\n'); continue
                o,sp,t,pr,dup=x
                f.write(f"{'=' if dup else ''}{o}\t{sp}{'' if pr else '*'}\t{t}\n"); k+=not dup; rep+=dup
        T+=k
    print('unique ids',T,'repeats',rep)
