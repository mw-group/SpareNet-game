"""Typeset the four turntable views and six independent action renders."""
from PIL import Image,ImageDraw,ImageFont
import numpy as np, math
from gl import *
S=2
W,H=1600*S,1024*S
x,y=np.meshgrid(np.arange(W,dtype='f')/S,np.arange(H,dtype='f')/S)
def lerp(c1,c2,t):
    return np.array(c1)+np.clip(t,0,1)[:,:,None]*(np.array(c2)-c1)
bg=lerp([246,242,232],[225,217,205],(y-299)/400)
bg+=np.exp(-((x-810)/800)**2-((y-261)/190)**2)[:,:,None]*[3,3,4]
bg[650*S:]=lerp([53,51,73],[35,33,53],(y[650*S:]-660)/348)
# Ground shadows on the presentation paper only
layers=[]
def put(name,xc,base,wd,ht,angle=False):
    im=Image.open('tmp/'+name+'.png')
    bounds=im.getbbox()
    im=im.crop(bounds)
    scale=min(wd/im.width,ht/im.height)*S
    sx=round(im.width*scale);sy=round(im.height*scale)
    im=im.resize((sx,sy),Image.Resampling.LANCZOS)
    layers.append((im,(int(xc*S-sx/2),int(base*S-sy))))
    u=round(xc*S);v=round(base*S)
    for w,h,alpha in [(.46,17,.135),(.342,5,.18)]:
        low=max(0,u-sx);hi=min(W,u+sx)
        a=v-50*S;b=v+50*S
        t=np.exp(-((x[a:b,low:hi]-xc)/(w*sx/S))**2-((y[a:b,low:hi]-base)/(h*(.46 if base>800 else 1)))**2)
        bg[a:b,low:hi]*=1-t[:,:,None]*alpha
def title():
    global canvas,draw
    canvas=Image.fromarray(np.clip(bg,0,255).astype('uint8'))
    draw=ImageDraw.Draw(canvas)
    navy='#222035';rose='#ed3c64';gold='#ffaf43'
    def box(a,b,c,d,col):
        draw.rectangle(tuple(S*k for k in (a,b,c,d)),col)
    def label(x,y,words,sz,color,font='Avenir Next.ttc',track=1,slanted=False):
        f=ImageFont.truetype(font,int(sz*S))
        chars=[(c,f.getlength(c)+track*S) for c in words]
        w=round(sum(v for c,v in chars)+sz*S*.7)
        h=round(sz*S*1.6)
        img=Image.new('RGBA',(w,h))
        d=ImageDraw.Draw(img)
        a=round(sz*S*.25)
        for c,dx in chars:
            d.text((a,h*.48),c,font=f,fill=color,anchor='lm')
            a+=dx
        if slanted:img=img.transform(img.size,Image.Transform.AFFINE,(1,.235,-.115*h,0,1,0),Image.Resampling.BICUBIC)
        img=img.crop(img.getbbox())
        canvas.paste(img,(int(x*S-img.width/2),int(y*S-img.height/2)),img)
    for im,loc in layers:canvas.paste(im,loc,im)
    box(365,69,932,70,'#c4b4ac')
    box(0,644,1600,650,rose);box(0,644,201,650,gold);box(201,644,223,650,'#ff7350')
    for k in range(3):
        draw.rounded_rectangle(tuple(S*i for i in (34+k*8,56+k*9,85,61+k*9)),3*S,fill=rose)
    draw.ellipse(tuple(S*i for i in (60,36,126,102)),fill=navy)
    draw.ellipse(tuple(S*i for i in (66,42,120,96)),fill=rose)
    for k in range(5):
        a=math.pi*2*k/5
        pts=[(0,2),(-4,6),(-6,12),(-5,18),(-2.7,21),(0,18),(2.7,21),(5,18),(6,12),(4,6)]
        draw.polygon([(S*(93+u*math.cos(a)+v*math.sin(a)),S*(69+u*math.sin(a)-v*math.cos(a))) for u,v in pts],'#fff3da')
    draw.ellipse((90*S,66*S,96*S,72*S),gold)
    label(245,69,'ORIZU',58,navy,'Arial Black.ttf',-.8,True)
    g,b=read(target)
    n=g['accessors'][g['meshes'][0]['primitives'][0]['indices']]['count']//3
    label(1253,69,f'{n:,} TRIANGLES     /     1024 × 1024 RGB     /     UNLIT',16,'#524d5b','Arial.ttf',1.85)
    for xc,txt in zip(centers,['FRONT','SIDE','BACK','THREE QUARTERS']):
        label(xc,600,txt,16,'#524d5b','Arial.ttf',2.8)
    for j,(txt,t) in enumerate(zip(['IDLE','LEAN','AIR','HIT','LEAN','CHEER'],[21,1,4,5,31,18])):
        xc=(j+.5)*1600/6
        label(xc,938,txt,20,'#fff6e9','Arial.ttf',2.4)
        label(xc,968,'%.2f s'%(t/24),15,'#ffa2ae','Arial.ttf',1.45)
    canvas.resize((1600,1024),Image.Resampling.LANCZOS).save('out/sheet.png')
centers=[174,559,958,1344]
for i,(xc,w,h) in enumerate(zip(centers,[293,450,295,420],[395,384,395,402])):
    put('turn'+str(i),xc,550,w,h)
for i in range(6):
    put('moment'+str(i),(i+.5)*1600/6,892,235,210)
title()
