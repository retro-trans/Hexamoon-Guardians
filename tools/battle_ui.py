"""Redraw the battle sheets (container items 1006 commands, 1007 attack names, 1008 unit names)
-> work/translation/en/images/battle.<item>.tim (raw TIMs; build.py puts them in all 15 containers)."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from collections import Counter
from PIL import Image,ImageDraw
import tim4,nested; from images import A,FT,OUT,PV
F={'a':'...|...|##.|..#|.##|#.#|.##','b':'#..|#..|##.|#.#|#.#|#.#|##.','c':'...|...|.##|#..|#..|#..|.##','d':'..#|..#|.##|#.#|#.#|#.#|.##','e':'...|...|.#.|#.#|###|#..|.##',
'f':'..#|.#.|###|.#.|.#.|.#.|.#.','h':'#..|#..|##.|#.#|#.#|#.#|#.#','i':'#|.|#|#|#|#|#','k':'#..|#..|#.#|#.#|##.|#.#|#.#','l':'#|#|#|#|#|#|#','m':'.....|.....|####.|#.#.#|#.#.#|#.#.#|#.#.#',
'n':'...|...|##.|#.#|#.#|#.#|#.#','o':'...|...|.#.|#.#|#.#|#.#|.#.','p':'...|...|##.|#.#|#.#|##.|#..|#..','r':'...|...|#.#|##.|#..|#..|#..','s':'...|...|.##|#..|.#.|..#|##.','t':'.#.|.#.|###|.#.|.#.|.#.|..#',
'u':'...|...|#.#|#.#|#.#|#.#|.##','v':'...|...|#.#|#.#|#.#|.#.|.#.','y':'...|...|#.#|#.#|#.#|.##|..#|##.','A':'.##.|#..#|#..#|####|#..#|#..#|#..#','B':'###.|#..#|#..#|###.|#..#|#..#|###.','D':'###.|#..#|#..#|#..#|#..#|#..#|###.',
'E':'###|#..|#..|##.|#..|#..|###','H':'#..#|#..#|#..#|####|#..#|#..#|#..#','L':'#..|#..|#..|#..|#..|#..|###','M':'#...#|##.##|#.#.#|#.#.#|#...#|#...#|#...#','N':'#..#|##.#|##.#|#.##|#.##|#..#|#..#','R':'###.|#..#|#..#|###.|#.#.|#..#|#..#',
'S':'.##|#..|#..|.#.|..#|..#|##.','T':'###|.#.|.#.|.#.|.#.|.#.|.#.','W':'#.#.#|#.#.#|#.#.#|#.#.#|#.#.#|#.#.#|.#.#.',' ':'..'}
def small(t):
    m=np.zeros((9,200),bool); x=0
    for c in t:
        g=F[c].split('|')
        for y,r in enumerate(g):
            for k,v in enumerate(r): m[y,x+k]=v=='#'
        x+=len(g[0])+1
    return m[:,:x-1]
def tah(t,s=11,font='tahoma.ttf'):
    f=FT(font,s); w=int(f.getlength(t))+2; m=Image.new('1',(w,20)); d=ImageDraw.Draw(m); d.fontmode='1'; d.text((0,0),t,font=f,fill=1); m=np.array(m)
    ys=np.where(m.any(1))[0]; xs=np.where(m.any(0))[0]; base=f.getmetrics()[0]; top=base-round(s*.73)-1; return m[top:base+2,xs[0]:xs[-1]+1]
def put(i,m,x,y,fill,line=None,clip=None):
    """fill: index or list per row; outline drawn first"""
    h,w=m.shape
    x0,y0,x1,y1=clip or (0,0,i.shape[1],i.shape[0])
    if line is not None:
        for yy,xx in zip(*np.where(m)):
            for dy in(-1,0,1):
                for dx in(-1,0,1):
                    Y,X=y+yy+dy,x+xx+dx
                    if y0<=Y<y1 and x0<=X<x1: i[Y,X]=line
    for yy,xx in zip(*np.where(m)):
        Y,X=y+yy,x+xx
        if y0<=Y<y1 and x0<=X<x1: i[Y,X]=fill[min(yy,len(fill)-1)] if isinstance(fill,(list,tuple)) else fill
def rowmode(i,x0,y0,x1,y1,ok):
    for y in range(y0,y1):
        c=Counter(v for v in i[y,x0:x1].tolist() if v in ok); i[y,x0:x1]=c.most_common(1)[0][0] if c else i[y-1,x0]
SG=[10,15,15,15,15,10,9,9,9]
def cmd(b):
    i,s=tim4.load(b)
    i[11:119,2:48]=0; i[11:97,48:94]=0
    for k,t in enumerate(['Move','Attack','Heal','Rescue','Status','Wait','Normal','Special','Deadly']): put(i,small(t),6,14+12*k,SG,1)
    for k,t in enumerate(['Lnd','Air','Sea']): put(i,small(t),35,14+12*k,SG,1,(33,0,47,256))
    for k,t in enumerate(['Defense','Shock Def','Move','Terrain','Base Atk','Base Hit','Base Evd']): put(i,small(t),50,14+12*k,SG,1)
    rng=np.random.default_rng(3)
    i[210:223,97:99]=14; i[222,2:97]=13; i[209,95:99]=15          # last strokes and shadow of the old lettering beside and below the plaque text
    for x0,y0,x1,y1,t in ((2,194,79,206,'Is this OK?'),(2,210,97,222,'Pick a direction!')):   # yellow plaques: light texture without the lettering
        i[y0:y1,x0:x1]=np.where(rng.random((y1-y0,x1-x0))<.12,13,14); m=tah(t,12 if x1-x0<90 else 11,'tahomabd.ttf'); put(i,m,x0+max(1,(x1-x0-m.shape[1])//2),y0,[15,15,15,15,15,15,10,10,10,9,9,9,9],1,(x0-1,y0-2,x1+1,y1+1))
    i[210:220,189:246]=6; m=tah('Unavailable'); put(i,m,191,210,[9,10,15,15,15,15,10,9,9,9,9],1,(188,209,246,221))
    for cx,cy,t in ((131,139,'P'),(155,139,'S'),(181,143,'P'),(209,143,'S')):                 # physical / shock icons
        rowmode(i,cx-8,cy-7,cx+8,cy+6,(3,4,6,7)); m=tah(t,13,'tahomabd.ttf'); put(i,m,cx-m.shape[1]//2-0,cy-6,[10,10,15,15,15,15,15,10,9,9,9,9],1)
    return s(i),i
ATT=['Magnum Anchor','Plasma Blazer','Giant Strobe','Machine-Gun Peak','Hurricane Grappler','Diving Gimlet','Pulsar Fleuret','Mirage Scissor','Crescent Arabesque','Spiral Fang','Burning Storm','Ground Breaker','Tremble Detector','Induction Bolt','Geometro Blaster','Shining Scale Dance','Hellfire Roar','Phantom Dragon Burst','Dragriser','Geometro Blazer','Demon Dragon Slash'],\
 ['Graviton Punisher','Burning Drake','Hind Ripper','Ignis Fatuus','Lugen Lancer','Wabern Blitz','Schwarz Fuhrer','Kausal Grenze','Blood Crucify','Killing Spinner','Exhaust Wheeler','Poison Whip',"Heaven's Sight",'Eternal Abyss','Ray Compressor','Cross Fadeless','Demonica Scissor','Normal Attack',None,None,'Foyson Charge']
def attacks(b):
    i,s=tim4.load(b); bg=i[216:228,128:256].copy()
    for c,L in enumerate(ATT):
        for k,t in enumerate(L):
            i[12*k:12*k+12,128*c:128*c+128]=bg
            if t:
                m=tah(t)
                if m.shape[1]>120: m=small_or(t,120)
                put(i,m,128*c+(126-m.shape[1])//2,12*k,0,None,(128*c,12*k,128*c+127,12*k+11))
    return s(i),i
def small_or(t,w):
    for f,z in (('ARIALN.TTF',12),('ARIALN.TTF',11),('ARIALN.TTF',10)):
        m=tah(t,z,f)
        if m.shape[1]<=w: return m
    raise SystemExit('too wide '+t)
UN=['Dolgaiar','Zagreus','Osirius','Orpheus','Pentheus','Actaeon','Dragongaiar','De Linja','Ka Vine','Va Ruga','Sha Hara','Morgan le Fay','Leodegrance','Greisen','Scathach','Dian Cecht','Tir na Nog','Hypermnestra','De Ha Tire','Tuatha De Danann','Lleu Llaw Gyffes'],['Finndabair','Manawydan','Hyperm II']
def units(b):
    i,s=tim4.load(b); P=np.stack([i[12*k:12*k+12,:96] for k in range(21)]); bg=np.zeros((12,96),int)
    for y in range(12):
        for x in range(96):
            v=[q for q in P[:,y,x].tolist() if q not in ((1,12,13,14,15) if 5<=x<93 else (1,))]; bg[y,x]=Counter(v).most_common(1)[0][0] if v else (bg[y,x-1] if x else 10)
    f=[15]*11   # one light colour: the original's tan and brown lower rows sink into the strip with thin Latin letters (playtest B01)
    def strip(X,Y,t,fill):
        i[Y:Y+12,X:X+96]=bg; m=tah(t,10)
        if m.shape[1]>84: m=small_or(t,84)
        put(i,m,X+7,Y+1,fill,1,(X+5,Y+1,X+91,Y+11))
    for c,L in enumerate(UN):
        for k,t in enumerate(L): strip(96*c,12*k,t,f)
    strip(112,224,'Dolgaiar',f); strip(112,236,'Zagreus',f)
    i[93:103,116:204]=i[80:90,116:204]; put(i,tah('Dolgaiar'),119,94,f,1,(113,93,206,103))
    return s(i),i
def main():
    I=nested.items(A.get(1568))
    for n,fn in ((1006,cmd),(1007,attacks),(1008,units)):
        o,i=fn(I[n]); assert len(o)==len(I[n]); open(f'{OUT}battle.{n}.tim','wb').write(o)
        c=tim4.clut(o)[0].astype(int); Image.fromarray(np.stack([(c&31)*8,(c>>5&31)*8,(c>>10&31)*8],-1)[i].astype('u1')).resize((1024,1024),0).save(f'{PV}battle_{n}.png')
    b=A.get(88); import ike; pl=open(OUT+'88.bin','rb').read(); open(OUT+'battle.1012.tim','wb').write(ike.dec(pl)[0][:ike.dlen(pl)])
if __name__=='__main__': main()
