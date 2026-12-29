"""Redraw image text. py -3.11 tools/images.py -> work/translation/en/images/<entry>.bin + previews in work/ui/images/"""
import sys,os,struct,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from collections import Counter
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from hexbin import Arc; import ike,tim4
A=Arc('work/source/disc1/HEXAMOON.BIN'); OUT='work/translation/en/images/'; PV='work/ui/images/'
FT=lambda f,s: ImageFont.truetype('C:/Windows/Fonts/'+f,s)
def raw(n):
    b=A.get(n); return ike.dec(b)[0][:ike.dlen(b)] if b[:2]==b'\x9d\x89' else b
def rgb(n):
    b=raw(n); i,s=tim4.load(b); c=tim4.clut(b)[0].astype(int); return b,i,s,c,np.stack([(c&31)*8,(c>>5&31)*8,(c>>10&31)*8],-1)[i].astype(float)
def store(n,b,pv=None):
    c=ike.comp(b,header=A.get(n)); cap=(A.e[n][2]+2047)//2048*2048
    if len(c)>cap: raise SystemExit(f'image {n}: {len(c)}>{cap}')
    open(f'{OUT}{n}.bin','wb').write(c)
    if pv is not None: Image.fromarray(np.clip(pv,0,255).astype('u1')).save(f'{PV}{n}.png')
    return len(c),cap
