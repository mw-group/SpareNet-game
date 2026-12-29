from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageFilter,ImageEnhance
from pathlib import Path
import json
from rig import Reader
tmp=Path('tmp')
dark='#1b2224';ivory='#e5e1d7';sub='#cecfc6';ink='#1d2426';muted='#515956';accent='#de9346';pale='#afb5ae'
canvas=Image.new('RGB',(1600,4476),dark);d=ImageDraw.Draw(canvas)
def txt(x,y,text,size,col=ivory,font='Arial',align='lm'):
    face=ImageFont.truetype('/System/Library/Fonts/Supplemental/'+font+'.ttf',size)
    d.text((x,y),text,font=face,fill=col,anchor=align)
def bar(x,y,w,h,c):d.rectangle([x,y,x+w-1,y+h-1],fill=c)
def linear(x,y,text,col=muted):
    txt(x,y,'  '.join(text),13,col)
def asset(name):return Image.open(tmp/(name+'.png')).convert('RGBA')
def place(img,x,y,w,h):
    img=ImageOps.contain(img,(w,h),Image.Resampling.LANCZOS)
    canvas.paste(img,(int(x+(w-img.width)/2),int(y+(h-img.height)/2)),img)
def label(x,y,text,size,col=ivory):txt(x,y,text,size,col,'DIN Alternate Bold')
bar(40,30,6,86,accent)
label(68,56,'CANYON STATION',65)
linear(71,108,'EQUIPMENT    /    OLD SERVICE PISTOL',accent)
txt(1555,53,'FIELD STUDIES    02',24,ivory,'Arial','rm')
txt(1555,104,'2 MODELS      /      1 ATLAS      /      4096 PX',16,pale,'Arial','rm')
for i,prefix in enumerate(['vm','w']):
    top=146+954*i;name=prefix+'-pistol-old'
    r=Reader('out/'+name+'.glb')
    count=sum(r.j['accessors'][p['indices']]['count']//3 for m in r.j['meshes'] for p in m['primitives'])
    bar(0,top,1600,954,ivory);bar(0,top+651,1600,303,sub)
    bar(42,top+23,38,26,ink);txt(61,top+36,'0'+str(i+1),16,ivory,'Arial','mm')
    label(94,top+34,name,33,ink)
    txt(1554,top+36,('FIRST PERSON' if i==0 else 'WORLD')+f'     /     {count:,} TRIANGLES',16,muted,'Arial','rm')
    bar(42,top+68,1516,1,'#a7a69f')
    for x in (46,800,1554):
        bar(x-6,top+68,13,1,muted);bar(x,top+62,1,13,muted)
    linear(46,top+89,'SOFT LIGHT   /   ALL MAPS')
    linear(46,top+679,'BASE COLOUR ONLY')
    for k in range(2):
        place(asset('lit'+str(i)+str(k)),16+784*k,top+104,784,531)
        place(asset('base'+str(i)+str(k)),16+784*k,top+674,784,270)
label(40,2112,'DETAILS',36)
txt(1558,2113,'RING HAMMER      /      CRACKED WALNUT      /      BLUED STEEL',16,ivory,'Arial','rm')
for k in range(3):
    x=40+k*512;bar(x,2156,496,297,'#919694');place(asset('macro'+str(k)),x,2156,496,297)
label(40,2510,'PLAYER VIEW',36)
txt(1558,2510,'POLICE      /      65° VERTICAL      /      16:9      /      30 FPS',16,ivory,'Arial','rm')
bg=Image.open('sources/canyon.png').convert('RGB')
bg=ImageOps.fit(bg,(960,540),Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(3.3))
bg=ImageEnhance.Contrast(bg).enhance(.72);bg=ImageEnhance.Brightness(bg).enhance(1.14)
for i,(title,frame) in enumerate([('Idle',31),('Run',4),('Fire',2),('Aim',0),('Reload  /  Magazine clear',21),('Reload  /  Seating',47),('Empty reload  /  Slide release',58),('Look',26)]):
    x=40+768*(i%2);y=2550+478*(i//2)
    view=bg.copy();img=asset('game'+str(i));view.paste(img,(0,0),img)
    canvas.paste(view.resize((752,423),Image.Resampling.LANCZOS),(x,y))
    txt(x,y+446,'%02d'%(i+1),16,accent)
    txt(x+34,y+446,title,20)
    txt(x+750,y+446,'F  %02d'%frame,15,pale,'Arial','rm')
canvas.save('out/sheet.png')
canvas.resize((800,2238),Image.Resampling.LANCZOS).save('tmp/contact.png')
