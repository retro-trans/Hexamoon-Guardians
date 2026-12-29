"""Scan a file for Shift-JIS runs. Usage: sjis_scan.py <file> [minchars] [start] [end]"""
import sys,re
b=open(sys.argv[1],'rb').read(); mn=int(sys.argv[2]) if len(sys.argv)>2 else 4
s=int(sys.argv[3],0) if len(sys.argv)>3 else 0; e=int(sys.argv[4],0) if len(sys.argv)>4 else len(b)
R=re.compile(rb'(?:[\x20-\x7e\n]|[\x81-\x84\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]){%d,}'%mn)
D=re.compile(rb'(?:\x82[\x9f-\xf1]|\x83[\x40-\x96])')
sys.stdout.reconfigure(encoding='utf-8')
for m in R.finditer(b,s,e):
    if len(D.findall(m.group()))>=2:
        try: print(f'{m.start():x}\t{m.group().decode("cp932")!r}')
        except UnicodeDecodeError: pass
