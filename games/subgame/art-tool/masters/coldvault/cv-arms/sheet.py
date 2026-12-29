from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
import numpy as np
import math
rng=np.random.default_rng(92)
import json,struct
from pathlib import Path
def count(file):
    with open('out/'+file+'.glb','rb') as f:
        n=struct.unpack_from('<I',f.read(20),12)[0];model=json.loads(f.read(n))
    return sum(model['accessors'][m['primitives'][0]['indices']]['count']//3 for m in model['meshes'])
W=1600;H=145+2*675+2*968+467+2003
ink=(28,34,36);orange=(215,137,63);paper=(217,214,204);dim=(87,91,90)
sheet=Image.new('RGB',(W,H),ink)
dr=ImageDraw.Draw(sheet)
def panel(x,y,w,h,col):dr.rectangle((x,y,x+w-1,y+h-1),col)
def label(s,x,y,size=20,col=ink,anchor='lt',bold=0):
    f=ImageFont.load_default(size=size)
    dr.text((x,y),s,font=f,fill=col,anchor=anchor,stroke_width=bold,stroke_fill=col)
def tracking(s,x,y,size,col,gap=3):
    f=ImageFont.load_default(size=size)
    for c in s:
        dr.text((x,y),c,font=f,anchor='lt',fill=col)
        x+=dr.textlength(c,font=f)+gap
def photo(name,x,y,w,h):
    im=Image.open('tmp/'+name+'.png').convert('RGBA')
    im=im.crop(im.getbbox())
    im=ImageOps.contain(im,(w,h),Image.Resampling.LANCZOS)
    sheet.paste(im,(round(x+(w-im.width)/2),round(y+(h-im.height)/2)),im)
def mark(x,y,c):
    panel(x-6,y,13,1,c);panel(x,y-6,1,13,c)
def hero(name,x,y,w,h):
    im=Image.open('tmp/'+name+'.png').convert('RGBA')
    bg=Image.new('RGB',(w,h),(129,133,132))
    im=ImageOps.fit(im,(w,h),Image.Resampling.LANCZOS)
    bg.paste(im,(0,0),im)
    sheet.paste(bg,(x,y))
panel(40,31,6,82,orange)
label('CANYON STATION',68,34,61,paper,bold=1)
tracking('EQUIPMENT   /   CARBINE AND CREW',72,101,15,orange,3)
label('FIELD STUDIES     01',1553,42,25,paper,'rt')
label('4 MODELS     /     2 ATLASES     /     4096 PX',1553,89,17,(172,178,171),'rt')
y=145
for i,(name,info,h) in enumerate([('vm-rifle-carbine','FIRST PERSON',675),('w-rifle-carbine','WORLD',675),('arms-police','NAVY RIPSTOP   /   LEATHER',968),('arms-robber','ROLLED CANVAS   /   TAPE',968)]):
    panel(0,y,W,h,(226,223,214))
    panel(42,y+22,38,26,ink)
    label('0'+str(i+1),61,y+27,16,paper,'mt')
    label(name,96,y+19,30,ink,bold=1)
    label(info+'      /      '+format(count(name),',')+' TRIANGLES',1553,y+28,16,dim,'rt')
    panel(44,y+64,1512,1,(165,164,157))
    for x in [45,800,1555]:mark(x,y+64,dim)
    for mode in (0,1):
        base=y+66 if not mode else y+(394 if i<2 else 586)
        if mode:panel(0,base,W,y+h-base,(205,205,195))
        tracking('BASE COLOUR ONLY' if mode else 'SOFT LIGHT   /   ALL MAPS',45,base+13,13,dim,2)
        for side in (0,1):
            if i<2:
                photo('plate%d%d%d'%(i,side,mode),44+side*770,base+37,738,225 if mode else 270)
            else:
                w=736 if not mode else 654
                h1,h2=(209,244) if not mode else (155,161)
                x=46+770*side+(736-w)//2
                for arm in (0,1):
                    photo('sleeve%d%d%d%d'%(i-2,arm,side,mode),x,base+36+(h1+12)*arm,w,h2 if arm else h1)
    y+=h
label('DETAILS',43,y+32,31,paper,bold=1)
label('RECEIVER      /      WATCH      /      HAND WRAPS',1555,y+41,16,paper,'rt')
for i,k in enumerate(['action-detail','costume-detail0','costume-detail1']):
    hero(k,40+512*i,y+90,496,354)
y+=467
# Keep the illustrated station behind the alpha of the actual camera renders.
def backdrop():
    size=(752,423)
    art=ImageOps.fit(Image.open('source/station.png').convert('RGB'),size,Image.Resampling.LANCZOS)
    return Image.blend(art.filter(ImageFilter.GaussianBlur(2.4)),Image.new('RGB',size,(188,184,171)),.21)
label('PLAYER VIEW',43,y+38,33,paper,bold=1)
label('POLICE      /      65° VERTICAL      /      16:9      /      30 FPS',1556,y+47,17,paper,'rt')
bg=backdrop();top=y+98
for i,(title,frame) in enumerate([('Idle',38),('Run',9),('Fire',2),('Aim',30),('Reload   /   Magazine out',18),('Reload   /   Seating',45),('Reload empty   /   Charging',67),('Look',24)]):
    x=40+i%2*768;y=top+i//2*472
    sheet.paste(bg,(x,y))
    im=Image.open('tmp/view'+str(i)+'.png').resize(bg.size,Image.Resampling.LANCZOS)
    sheet.paste(im,(x,y),im)
    label('%02d'%(i+1),x,y+436,16,orange)
    label(title,x+35,y+434,20,paper)
    label('F  %02d'%frame,x+751,y+436,15,(155,161,159),'rt')
sheet.save('out/sheet.png')
sheet.resize((920,round(920*H/W)),Image.Resampling.LANCZOS).save('tmp/small.png')
