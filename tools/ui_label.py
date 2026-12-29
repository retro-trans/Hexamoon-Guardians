"""Draw labelled UI references: work/ui/screens/<screen>.png + the table below -> work/ui/<screen>.png and work/ui/ui.json (320x240 coordinates)."""
import json,os; from PIL import Image,ImageDraw,ImageFont
UI={
 'dialogue':{'nameplate':(8,173,65,15,'image: entry 88 / item 1012, 64x16 cells'),'text':(8,190,304,46,'3 lines, pitch 15, 304 px, auto-wrap by pixel'),'page_icon':(302,222,13,14,'image')},
 'choice':{'cursor':(8,192,300,15,'highlight bar, one row; rows start with 8 spaces = 24 px'),'choices':(32,190,280,46,'up to 3 rows, 280 px')},
 'options':{'labels':(68,99,97,46,'text 80013bf4, 80013c14; padded with spaces to the ON/OFF cells'),'values':(174,99,75,31,'ON/OFF must stay full-width')},
 'save_list':{'prompt':(20,14,280,14,'text'),'slots':(20,29,280,150,'10 slots, pitch 15'),'cancel':(20,179,280,14,'text')},
 'load_list':{'prompt':(20,14,280,14,'text'),'slots':(20,29,280,150,'10 slots, pitch 15; time + chapter name (max 11 characters)'),'return':(20,179,280,14,'text')},
 'battle_command':{'commands':(238,20,68,117,'image item 1006/1007 strips'),'status':(191,184,115,48,'unit name strip + FOYSON / VOLTAGE (image, already English)')},
 'battle_attack':{'attack_name':(41,161,131,18,'image item 1008 strips'),'numbers':(174,151,136,29,'OFF / HIT / CRI (image, already English)')},
 'disc_swap':{'message':(68,114,170,14,'text')},
}
if __name__=='__main__':
    f=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',15); out={}
    for s,E in UI.items():
        p=f'work/ui/screens/{s}.png'; out[s]={k:dict(x=v[0],y=v[1],w=v[2],h=v[3],note=v[4]) for k,v in E.items()}
        if not os.path.exists(p): print('no screen yet:',s); continue
        i=Image.open(p).convert('RGB').resize((960,720),Image.NEAREST); d=ImageDraw.Draw(i)
        for k,(x,y,w,h,_) in E.items():
            d.rectangle((x*3,y*3,(x+w)*3,(y+h)*3),outline=(255,60,220),width=2); b=d.textbbox((x*3,y*3-18),k,font=f); d.rectangle(b,fill=(0,0,0)); d.text((x*3,y*3-18),k,font=f,fill=(255,255,0))
        i.save(f'work/ui/{s}.png')
    json.dump(out,open('work/ui/ui.json','w',encoding='utf-8'),indent=1)
