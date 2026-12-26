"""Contact print. Pillow only handles typography and mounting flat renders."""
from PIL import Image,ImageDraw,ImageFilter,ImageFont
from functools import lru_cache
from actions import DUR,HITS,WARN
import numpy as np
W=1600
top=1510+596+2*866
row=260
H=top+12*row+16
night='#242527';ivory='#f5efe1';gold='#e7be7b';ink='#27282a';paper='#d5d0c4'
canvas=Image.new('RGB',(W,H),paper)
d=ImageDraw.Draw(canvas)
def band(y,h,color,x=0,w=W):d.rectangle((x,y,x+w-1,y+h-1),color)
@lru_cache(None)
def face(name,size):
    for prefix in ('','Supplemental/'):
        try:return ImageFont.truetype('/System/Library/Fonts/'+prefix+name+'.ttc',size)
        except OSError:pass
    return ImageFont.load_default(size)
def label(x,y,txt,sz=16,col=ink,spacing=2,align=0,font='HelveticaNeue'):
    f=face(font,sz)
    advances=[f.getlength(ch)+spacing for ch in txt]
    x-=(sum(advances)-spacing)*align
    for ch,delta in zip(txt,advances):
        d.text((round(x),y),ch,font=f,fill=col,anchor='lm')
        x+=delta
def floor(x,y,r,alpha=78):
    w=round(r*2.6)
    im=Image.new('L',(w,42))
    draw=ImageDraw.Draw(im)
    draw.ellipse((w/2-r,17,w/2+r,25),alpha)
    im=im.filter(ImageFilter.GaussianBlur(4))
    canvas.paste((33,24,19),(int(x-w/2),y-21,int(x-w/2)+w,y+21),im)
def plate(n):
    p=Image.open('tmp/'+n+'.png').convert('RGBA')
    return p.resize((p.width//2,p.height//2),Image.Resampling.LANCZOS)
def show(p,y):
    canvas.paste(p,(0,y),p)
band(0,116,night)
label(38,62,'The Shut-in',74,ivory,0,0,'Baskerville')
label(1558,45,'MOTION STUDY     /     12 ACTIONS',19,ivory,3,1)
label(1558,80,'30 FPS      ·      LINEAR      ·      UNLIT',14,gold,2,1)
for x,r,t in [(169,98,'FRONT'),(423,74,'SIDE'),(680,96,'BACK'),(1094,132,'THREE QUARTERS'),(1470,54,'8 M')]:
    floor(x,697,r)
    label(x,736,t,15,ink,2,.5)
show(plate('plate'),116)
band(765,47,night)
label(34,789,'WARNINGS',17,ivory,2.4)
label(1566,789,'FRONT     /     SILHOUETTES',14,gold,2,1)
band(812,326,'#e4ded1')
mask=plate('shadows').getchannel('A')
canvas.paste((0,0,0),(0,812,W,812+mask.height),mask)
for i,(n,t) in enumerate(WARN.items()):
    label(160+320*i,1112,n.upper(),17,ink,2,.5)
band(1138,45,night)
label(34,1161,'IMPACT',17,ivory,2.4)
label(1566,1161,'TIME FROM START',14,gold,2,1)
band(1183,327,'#bcb5a9')
for i,(n,t) in enumerate(zip(WARN,[36.3,20.125,40.5,21,26])):
    floor(160+320*i,1473,102 if i in [2,3] else 64)
    label(160+320*i,1491,n.upper()+'    /    %.2f S'%(t/30),14,ink,1.7,.5)
show(plate('hits'),1172)
band(1510,50,night)
label(32,1535,'GULP',17,ivory,2)
label(1568,1535,'REACH TO HOLD',15,gold,2,1)
band(1560,546,'#cfc8bc')
for x in (440,820,1200):
    band(1577,508,'#b9b1a4',x,1)
for x,txt in ((220,'REACH     /     1.21 S'),(630,'RECOIL     /     1.26 S'),
              (1010,'CATCH     /     1.32 S'),(1390,'GULP-HOLD     /     0.15 S')):
    label(x,2080,txt,16,ink,1.5,.5)
show(plate('embrace'),1560)
# Hold both lenses and the grey player's centre fixed between exposures.
# Each pair of views has the same orthographic scale.
from standin import times,station,scale
for j,(name,ts) in enumerate(times.items()):
    y=1510+596+j*866
    band(y,55,night)
    label(32,y+27,name,25,ivory,.6,0,'Avenir Next')
    label(800,y+28,'SIDE    /    ABOVE      ·      X-RAY',16,gold,2,.5)
    label(1568,y+28,'1.80 M PLAYER     ·     0.95 M FROM ROOT',15,ivory,1.7,1)
    y+=55
    band(y,405,'#d7d2c8')
    band(y+405,406,'#bfb9ad')
    for i,t in enumerate(ts):
        x=station(i)
        cx=x-.95*scale
        if i:
            band(y+10,384,'#c6c0b6',32+i*256,1)
            band(y+417,344,'#b2ac9f',32+i*256,1)
        floor(cx,y+366,26,67)
        floor(x-15,y+366,37,82)
        label(160+256*i,y+386,'%.2f S'%t,16,ink,1.4,.5)
        # Dotted depth datum and floor footprint at the player's feet.
        cy=y+588
        r=scale*.25
        d.ellipse((cx-r,cy-r,cx+r,cy+r),fill='#b1ac9f',outline='#8b8579',width=1)
    show(Image.blend(plate('player-'+name),plate('inside-'+name),.86),y)
    for i in range(len(ts)):
        x0=station(i)-.5*scale
        for yy in range(y+42,y+328,8):
            d.line((x0,yy,x0,yy+3),'#ab8559',1)
        for yy in range(y+436,y+754,8):
            d.line((x0,yy,x0,yy+3),'#ab8559',1)
    band(y+772,39,'#a8a195')
    label(32,y+791,'DOTTED LINE     /     0.50 M FORWARD LIMIT',14,ink,1.5)
    label(800,y+791,'HEAD + BODY     /     0.470 M MAX',14,ink,1.5,.5)
    label(1568,y+791,'PLAYER FOOTPRINT     /     0.50 M DIAMETER',14,ink,1.5,1)
for part in range(2):
    strip=plate('panels'+str(part))
    for i in range(6):
        j=i+6*part
        n,L=list(DUR.items())[j];y=top+j*row
        band(y,41,night)
        label(28,y+21,'%02d'%(j+1),16,gold,1)
        label(82,y+21,n,23,ivory,.65,0,'Avenir Next')
        if n in HITS:
            a,b=HITS[n]
            label(795,y+21,'HIT    %.2f – %.2f S'%(a/30,b/30),15,gold,1.4,.5)
        label(1568,y+22,'%.2f S     /     %d FRAMES'%(L/30,L),15,ivory,2,1)
        band(y+41,row-41,['#dcd7cc','#c8c3b9'][j%2])
        for k in range(12):
            x=85+k*130
            floor(x,y+248,40,72)
        show(strip.crop((0,i*222,W,i*222+218)),y+41)
band(H-16,16,night)
canvas.save('out/sheet.png',optimize=True)
canvas.resize((800,H//2),Image.Resampling.LANCZOS).save('tmp/contact.png')
