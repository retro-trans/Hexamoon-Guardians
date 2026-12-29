"""Redraw the staff roll (entry 3579 items 1-38) -> work/translation/en/images/3579.<item>.tim + previews."""
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image,ImageDraw,ImageFont,ImageFilter
import tim4; from images import A,FT,OUT,PV
from nested import items
R,N='r','n'   # role (right edge 190), name (right edge 314)
C={2:[('c',127,'Daichi Goudou','Kenichi Suzumura'),('c',153,'Muse','Yukiko Mannaka'),('c',205,'Mutsumi Hazuki','Yuka Imai')],
3:[('c',101,'Diana','Yumi Kakazu'),('c',127,'Artemis','Satsuki Yukino'),('c',153,'Rune','Naoko Takano'),('c',179,'Selene','Maria Yamamoto'),('c',205,'Kaguya','Kikuko Inoue')],
4:[('c',101,'Shin','Yasunori Matsumoto'),('c',127,'Ishtar','Akiko Hiramatsu'),('c',153,'Urania','Takeharu Onishi'),('c',205,'Va Hara','Norio Wakamoto')],
5:[('c',127,'Mitsuru Daiba','Nobuo Tobita'),('c',153,'Yayoi Ashiura','Junko Noda'),('c',179,'Genjirou Iwama','Masaki Aizawa'),('c',205,'Hitomi Yagi','Atsuko Enomoto')],
6:[('c',75,'Dr. Kama','Takuma Suzuki'),('c',101,'Jersey','?'),('c',127,'Kyuzo','Hiroyuki Yoshino'),('c',153,'Kotani','Shinichi Nakamura'),('c',179,'Yagami','Akinori Sudo'),('c',205,'Inukuma','Hiroshi Iida')],
8:[(R,48,'Producer'),(N,64,'Yasushi Watanabe'),(R,96,'Original Concept / Storyboards'),(N,112,'Atsuhiko Sugita'),(R,128,'Character Design /'),(R,144,'Event Art Director'),(N,160,'Noritaka Suzuki'),(R,176,'Design Work'),(R,192,'Supervisor'),(N,208,'Kazuki Hajime')],
9:[(R,112,'Structure / Setting Research'),(N,128,'Akira Tanizaki'),(R,160,'Script'),(N,176,'Toshizo Nemoto'),(N,192,'Shunpei Narai'),(N,208,'Kuniharu Miyake')],
10:[(R,112,'Opening /'),(R,128,'Battle Movie Director'),(N,144,'Yasuchika Nagaoka'),(R,176,'Face Animation /'),(R,192,'Story Movie Director'),(N,208,'Jun Kawagoe')],
11:[(R,80,'Game Director'),(N,96,'Kuniharu Miyake'),(R,128,'Planner'),(N,144,'Kunihiko Kimura'),(R,176,'Programmers'),(N,192,'Jun Masui'),(N,208,'Mitsugu Hara')],
12:[(R,112,'Graphics'),(N,128,'Daigoro Kikuta'),(N,144,'Takahito Amada'),(N,160,'Masakazu Takeishi'),(R,192,'Game Production Management'),(N,208,'Takao Ike')],
13:[(R,128,'Chief Animation Director'),(N,144,'Naoyuki Konno'),(R,176,'Assistant Animation Directors'),(N,192,'Hideaki Matsuoka'),(N,208,'Kazuhiro Sasaki')],
14:[(R,48,'Key Animation')]+[(k,64+16*i,t) for i,(a,b) in enumerate([('Naoyuki Konno','Hideaki Matsuoka'),('Takamitsu Kondo','Hisashi Saito'),('Ken Otsuka','Kazuhiro Sasaki'),('Eiji Yasuhiko','Shinsuke Ishikawa'),('Masakatsu Sasaki','Kisei Yamada'),('Hiroshi Konno','Yuichi Tanaka'),('Mitsuru Ishihara','Yoshihiro Watanabe'),('Koji Akitaka','Jun Nakai'),('Ryo Inoguchi','Mitsujiro Okawa'),('Kenji Shinohara','Koichi Iwahata')]) for k,t in (('m',a),(N,b))],
15:[(R,128,'Key Animation Assistance'),(N,144,'Anime R'),(N,160,'Studio Mark'),(N,176,'Anime House'),(N,192,'Studio Argo'),(N,208,'Last House')],
16:[(R,128,'In-Between Animation'),(N,144,'Izumi Masui'),(N,160,'Hiroko Matsumoto'),(N,176,'Keiko Tanino'),(N,192,'Kazuyo Tominaga'),(N,208,'Hiromichi Mashiko')],
17:[(R,32,'In-Between Assistance')]+[(N,48+16*i,t) for i,t in enumerate(['Anime R','Anime Torotoro','Anime House','Anime Roman','Imagin','A.I.C','S.D.C','F.A.I','Garan','Studio Argo','Studio Victory'])],
18:[(N,48+16*i,t) for i,t in enumerate(['Studio Gash','Studio Theta','Studio Boomerang','Studio Bogey','Studio Mark','Studio One Pack','Tokyo Animation Center','Bee Train','Production I.G Niigata','Last House','Musashino Production'])],
19:[(R,48,'Art Director'),(N,64,'Toshiro Nozaki'),(R,96,'Art'),(N,112,'Studio HooBow'),(R,144,'Director of Photography'),(N,160,'Takanori Muramatsu'),(R,192,'Color Design'),(N,208,'Sachiko Harada')],
20:[(R,63,'Digital Paint')]+[(N,95+16*i,t) for i,t in enumerate(['Studio OX','Takanori Muramatsu','Akiko Tomono','Aiko Kawasaki','A.I.C Digital','F.A.I','M.I','Jack E'])],
21:[(N,80+16*i,t) for i,t in enumerate(['Studio Tarji','Tanto','T.D.I','Telecom Animation Film','Tokyo Kids','Visual Workshop','Rare Trick','Musashino Production','Hangzhou Feilong Animation Co., Ltd.'])],
22:[(R,48,'Animation'),(R,64,'Producer'),(N,80,'Bunichi Matsumoto'),(R,112,'Production Manager'),(N,128,'Kiyoaki Terashima'),(N,144,'Tamotsu Takeuchi'),(R,176,'Production Assistants'),(N,192,'Keigo Kamiyama'),(N,208,'Hiroshi Kataoka')],
23:[('o',49,'Opening Theme',11),('o',67,'"Moon Gazer"',18),('o',99,'Vocals: Oshu Kabuto',14),('o',119,'Lyrics: HEXAMOON GUARDIANS',14),('o',139,'Music: Koji Makaino',14),('o',159,'Arrangement: TEXAS BLONDS',14),('o',179,'Producer: Yuichi Sakaguchi',14),('o',200,'Theme Production: Rakukyo Group',14)],
24:[('o',47,'Ending Theme',11),('o',64,'"Kira Kira Kirari"',18),('o',95,'Vocals: Shiawase\u2665Croissant',14),('o',115,'Lyrics: Midori Kawana',14),('o',135,'Music: Midori Kawana',14),('o',155,'Arrangement: Tsukasa Nagoya',14),('o',177,'From the Shiawase\u2665Croissant release "Shiawase-san"',11),('o',189,'FSCA-10096',10),('o',202,'First Smile Entertainment',12)],
25:[(R,80,'Music Production'),(N,96,"T's MUSIC"),(R,128,'Sound Direction'),(N,144,'Yoshiyuki Kakuoka'),(R,176,'Music'),(N,192,'Yasutaka Hatade'),(N,208,'Yumi Asada')],
26:[(R,96,'Sound Data'),(N,112,'Hiroyuki Hamada'),(R,144,'Sound Effects'),(N,160,'Manabu Fujiki'),(R,192,'Voice Data Assistance'),(N,208,'Light Link Music')],
27:[(R,80,'Audio Director'),(N,96,'Hideyuki Tanaka'),(R,128,'Audio Production'),(N,144,'AUDIO TANAKA'),(R,176,'Casting'),(R,192,'Coordination'),(N,208,'Masahiko Takahashi (CPU)')],
28:[(R,33,'Sound Effects'),(N,48,'Yasuyuki Konno'),(R,72,'Mixer'),(N,88,'Yoshio Obara'),(R,112,'Engineer'),(N,128,'Chikako Abe'),(R,152,'Recording Studio'),(N,168,'Tabac'),(R,192,'Recording Script'),(N,208,'Platanus')],
29:[(R,33,'Assistant'),(R,49,'Producer'),(N,65,'Hikaru Tomimatsu'),(R,97,'Publicity'),(N,113,'Naoki Abe'),(R,144,'Marketing'),(N,160,'Suguru Miyamoto'),(N,176,'Masamichi Uchida'),(N,192,'Kenji Yanagisawa'),(N,208,'Wakayuki Ueda')],
30:[(R,63,'Title Logo Design'),(N,79,'Masayoshi Kojima (HPC)'),(R,111,'Package & Software'),(R,127,'Manual Production'),(N,144,'Aki Ito (SMC)'),(R,175,'Package & Software'),(R,191,'Manual Design'),(N,208,'Ryuzo Nagase (SMC)')],
31:[(R,144,'Playtesting'),(N,160,'Yohei Fukuda'),(N,176,'Jun Tsubota'),(N,192,'Yukiko Oba'),(N,208,'Seiki Sato')],
33:[('l',80,'Nippon Cultural Broadcasting "Hexamoon Guardians:',6),(N,96,'Kikuko and Maria\'s Wish upon the Moon"'),(N,129,'Kikuko Inoue'),(N,145,'Maria Yamamoto'),(N,176,'Yoshiyuki Katayose (Nippon Cultural)'),(N,192,'Otakky Sasaki (JCM)'),(N,208,'Takashi Ifukube (The News)')],
34:[(R,46,'Reporters'),(N,62,'Makoto Matsubara'),(N,78,'Naoki Watanabe'),(N,94,'Noriko Hikita'),('l',142,'"Hexamoon Guardians"',12),(N,158,'Nickname "Hekisan" Coined By'),(N,190,'Pen Name-Moon'),(N,206,'"A Walk by the Sea"')],
35:[('l',92,'Dengeki Comics EX',34),('l',108,'"Hexamoon Guardians"',60),('l',145,'MediaWorks',50),('l',160,'"Comic Dengeki Daioh" Editors',98),(N,192,'Jun Umezawa'),(N,208,'Naoki Iijima')],
36:[(N,46,'Masayoshi Okawa'),(N,63,'(First Smile Entertainment)'),(N,85,'Makoto Ito'),(N,101,'(First Smile Entertainment)'),(N,123,'Masahiro Fukaya'),(N,139,'(HPC)'),(N,161,'Mitsuyoshi Higashiyama'),(N,177,'Ain Yamashita'),(N,193,'Susumu Yamamoto'),(N,209,'Akira Seiki')],
37:[('o',74,'Production',15),('o',112,'Increment P',15),('o',134,'Studio OX',15),('o',156,'ZeroSystem',15)],
38:[('o',90,'Planning & Production',15),('o',112,'Increment P',15)]}
KEEP_Y={38:190}   # rows from here down stay (already English)
LEFT={8:((119,137),(167,185)),10:((167,201),),25:((119,137),),30:((54,72),(102,120),(166,184))}
def erase(im,n):
    r,g,b=im[...,0],im[...,1],im[...,2]; mx=im.max(-1); mn=im.min(-1); H,W=r.shape
    core=(mn>125)&(mx-mn<70); teal=(g>r+38)&(b>r+38)&(abs(g-b)<40)
    if n not in(33,34,35,23,24,37,38):
        strip=np.ones(H,bool)                      # rows where the original text reaches into the STAFF strip
        for a,b_ in LEFT.get(n,()): strip[a:b_]=False
        core[strip,:58]=False
    core[:24]=False; core[KEEP_Y.get(n,222):]=False
    # core must sit next to teal glow, which keeps bright art out
    t=np.array(Image.fromarray((teal*255).astype('u1')).filter(ImageFilter.MaxFilter(5)))>0; core&=t
    m=np.array(Image.fromarray((core*255).astype('u1')).filter(ImageFilter.MaxFilter(9)))>0
    w=(~m).astype(float); v=np.where(m[...,None],0,im).astype(float)
    while (m&(w==0)).any():
        nw=np.zeros_like(w); nv=np.zeros_like(v)
        for ax in(0,1):
            for k in(1,-1):
                a=np.roll(w,k,ax); q=np.roll(v,k,ax); nw+=a; nv+=q*a[...,None]
        u=m&(w==0)&(nw>0); 
        if not u.any(): break
        v[u]=nv[u]/nw[u][:,None]; w[u]=1
    return v,m