def requant(n,img):
    """img float RGB -> 8bpp TIM like entry n. Pure black stays colour 0 of the original palette (transparent)."""
    b,i,s,c,old=rgb(n); q=(np.clip(img,0,255)//8).astype(int); blk=(q.sum(-1)==0)
    keep0=int(c[i[0,0]]) if (c==0).any() else None
    P=Image.fromarray((q*8).astype('u1')).quantize(254,method=Image.MEDIANCUT,dither=Image.Dither.NONE)
    pal=np.array(P.getpalette()[:254*3]+[0]*(762-len(P.getpalette()[:762]))).reshape(-1,3)//8; ix=np.array(P).astype(int)+1; ix[blk]=0
    stp=0x8000 if (c[1:]&0x8000).mean()>.5 else 0
    v=np.zeros(256,'<u2'); v[1:255]=(pal[:,0]|pal[:,1]<<5|pal[:,2]<<10)|stp; v[1:255][v[1:255]==0]=0x8000
    v[0]=c[0] if c[0] in(0,0x8000) else 0
    b2=bytearray(b); b2[20:20+512]=v.tobytes(); i2,s2=tim4.load(bytes(b2)); out=s2(ix)
    vv=v.astype(int); return out,np.stack([(vv&31)*8,(vv>>5&31)*8,(vv>>10&31)*8],-1)[ix]
def mask(size,items):
    m=Image.new('L',size); d=ImageDraw.Draw(m)
    for x,y,t,f,a in items: d.text((x,y),t,font=f,fill=255,anchor=a)
    return m
TITLES={1429:['Accolade'],1430:['The Enemy','Is a Princess'],1431:['Challenge of the','Steel Blue Demon'],1432:['Do or Die! Steel Demon','Battle Formation'],
 1433:['Unmask the','Steel Puppet!'],1434:['Strike the Enemy','in the Sea!'],1435:['Assemble!','The Six Guardians'],1436:['Farewell,','Tsukinoha Academy!'],
 1437:['Conflict of','Betrayal'],1438:['Steel Demon','Dragon']}
def clean_sky():
    """darkest-of-10 cards, then diffuse over leftover blue/purple lettering"""
    S=np.stack([rgb(n)[4] for n in TITLES]); o=np.argsort(S.sum(-1),0)[1]; bg=np.take_along_axis(S,o[None,...,None],0)[0]
    bg[184:236,196:320]=bg[184:236,72:196][:,::-1]
    r,g,b=bg[...,0],bg[...,1],bg[...,2]; band=np.zeros(r.shape,bool); band[62:142,34:215]=True
    yy,xx=np.mgrid[:240,:320]; d=np.hypot(yy-93,xx-156); moon=d<41
    spread=S.sum(-1).std(0)>40
    m=band&(((b-g>8)&spread)|(moon&(b-g>-4)&(xx<172)&spread)|(moon&(b-g>3)))
    M=Image.fromarray((m*255).astype('u1')).filter(ImageFilter.MaxFilter(3)); m=(np.array(M)>0)&band&~((d>40)&(d<44))
    out=bg.copy(); out[m]=np.nan
    for side in (moon,~moon):                        # diffuse inside and outside the moon separately
        w=(side&~m).astype(float); v=np.where(w[...,None]>0,bg,0); todo=side&m
        for _ in range(400):
            nw=sum(np.roll(w,k,ax) for ax in(0,1) for k in(1,-1)); nv=sum(np.roll(v*w[...,None],k,ax) for ax in(0,1) for k in(1,-1))
            u=todo&(nw>0); v[u]=nv[u]/nw[u][:,None]; w[u]=1
        out[todo]=v[todo]
    k=~moon; out[k]=np.minimum(out[k],out[k].min(-1,keepdims=True)+7)
    rng=np.random.default_rng(1); out[m]+=rng.normal(0,3,(m.sum(),1)); return np.clip(np.nan_to_num(out),0,255)
def titles():
    bg=clean_sky()
    for k,(n,t) in enumerate(TITLES.items()):
        img=bg.copy(); z=25
        while max(FT('georgiaz.ttf',z).getlength(x) for x in t)>276: z-=1   # keep 20 px clear of both screen edges (overscan)
        f=FT('georgiaz.ttf',z); g=FT('georgia.ttf',21)
        it=[(28,64,t[0],f,'ls')] if len(t)==1 else [(20,94,t[0],f,'ls'),(302,130,t[1],f,'rs')]
        if len(t)==1: it=[(30,96,t[0],FT('georgiaz.ttf',34),'ls')]
        it2=[(306,211,f'Episode {k+1}',g,'rs')]
        for its,top,bot in ((it,(236,214,246),(120,88,168)),(it2,(225,225,230),(120,120,135))):
            m=mask((320,240),its); sh=np.array(m.filter(ImageFilter.GaussianBlur(1.2))).astype(float)/255
            sh=np.roll(np.roll(sh,4,1),4,0)[...,None]; img=img*(1-sh*.9)+np.array((16,36,140.))*sh*.9
            o=np.array(m.filter(ImageFilter.MaxFilter(3))).astype(float)[...,None]/255; img=img*(1-o*.8)+np.array((24,12,48.))*o*.8
            ys=np.arange(240)[:,None,None]; yy=np.array([i[1] for i in its]); q=np.zeros((240,1,1))
            for y in yy: q=np.where((ys>y-24)&(ys<=y+7),(ys-(y-20))/22,q)
            q=np.clip(q,0,1); col=np.array(top)*(1-q)+np.array(bot)*q; a=np.array(m).astype(float)[...,None]/255; img=img*(1-a)+col*a
        out,pv=requant(n,img); print(n,store(n,out,pv))
DATES={235:('March 10','Monday'),236:('March 11','Tuesday'),237:('March 12','Wednesday'),238:('March 13','Thursday','Exam Day'),240:('March 18','Tuesday'),
 264:('April 8','Tuesday'),289:('April 9','Wednesday'),305:('April 14','Monday'),313:('April 16','Wednesday')}
def dates():
    for n,t in DATES.items():
        b,i,s,c,old=rgb(n); H,Wd=i.shape; img=np.zeros((H,Wd,3)); cx=230 if n==238 else None
        ys,xs=np.where(old.sum(-1)>60); cx=(xs.min()+xs.max())//2; y0=ys.min()
        its=[(cx,y0,t[0],FT('arialbd.ttf',38),'mt',(255,255,255)),(cx,y0+44,t[1],FT('arialbd.ttf',22),'mt',(255,255,255))]
        if len(t)>2: its.append((cx,y0+80,t[2],FT('arialbd.ttf',38),'mt',(255,240,0)))
        for x,y,tx,f,a,col in its:
            f2=f
            while f2.getlength(tx)>2*min(cx,Wd-cx)-8: f2=FT('arialbd.ttf',f2.size-1)
            m=np.array(mask((Wd,H),[(x,y,tx,f2,a)])).astype(float)[...,None]/255; img=img*(1-m)+np.array(col)*m
        out,pv=requant(n,img); print(n,store(n,out,pv))
PLATES='Daichi Muse Diana Artemis Rune Selene Kaguya Mutsumi Daiba Ashiura Iwama Yagi Shin Urania Ishtar Jersey Doctor Principal Kama Girl Woman Man Soldier Kyuzo Imamiya Inukuma Kurume Yagami Kotani Voice Janitor Iwata Mafune Serizawa Teacher Chef Schoolboy Schoolgirl Everyone Both Puppet Folgore Amergin MacCool Lynceus Bragan Pryderi Castlion Gwydion Va•Hara Tyndareus ???'.split()
def plates():
    b=raw(88); i,s=tim4.load(b); P=np.stack([i[48+16*(n//4):64+16*(n//4),64*(n%4):64*(n%4)+64] for n in range(52)])
    bg=np.array([[Counter([v for v in P[:,y,x].tolist() if v not in(2,15)] or [2]).most_common(1)[0][0] for x in range(64)] for y in range(16)])
    for n,t in enumerate(PLATES):
        t=t.replace('•',' '); f=FT('tahomabd.ttf',11)
        if f.getlength(t)>54: f=FT('ARIALNB.TTF',13)
        m=Image.new('1',(64,16)); d=ImageDraw.Draw(m); d.fontmode='1'; w=round(f.getlength(t)); d.text(((64-w)//2,12),t,font=f,fill=1,anchor='ls'); m=np.array(m)   # shared baseline, so narrow names keep their tails inside the frame (playtest B02)
        o=np.zeros((18,66),bool)
        for dy in(0,1,2):
            for dx in(0,1,2): o[dy:dy+16,dx:dx+64]|=m
        p=bg.copy(); p[o[1:17,1:65]]=2; p[m]=15; i[48+16*(n//4):64+16*(n//4),64*(n%4):64*(n%4)+64]=p
    out=s(i); print('plates',store(88,out)); c=tim4.clut(out)[3].astype(int)
    Image.fromarray(np.stack([(c&31)*8,(c>>5&31)*8,(c>>10&31)*8],-1)[i].astype('u1')).resize((768,768),0).save(PV+'88.png')
def diffuse(im,m,noise=0,seed=2):
    """fill masked pixels from their surroundings"""
    w=(~m).astype(float); v=np.where(m[...,None],0,im).astype(float)
    while (m&(w==0)).any():
        nw=sum(np.roll(w,k,ax) for ax in(0,1) for k in(1,-1)); nv=sum(np.roll(v*w[...,None],k,ax) for ax in(0,1) for k in(1,-1))
        u=m&(w==0)&(nw>0); v[u]=nv[u]/nw[u][:,None]; w[u]=1
    if noise: v[m]+=np.random.default_rng(seed).normal(0,noise,(m.sum(),1))
    return np.clip(v,0,255)
def grow(m,k): return np.array(Image.fromarray((m*255).astype('u1')).filter(ImageFilter.MaxFilter(k)))>0
def over(img,m,col): a=np.asarray(m).astype(float)[...,None]/255; return img*(1-a)+np.array(col,float)*a
def vow():
    _,_,_,_,old=rgb(90); H,W=old.shape[:2]; img=np.zeros((H,W,3)); f=FT('timesbd.ttf',14)
    for y,parts in VOW:
        x=20
        for t,col in parts:
            z=f if not col else FT('timesbd.ttf',17); m=Image.new('L',(W,H)); ImageDraw.Draw(m).text((x,y),t,font=z,fill=255,anchor='ls')
            img=np.maximum(img,over(img,m.filter(ImageFilter.GaussianBlur(1.6)),col or (190,190,190))); img=over(img,m,col or (255,255,255)); x+=z.getlength(t)
        if x>312: raise SystemExit(f'vow too wide {x}')
    out,pv=requant(90,img); print(90,store(90,out,pv))
CAL={380:('May',252,106,40,26),1375:('June',284,82,30,40),1377:('July',60,106,40,26),1378:('August',138,106,40,26)}
def calendars():
    for n,(mon,x,y,w,h) in CAL.items():
        im=rgb(n)[4]; H,W=im.shape[:2]; box=np.zeros((H,W),bool); box[y:y+h,x:x+w]=True
        cy=(im[...,1]>185)&(im[...,2]>185)&(im[...,0]<150)&box; im=diffuse(im,grow(cy,3)&box)
        t=np.zeros((H,W),bool); t[9:30,144:182]=True; dark=(im.sum(-1)<520)&t; im=diffuse(im,grow(dark,5)&t,3)
        im=over(im,mask((W,H),[(163,27,mon,FT('georgiai.ttf',18),'ms')]),(16,12,10))
        f=FT('comicbd.ttf',11); a=mask((W,H),[(x+2,y-1,'Full',f,'lt'),(x+(3 if n==1375 else 9),y+11,'Moon',f,'lt')])
        im=over(im,a.filter(ImageFilter.MaxFilter(3)).point(lambda v:v*.45),(20,60,110)); im=over(im,a,(80,250,250))
        out,pv=requant(n,im); print(n,store(n,out,pv))
def boards():
    rng=np.random.default_rng(5)
    for n,lines,fs,step,x0,y0,col in ((381,['Cafe','Play!','Flee Market','Hawnted Howse','Ring Toss','Shooting Game','Takoyaki'],19,23.5,34,16,(214,222,214)),(383,['About','Ghosts'],62,78,28,46,(232,200,214))):
        im=rgb(n)[4]; H,W=im.shape[:2]; m=grow(im.sum(-1)>210,5); im=diffuse(im,m,3)
        a=Image.new('L',(W,H)); d=ImageDraw.Draw(a); f=FT('segoeprb.ttf',fs)
        for k,t in enumerate(lines):
            y=y0+k*step
            if n==381: d.ellipse((x0-16,y-3,x0-10,y+3),outline=255,width=1)
            d.text((x0+(0 if n==381 else 40*k),y),t,font=f,fill=255,anchor='lm')
        g=np.array(a).astype(float)*np.clip(rng.normal(.86,.16,(H,W)),0,1); im=over(im,np.clip(g,0,255),col)
        out,pv=requant(n,im); print(n,store(n,out,pv))
CARDS={864:["Ashiura's Room",'Night'],891:['Dorm Entrance','Morning'],896:['Pet Shop'],909:['Dorm Entrance','Evening'],918:['School Roof','Evening'],1082:['Cafeteria','Evening'],1083:['Zagreus B'],1160:['School Hallway','Night'],
 1161:['Home Ec Room','Night'],1162:['Home Ec Room'],1357:["Kaguya's Room"],1359:["Selene's Room"],1368:['Yagi Inn','Hallway, Evening']}
def cards():
    """development stand-in cards that scripts still reference"""
    for n,t in CARDS.items():
        H,W=rgb(n)[4].shape[:2]; a=mask((W,H),[(W//2,60+46*k,x,FT('georgia.ttf',34),'mm') for k,x in enumerate(t)])
        out,pv=requant(n,over(np.zeros((H,W,3)),a,(248,248,248))); print(n,store(n,out,pv))
VOW=[(30,[('Now my body turns to purest steel\u2014',0)]),(70,[('Now my heart is blood that fears no pain',0)]),(110,[('Now I stand with you\u2014',0)]),(151,[('With the Steel Demon God, ',0),('Dolgaiar',(230,0,40)),('\u2014!',0)])]
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); os.makedirs(PV,exist_ok=True)
    for f in sys.argv[1:] or ['titles','dates','plates','vow','calendars','boards','cards']: globals()[f]()
