"""Independent leftover scan: every run of Shift-JIS kana/kanji in the overlays (after inserting the current translation) and the EXE, whether or not the
extractor knows it. py -3.11 tools/rawscan.py   (developer overlays excluded)"""
import sys,os,re,json,struct; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from hexbin import Arc; import build; from extract import BASE,isstr
K=re.compile(rb'(?:[\x81-\x84\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]|[\x20-\x7e])+'); J=re.compile('[ぁ-んァ-ヶ一-龥]')
DEV={1474,1480,1484,1489,1491,1492,1493,1555}
def scan(b,base):
    for m in K.finditer(b):
        try: s=m[0].decode('cp932')
        except UnicodeDecodeError: continue
        c=len(re.findall('[ぁ-ん]',s)); 
        if len(J.findall(s))>=2 and c>=1 and b[m.end():m.end()+1]==b'\0' or c>=3 or (len(J.findall(s))>=3 and b[m.end():m.end()+1]==b'\0' and re.fullmatch('[ぁ-んァ-ヶ一-龥々ー０-９Ａ-Ｚａ-ｚ、。！？…～・「」＿：　 -~]+',s) and max(m[0][::2])<0xa0 and sum(map(len,re.findall('[ -~]',s)))<=2): yield m.start(),s
if __name__=='__main__':
    a=Arc('work/source/disc1/HEXAMOON.BIN'); tot=0
    for n in range(1471,1567):
        if n in DEV: continue
        b=a.get(n); f=f'work/translation/en/text/{n}.json'
        if os.path.exists(f): b=build.rebuild(n,b,json.load(open(f,encoding='utf-8')))
        W=struct.unpack('<%dI'%(len(b)//4),b[:len(b)//4*4])
        for o,s in scan(b,BASE):
            tot+=1; lo=(BASE+o)&0xffff; u=[hex(i*4) for i,x in enumerate(W) if x&0xffff==lo and x>>26 in(9,13)]
            print(n,o,s[:40],'| align',o%4,'| lo16 users',u[:4])
    print(tot,'left in overlays')
