"""Contact sheets. sheets.py <images_x.json> <prefix> [cols rows tw th]"""
import json,sys; from PIL import Image,ImageDraw; from multiprocessing import Pool
R=json.load(open(sys.argv[1])); pre=sys.argv[2]; C,Ro,W,H=map(int,sys.argv[3:7]) if len(sys.argv)>3 else (10,11,150,84)
seen={}; [seen.setdefault(x['hash'],x) for x in R]; U=list(seen.values())
def mk(k):
    S=Image.new('RGB',(C*W,Ro*(H+9))); d=ImageDraw.Draw(S)
    for q,x in enumerate(U[k*C*Ro:(k+1)*C*Ro]):
        im=Image.open(f"work/source/img/{x['hash']}.png"); im.thumbnail((W-2,H),Image.BILINEAR); X,Y=q%C*W,q//C*(H+9); S.paste(im,(X,Y+9)); d.text((X,Y-1),'.'.join(map(str,x['path'])),fill=(255,255,0))
    S.save(f'work/source/sheets/{pre}_{k:02d}.png')
if __name__=='__main__':
    n=(len(U)+C*Ro-1)//(C*Ro); print(len(U),'unique ->',n,'sheets'); Pool(3).map(mk,range(n))