def fit(t,s,mw):
    for fn in('arialbd.ttf','ARIALNB.TTF'):
        for z in range(s,s-(2 if fn[0]=='a' else 5),-1):
            f=FT(fn,z)
            if f.getlength(t)<=mw: return f
    raise SystemExit(f'too wide: {t}')
def card(n,b):
    i,save=tim4.load(b); c=tim4.clut(b)[0].astype(int); pal=np.stack([(c&31)*8,(c>>5&31)*8,(c>>10&31)*8],-1).astype(float)
    im=pal[i]; H,W=i.shape; v,m0=erase(im,n); m=Image.new('L',(W,H)); d=ImageDraw.Draw(m)
    for e in C[n]:
        k,y=e[0],e[1]
        if k=='c':
            d.text((202,y),e[2]+':',font=fit(e[2]+':',14,130),fill=255,anchor='rm'); d.text((314,y),e[3],font=fit(e[3],13,107),fill=255,anchor='rm')
        elif k==R: f=fit(e[2],13,180); d.text((max(188,8+f.getlength(e[2])),y),e[2],font=f,fill=255,anchor='rm')
        elif k==N: d.text((314,y),e[2],font=fit(e[2],13,300 if n!=14 else 104),fill=255,anchor='rm')
        elif k=='m': d.text((206,y),e[2],font=fit(e[2],13,104),fill=255,anchor='rm')
        elif k=='l': d.text((e[3],y),e[2],font=fit(e[2],13,312-e[3]),fill=255,anchor='lm')
        else: f=FT('arialbd.ttf',e[3]) if '\u2665' not in e[2] else FT('seguisym.ttf',e[3]); d.text((160,y),e[2],font=f,fill=255,anchor='mm')
    g=np.array(m.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.6))).astype(float)[...,None]/255; g=np.clip(g*1.35,0,1)
    v=v*(1-g)+np.array((8,96,100.))*g; a=np.array(m).astype(float)[...,None]/255; v=v*(1-a)+np.array((232,240,240.))*a
    ch=m0|(g[...,0]>.04); q=i.copy(); P=v[ch]; ok=[k for k in range(len(c)) if c[k]!=0] or list(range(len(c)))
    D=((P[:,None]-pal[ok][None])**2*np.array((1,1.6,1.))).sum(-1); q[ch]=np.array(ok)[D.argmin(1)]
    return save(q),pal[q]
def main():
    its=items(A.get(3579)); os.makedirs(OUT,exist_ok=True)
    for n in C:
        b=its[n]; o,p=card(n,b); assert len(o)==len(b); open(f'{OUT}3579.{n}.tim','wb').write(o); Image.fromarray(p.astype('u1')).save(f'{PV}3579_{n}.png')
if __name__=='__main__': main()
