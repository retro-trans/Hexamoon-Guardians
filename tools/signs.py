"""Redraw Japanese signs inside event art. py -3.11 tools/signs.py [group..] -> work/translation/en/images/<entry>.bin
Only lettering pixels change; new pixels use the picture's own palette, so the rest of the art stays identical."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image,ImageDraw,ImageFont,ImageFilter
from images import rgb,store,diffuse,grow,over,FT
def get(n): return rgb(n)[4]
def put(n,new):
    b,i,s,c,old=rgb(n); ch=np.abs(new-old).max(-1)>4; ok=np.flatnonzero(c&0x7fff); P=np.stack([(c&31)*8,(c>>5&31)*8,(c>>10&31)*8],-1)[ok]
    ix=i.astype(int).copy(); px=new[ch]; ix[ch]=ok[np.concatenate([((px[k:k+2000,None]-P[None])**2).sum(-1).argmin(1) for k in range(0,len(px),2000)])]
    pv=np.stack([(c&31)*8,(c>>5&31)*8,(c>>10&31)*8],-1)[ix]; print(n,int(ch.sum()),'px',store(n,s(ix),pv)); return pv.astype(float)
def poly(im,pts): m=Image.new('L',(im.shape[1],im.shape[0])); ImageDraw.Draw(m).polygon(pts,fill=255); return np.array(m)>0
def box(im,b): m=np.zeros(im.shape[:2],bool); m[b[1]:b[3],b[0]:b[2]]=True; return m
def fill(im,m,src):
    """replace pixels m by spreading colours from src pixels only"""
    im=im.copy(); w=(src&~m).astype(float); t=np.where(w[...,None]>0,im,0)
    for _ in range(300):
        todo=m&(w==0)
        if not todo.any(): break
        nw=sum(np.roll(w,k,ax) for ax in(0,1) for k in(1,-1)); nv=sum(np.roll(t*w[...,None],k,ax) for ax in(0,1) for k in(1,-1)); u=todo&(nw>0)
        if not u.any(): break
        t[u]=nv[u]/nw[u][:,None]; w[u]=1
    g=m&(w>0); im[g]=t[g]; return im
def text(im,cx,cy,t,f,ang=0,Z=4,squeeze=1):
    """anti-aliased, optionally rotated text mask centred at cx,cy. f=(font,size), ang counter-clockwise"""
    F=FT(f[0],int(f[1]*Z)); l,tp,r,b=F.getbbox(t); m=Image.new('L',(r-l+4*Z,b-tp+4*Z)); ImageDraw.Draw(m).text((2*Z-l,2*Z-tp),t,font=F,fill=255)
    if squeeze!=1: m=m.resize((int(m.width*squeeze),m.height),Image.LANCZOS)
    m=m.rotate(ang,expand=True,resample=Image.BICUBIC); H,W=im.shape[:2]; M=Image.new('L',(W*Z,H*Z)); M.paste(m,(int(cx*Z-m.width/2),int(cy*Z-m.height/2))); return M.resize((W,H),Image.LANCZOS)
def keep(m,ok): return np.asarray(m).astype(float)*ok
def lum(im): return im.sum(-1)
def plaque():
    for n,area,col,lines in ((3,(107,184,174,331),(232,170,24),((152,256),(124,256))),(151,(109,199,179,352),(222,92,28),((156,270),(128,270)))):
        im=get(n); a=box(im,area); base=np.median(im[a],0); m=grow((im[...,0]-base[0]>28)&a,5)&a; im=diffuse(im,m)
        for (x,y),t in zip(lines,('TSUKINOHA','ACADEMY')):
            k=text(im,x,y,t,('georgiab.ttf',21 if len(t)>7 else 21),-90); im=over(im,k,col)
        put(n,im)
    im=get(267); a=box(im,(26,41,40,90))&~poly(im,[(37,95),(37,82),(39,72),(45,66),(60,60),(60,95)]); m=grow((im[...,0]-im[...,2]>25)&a,3)&a; im=diffuse(im,m)
    put(267,over(im,keep(text(im,32.5,64,'TSUKINOHA',('arialbd.ttf',8),-90),a),(206,160,84)))
def caption():
    im=get(212); a=box(im,(176,46,185,119)); im[a]=np.median(im[a][lum(im[a])>560],0); put(212,over(im,text(im,180.5,82,'LIVE AT THE GATE',('arialbd.ttf',8),-90),(16,8,12)))
def boards2():
    P={314:[(150,41),(158,41),(161,55),(166,53),(173,56),(174,62),(181,60),(181,54),(187,53),(190,63),(184,67),(182,80),(140,80),(152,66)],
       319:[(204,18),(210,18),(212,31),(215,23),(223,25),(233,28),(233,82),(203,82),(205,58),(200,58),(203,50),(196,47),(199,38),(206,35)]}
    for n,pp in P.items():
        im=get(n); man=grow(poly(im,pp),3); a=(box(im,(123,28,191,50))|box(im,(113,49,222,71)))&~man; r,g,b=im[...,0],im[...,1],im[...,2]
        Y=np.mgrid[:im.shape[0],:im.shape[1]][0]; right=222 if n==314 else 204
        man&=~(((im.min(-1)>70)&(np.abs(r-b)<34)&(g>=r-8)&(Y<64)&box(im,(113,49,right,64)))|((r>140)&(b>g+20)&(r-g>40)&box(im,(123,28,197,49))))
        a=(box(im,(123,28,191,50))|box(im,(113,49,222,71))|box(im,(198,47,(222 if n==314 else 204),50))|box(im,(212,43,(220 if n==314 else 212),50)))&~man
        base=np.median(im[box(im,(124,70,150,72))],0); m=grow((np.abs(im-base).max(-1)>34)&a,3)&a; im=fill(im,m,(np.abs(im-base).max(-1)<=34)); ok=~man
        rng=np.random.default_rng(7); ch=np.clip(rng.normal(.92,.12,im.shape[:2]),0,1)
        for t,x,y,fs,sq,col in (('WELCOME!',156,38.5,13,.8,(244,112,200)),('MUSE',133,60,17,.72,(240,244,240)),('&',161,60,17,.8,(240,244,240)),('DIANA',194,60,17,.78,(240,244,240))):
            im=over(im,keep(text(im,x,y,t,('segoeprb.ttf',fs),squeeze=sq),ok)*ch,col)
        put(n,im)
def curve(xs,ys): return np.poly1d(np.polyfit(xs,ys,3))
def along(im,t,f,x0,x1,base,Z=4):
    """letters standing on curve base(x) from x0 to x1"""
    F=FT(f[0],f[1]*Z); w=[F.getlength(c)/Z for c in t]; xs=np.linspace(x0,x1,2000); L=np.concatenate([[0],np.cumsum(np.hypot(np.diff(xs),np.diff(base(xs))))]); gap=(L[-1]-sum(w))/(len(t)-1); s=0; H,W=im.shape[:2]; M=Image.new('L',(W*Z,H*Z))
    for c,cw in zip(t,w):
        x=np.interp(s+cw/2,L,xs); y=base(x); an=-np.degrees(np.arctan(base.deriv()(x))); g=Image.new('L',(80*Z//2,80*Z//2)); q=g.width//2; ImageDraw.Draw(g).text((q,q),c,font=F,fill=255,anchor='ms'); g=g.rotate(an,center=(q,q),resample=Image.BICUBIC)
        M.paste(255,(int(x*Z)-q,int(y*Z)-q),g); s+=cw+gap
    print('  letter gap',round(gap,2)); return M.resize((W,H),Image.LANCZOS)
def arch():
    im=get(389); o=im.copy(); H,W=im.shape[:2]; yy,xx=np.mgrid[:H,:W]; lo=curve([55,80,100,120,150,180,200,212],[50,36.5,28.5,21.5,16,15.5,18.5,22]); up=curve([55,70,80,90,100,110],[25,16.5,11.5,6.5,2.5,-1.5])
    a=(yy<lo(xx)-1.5)&((xx>108)|(yy>up(xx)+2.5))&(xx>56)&(xx<214); r,g,b=im[...,0],im[...,1],im[...,2]; m=grow(((lum(im)<330)|(r>b+12))&a,3)&a; im=fill(im,m,a)
    base=np.poly1d(lo)-4.5; t='TSUKINOHA SUN MALL'; k=along(im,t,('ariblk.ttf',10),60,211,base); sh=Image.new('L',k.size); sh.paste(k,(1,1)); im=over(im,sh,(240,140,30)); im=over(im,k,(28,14,20)); new=put(389,im); d=np.abs(new-o).max(-1)>0
    for n in (391,392):
        q=get(n); same=np.abs(q-o).max(-1)<=64; q[d&same]=new[d&same]
        if n==391:
            z=box(q,(184,65,219,80)); red=(q[...,0]>150)&(q[...,1]<120)&z; print('  bubble px',int(red.sum()))
        put(n,q)
    im=get(732); H,W=im.shape[:2]; yy,xx=np.mgrid[:H,:W]; lo=curve([38,50,60,70,80,92],[33,24.5,18.5,12.5,6.5,0]); a=(yy<lo(xx)-1)&(xx>42)&(xx<90); m=grow(((lum(im)<330)|(im[...,0]>im[...,2]+12))&a,3)&a; im=fill(im,m,a)
    k=along(im,'TSUKI',('ariblk.ttf',15),45,98,np.poly1d(lo)-6); k=Image.fromarray(keep(k,yy<lo(xx)-1).astype('u1')); sh=Image.new('L',k.size); sh.paste(k,(1,1)); im=over(im,sh,(240,140,30)); put(732,over(im,k,(28,14,20)))
def inn():
    for n,(dx,dy) in {657:(0,0),661:(0,0),662:(0,0),710:(3,14)}.items():
        im=get(n); a=box(im,(111+dx,23+dy,227+dx,44+dy)); med=np.median(lum(im)[a]); dark=lum(im)<med*.72; ink=np.median(im[a&(lum(im)<med*.4)],0) if (a&(lum(im)<med*.4)).any() else im[a].min(0)
        m=grow(dark&a,5)&a; im=diffuse(im,m,2); put(n,over(im,text(im,168+dx,34+dy,'YAGI  INN',('segoeprb.ttf',19)),ink))
    im=get(660); r,g,b=im[...,0],im[...,1],im[...,2]; w=(r>95)
    for area,t,cx,cy in (((139,14,177,50),'YA',157,33),((226,14,262,50),'GI',242,33)):
        a=box(im,area)&~poly(im,[(246,8),(264,8),(264,27)]); m=grow(w&a,5)&a; im=diffuse(im,m); im=over(im,text(im,cx,cy,t,('segoeprb.ttf',24)),(222,214,236))
    a=box(im,(85,60,131,69)); im[a]=np.median(im[a],0); im=over(im,text(im,108,64,'YAGI INN',('arialbd.ttf',7)),(110,110,110)); put(660,im)
def bath():
    for n,t in ((910,'MEN'),(941,'WOMEN')):
        im=get(n); a=box(im,(147,33,196,46)); m=grow((lum(im)<np.median(lum(im)[a])*.86)&a,3)&a; im=diffuse(im,m); put(n,over(im,text(im,171,39.8,t,('georgiab.ttf',12)),(14,16,24)))
def notes():
    im=get(1200); a=poly(im,[(202,92),(229,89),(233,123),(204,126)]); im[a]=(248,248,248)
    for t,x,y,s in (('Gamma,',218,97,6.5),('So',216,106,11),('long!',218.5,116.5,9)): im=over(im,keep(text(im,x,y,t,('segoeprb.ttf',s),5),a),(12,12,16))
    put(1200,im); im=get(613); a=poly(im,[(272,12),(290,0),(319,0),(319,15),(281,36)]); im[a]=(248,248,248); im=over(im,keep(text(im,325,8,'CHANGING',('segoeprb.ttf',17),27),a),(8,8,8)); put(613,im)
def flood(ok,seeds):
    m=np.zeros(ok.shape,bool)
    for x,y in seeds: m[y,x]=ok[y,x]
    while 1:
        n=grow(m,3)&ok
        if n.sum()==m.sum(): return m
        m=n
def noren():
    S={689:dict(blue=(0,133),red=(163,320),men=(63,47),women=(241,47)),687:dict(blue=(187,320),red=(0,156),men=(255,47),women=(78,47)),693:dict(blue=(0,92),red=(120,303),men=(23,47),women=(203,47)),1194:dict(blue=(0,142),red=(170,320),men=(72,50),women=(246,50))}
    for n,s in S.items():
        im=get(n); H,W=im.shape[:2]; r,g,b=im[...,0],im[...,1],im[...,2]; yy,xx=np.mgrid[:H,:W]; Y=yy<130; pale=(im.min(-1)>176)&(np.abs(r-g)<30)&Y; cloth=np.zeros((H,W),bool); er=cloth.copy()
        for k in ('blue','red'):
            z=(xx>=s[k][0])&(xx<s[k][1])&Y; cl=z&((b>r+40)&(r<90)&(b>90)&(b<190)&(g<110)&(g>40) if k=='blue' else (r>g+35)&(r>b+35)&(r<140)&(g<62)); cl&=~box(im,(58,62,170,140)) if n==1194 else cl; near=grow(cl,3)
            p=pale&z
            # letter = pale area that touches cloth directly (hair is fenced off by black outlines)
            q=flood(p,[(x,y) for y,x in zip(*np.nonzero(p&near))][::3]+([(44,80),(42,72),(260,4)] if n==1194 else [])); mix=grow(q,5)&z&~q&(lum(im)>lum(im)[cl].mean()*.9 if cl.any() else z)&((b>=r-6)&(b>g) if k=='blue' else (r>=b-4)&(r>g)&(np.abs(g-b)<50))
            er|=q|mix; cloth|=cl
        im2=im.copy()
        for k in ('blue','red'):
            z=(xx>=s[k][0])&(xx<s[k][1])&Y; e=er&z; rim=grow(e,3)&z&~e&~cloth&(im.max(-1)-im.min(-1)<46); f=fill(im,e|rim,cloth&z)
            im2[e]=f[e]; im2[rim]=f[rim]*np.clip(lum(im)[rim]/690,0,1)[:,None]
        ok=(cloth|er)
        for k,t,fs in (('men','MEN',50),('women','WOMEN',36)):
            im2=over(im2,keep(text(im,s[k][0],s[k][1],t,('segoeprb.ttf',fs)),ok),(230,226,240))
        put(n,im2)
G=('plaque','caption','boards2','arch','inn','bath','notes','noren')
if __name__=='__main__':
    for f in sys.argv[1:] or G: globals()[f]()
    # the school plaque is stored once more inside container 3577
    import ike
    from images import OUT
    open(f'{OUT}3577.10050.tim','wb').write((lambda b:ike.dec(b)[0][:ike.dlen(b)])(open(f'{OUT}3.bin','rb').read()))
