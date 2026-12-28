"""Typeset the contact sheet from unlit transparent Cycles renders."""
from PIL import Image,ImageFont,ImageDraw
from math import sin,cos,pi
import numpy as np
S=2
W,H=1600,1510
rng=np.random.default_rng(320)
y,x=np.ogrid[:H,:W]
bg=np.zeros((H,W,3),float)+np.array([255,238,211])
bg-=np.exp(-((x-810)/980)**2)[:,:,None]*[0,4,5]
for base,amplitude,width in [(614,1,126),(1047,.86,95),(1432,.94,95)]:
    bg-=np.exp(-((y-base)/width)**2)[:,:,None]*[15*amplitude,34*amplitude,23*amplitude]
    bg+=np.exp(-((y-base+8)/43)**2)[:,:,None]*[1,0,6]
    for j in range(4):
        cx=j*390+215
        r=143 if base==614 else 124
        sh=np.exp(-((x-cx)/r)**2-((y-base+8)/24)**2)
        bg-=sh[:,:,None]*[40,45,18]
        bg-=np.exp(-((x-cx)/(r*.62))**2-((y-base+8)/11)**2)[:,:,None]*[27,28,14]
bg+=rng.standard_normal((H,W,1))*2.15
sheet=Image.fromarray(np.uint8(np.clip(bg,0,255))).resize((S*W,S*H))
d=ImageDraw.Draw(sheet)
def line(a,b,c,w=1):d.line([(int(x*S),int(y*S)) for x,y in [a,b]],fill=c,width=w*S)
def text(x,y,s,size,ink,anchor='mm',font=0):
    typeface=ImageFont.truetype('Avenir Next.ttc',size*S,index=font)
    d.text((x*S,y*S),s,font=typeface,fill=ink,anchor=anchor)
def flake(x,y,r,c):
    for a in np.arange(6)*pi/3:
        X=sin(a)*r;Y=cos(a)*r
        line((x,y),(x+X,y+Y),c,3)
        for side in [-1,1]:
            line((x+X*.58,y+Y*.58),(x+X*.83+Y*.23*side,y+Y*.83-X*.23*side),c,2)
def star(x,y,r):
    points=[(x,y-r),(x+.16*r,y-.15*r),(x+.7*r,y),(x+.16*r,y+.15*r),(x,y+r),(x-.16*r,y+.15*r),(x-.7*r,y),(x-.16*r,y-.15*r)]
    d.polygon([(int(S*a),int(S*b)) for a,b in points],fill='#fffdf2')
def paste(j,cx,base,w,h):
    im=Image.open('tmp/folio%02d.png'%j).convert('RGBA')
    im=im.crop(im.getbbox())
    ratio=min(S*w/im.width,S*h/im.height)
    im=im.resize((round(im.width*ratio),round(im.height*ratio)),Image.Resampling.LANCZOS)
    sheet.paste(im,(round(cx*S-im.width*.5),round(base*S-im.height)),im)
for _ in range(520):
    x=rng.integers(0,W);y=rng.integers(100,H-55)
    r=rng.choice([1,1.6,2.5])
    d.ellipse(((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S),fill='#fff9ed')
for _ in range(85):star(rng.integers(10,W-10),rng.integers(100,H-60),rng.integers(4,10))
navy='#104753';teal='#167574';plum='#715876';red='#c33a33'
flake(67,57,28,red)
text(118,60,'Snowball Fight',56,navy,'lm',8)
text(1552,44,'BUTTERSCOTCH    /    COW',25,navy,'rm',8)
text(1552,79,'21 ACTIONS     •     30 FPS     •     UNLIT',16,plum,'rm')
for i,txt in enumerate(['FRONT','SIDE','BACK','THREE-QUARTER']):
    x=i*390+215
    paste(i,x,606,372,482)
    text(x,645,txt,17,plum)
for a in range(46,W-45,19):line((a,683),(a+10,683),'#d7aba1',1)
for j,txt in enumerate(['knead','throw','fall-back','fall-front','dizzy','run','glad','sad']):
    cx=(j%4)*390+215
    base=1038+(j//4)*385
    rise=[0,0,12,22,0,17,25,0][j]
    paste(4+j,cx,base-rise,337,312-rise)
    text(cx,base+37,txt,25,navy)
sheet.resize((W,H),Image.Resampling.LANCZOS).save('out/sheet.png')
