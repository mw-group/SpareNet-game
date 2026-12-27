"""Assemble Workbench contact sheets with the host Python after make.py."""
from PIL import Image, ImageFont, ImageDraw
from pathlib import Path
import json,numpy as np
from functools import lru_cache

S=2
BG='#192631'
BAND='#202f3b'
RULE='#42515b'
MUTE='#9eb3c2'
IVORY='#f3eddf'
GOLD='#ffbf87'
ICE='#a2d7e5'
W=1600
H=2422
canvas=Image.new('RGB',(S*W,S*H),BG)
draw=ImageDraw.Draw(canvas)
@lru_cache(None)
def font(sz):
    return ImageFont.load_default(size=round(sz*S))
def text(x,y,st,sz,col=IVORY,anchor='lm',bold=False):
    draw.text((round(S*x),round(S*y)),st,fill=col,font=font(sz),stroke_width=int(bold),anchor=anchor)
def track(x,y,st,sz,col=MUTE,spacing=2,center=False):
    widths=[draw.textlength(c,font=font(sz))/S+spacing for c in st]
    if center:x-=(sum(widths)-spacing)/2
    for c,w in zip(st,widths):
        text(x,y,c,sz,col);x+=w
def line(path,c=RULE,w=1):
    draw.line([(int(S*x),int(S*y)) for x,y in path],fill=c,width=max(1,round(S*w)),joint='curve')
def box(x,y,w,h,c):
    draw.rectangle((S*x,S*y,S*(x+w),S*(y+h)),c)
def dot(x,y,r,c):
    draw.ellipse(((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S),fill=c)
def paste(tile,x,y,w,h=None):
    actual=int(round(S*w)),int(round(S*(h if h else w*tile.height/tile.width)))
    t=tile.resize(actual,Image.Resampling.LANCZOS)
    canvas.paste(t,(int(round(S*x)),int(round(S*y))),t)
def cell(img,i,w=472,h=420,n=6):
    x=i%n*w;y=i//n*h
    tile=img.crop((x,y,x+w,y+h))
    a,b,c,d=tile.getbbox()
    assert a and b and c<w and d<h,(img.filename,i,tile.getbbox())
    return tile
def fitted(tile,xc,yc,w,h):
    tile=tile.crop(tile.getbbox())
    s=min(w/tile.width,h/tile.height)
    paste(tile,xc-tile.width*s/2,yc-tile.height*s/2,tile.width*s)
def load(tag):return Image.open('tmp/'+tag+'.png').convert('RGBA')
data=json.loads(Path('tmp/traces.json').read_text())
side=load('side');top=load('top');stance=load('stance');cover=load('cover')
# Masthead and equipment reference
box(0,0,W,409,BAND)
box(47,40,32,4,GOLD)
track(92,42,'MOTION STUDY',15,GOLD,2.6)
text(44,92,'Slab guard',57,IVORY,bold=True)
track(393,98,'04 ACTIONS   /   30 FPS',14,ICE,1.7)
fitted(cell(cover,0,1024,560,1),349,261,586,244)
line([(670,37),(670,373)])
track(712,45,'GUARD',15,GOLD,2.4)
text(1548,45,'Preview equipment',16,MUTE,'rm')
for j,(label,x) in enumerate(zip(['FRONT','SIDE','BACK','THREE-QUARTER'],[799,1010,1227,1447])):
    im=cell(stance,j,540,552,3)
    a,b,c,d=im.getbbox()
    scale=.52
    paste(im.crop((a,b,c,d)),x-(c-a)*scale/2,330-(d-b)*scale,(c-a)*scale)
    track(x,361,label,13,MUTE,1.7,True)
line([(0,409),(1600,409)])

def header(i,y,name,detail,description):
    text(47,y,str(i+1).zfill(2),22,GOLD,bold=True)
    text(101,y-1,name,35,bold=True)
    text(330,y+1,detail,18,ICE)
    text(1228,y,description,18,MUTE,'rm')
    x=1264;w=280
    d=data[name]
    if i in [0,3]:
        pts=np.array(d['tip'])[:,1:]
        pts-=pts.min(0)
        pts*=49/pts[:,1].max()
        pts[:,1]*=-1
        pts+=np.array([x+w/2-pts[:,0].max()/2,y+24])
        line([(x,y+25),(x+w,y+25)],RULE)
    else:
        z=np.array(d['top'])
        z=(z-z.min())/(z.max()-z.min())
        pts=np.column_stack([np.linspace(x,x+w,len(z)),y+18-36*z])
        base=y+18 if i==1 else y-18
        line([(x,base),(x+w,base)],RULE)
    line(pts,ICE,1.5)
    for j in np.linspace(0,len(pts)-1,12):
        dot(*pts[round(j)],2,ICE)
    if i in [0,3]:dot(*pts[0],3.75,GOLD)
    elif i==2:dot(*pts[pts[:,1].argmax()],3.75,GOLD)
    else:dot(*pts[pts[:,1].argmin()],3.75,GOLD)

def strip(i,start,rh,above=False):
    # Non-varying origin, size and crop across each 12-sample strip.
    image=top if above else side
    fixed=i in (1,2)
    left=44;cw=252
    for row in range(2):
        y=start+row*rh
        baseline=y+rh-31
        for col in range(6):
            x=left+cw*col
            j=row*6+col
            tile=cell(image,i*12+j)
            a,b,c,d=tile.getbbox()
            bottom=389.27 if not fixed else (312 if above else 256.42)
            if not above:
                line([(x+3,baseline+1),(x+cw-3,baseline+1)],RULE)
            line([(x+cw/2,baseline+1),(x+cw/2,baseline+5)],MUTE)
            tile=tile.crop((a,b,c,d))
            scale=(cw-4)/472
            paste(tile,x+2+a*scale,baseline+(b-bottom)*scale,(c-a)*scale)
            ms=round([300,3000,350,300][i]*j/11)
            text(x+cw/2,baseline+17,str(ms)+' ms',13.5,MUTE,'mm')
def rule(y):line([(46,y),(1554,y)])

header(0,458,'slab-down','0.30 s     /     Side','Sword tip path')
strip(0,497,230)
rule(978)
header(1,1022,'slab-lie','3.00 s     /     Side     /     Loop','Slab rise    8 mm')
strip(1,1063,91)
rule(1260)
header(2,1307,'slab-hit','0.35 s     /     Side','Slab drop    30 mm at 50 ms')
strip(2,1340,91)
track(47,1546,'OVERHEAD',14,GOLD,2.4)
line([(180,1545),(1554,1545)],RULE)
strip(2,1565,136,above=True)
rule(1847)
header(3,1892,'slab-up','0.30 s     /     Side','Sword tip path')
strip(3,1932,230)
canvas=canvas.resize((W,H),Image.Resampling.LANCZOS)
canvas.save('out/sheet.png')
