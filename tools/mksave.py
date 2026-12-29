"""Debug saves: build a memory card whose 10 slots start at chosen scene codes.
py -3.11 tools/mksave.py OUT.mcd CODE [CODE ...]      (codes: see SCENES; needs work/source/card_ep1.mcd, any real save of this game)
Slot n = 12 bytes at block 1 + 0x200 + 12*n: u32 play time (1/60 s, 0 = empty), u32 scene code, u16 1, u16 1. No checksum."""
import sys,struct
SCENES={20100:'Ep.1 battle',2000:'Ep.2',20200:'Ep.2 battle',3000:'Ep.3',20300:'Ep.3 battle',4000:'Ep.4',20400:'Ep.4 battle',5000:'Ep.5',20500:'Ep.5 battle',6000:'Ep.6',20600:'Ep.6 battle',7000:'Ep.7',20700:'Ep.7 battle',8000:'Ep.8',8020:'Sports festival',9000:'Ep.9',20900:'Ep.9 battles',21000:'',21100:'',21200:'',21300:'',10000:'Ep.10',21400:'Ep.10 battle',21700:'Final battle',10010:'',10020:'Epilogue'}
def make(src,codes):
    b=bytearray(open(src,'rb').read()); o=8192+0x200; b[o:o+128]=bytes(128)
    for i,c in enumerate(codes): b[o+12*i:o+12*i+12]=struct.pack('<2I2H',(i+1)*3600*10,c,1,1)
    return bytes(b)
if __name__=='__main__':
    c=[int(x) for x in sys.argv[2:]]; assert 0<len(c)<=10 and all(x in SCENES for x in c),sorted(SCENES)
    open(sys.argv[1],'wb').write(make('work/source/card_ep1.mcd',c)); print([SCENES[x] or x for x in c])
