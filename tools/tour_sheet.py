"""Combine scene tour sheets: py -3.11 tools/tour_sheet.py CODE ... -> work/source/prev.png"""
import sys,os; from PIL import Image,ImageDraw
C=[c for c in sys.argv[1:] if os.path.exists(f'work/source/tour/{c}.png')]; W=2; O=Image.new('RGB',(966*W,(len(C)+W-1)//W*484),(60,0,60))
for k,c in enumerate(C):
    i=Image.open(f'work/source/tour/{c}.png').copy(); ImageDraw.Draw(i).text((3,3),c,fill=(255,255,0)); O.paste(i,(k%W*966,k//W*484))
s=min(1,1932/O.width,1900/O.height); O.resize((int(O.width*s),int(O.height*s)),Image.LANCZOS).save('work/source/prev.png'); print(C)
