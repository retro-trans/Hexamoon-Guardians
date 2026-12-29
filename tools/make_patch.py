"""Make and test the xdelta patches: py -3.11 tools/make_patch.py VERSION [path to xdelta3.exe]  -> work/output/Hexamoon Guardians (English) vVERSION (Disc n).xdelta
Each patch is applied to a clean original and the result must equal the build, byte for byte. Both discs run in parallel."""
import sys,os,subprocess,hashlib,tempfile; from concurrent.futures import ThreadPoolExecutor
V=sys.argv[1]; X=sys.argv[2] if len(sys.argv)>2 else os.environ.get('XDELTA3','xdelta3')
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        while b:=f.read(1<<22): h.update(b)
    return h.hexdigest()
def one(d):
    s=f'Hexamoon Guardians (Japan) (Disc {d}).bin'; t=f'work/output/Hexamoon Guardians (English) (Disc {d}).bin'; p=f'work/output/Hexamoon Guardians (English) v{V} (Disc {d}).xdelta'; q=f'work/output/patchtest_{d}.bin'
    subprocess.run([X,'-e','-f','-9','-S','djw','-A','-s',s,t,p],check=True); subprocess.run([X,'-d','-f','-s',s,p,q],check=True)
    a,b,c=sha(s),sha(t),sha(q); os.remove(q); return f'Disc {d}: {"PATCH OK" if b==c else "PATCH FAILED"} {os.path.getsize(p)} bytes\n  original sha256 {a}\n  patched  sha256 {b}'
with ThreadPoolExecutor(2) as P: R=list(P.map(one,'12'))
open('work/output/checksums.txt','w').write(f'Hexamoon Guardians (English) v{V}\n'+'\n'.join(R)+'\n'); print('\n'.join(R)); sys.exit(any('FAILED' in r for r in R))
