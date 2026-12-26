"""Assemble the 1600px contact sheet from the unlit Blender passes."""
from PIL import Image,ImageFont,ImageDraw,ImageFilter
import json, numpy as np
from pathlib import Path
def scene(num):
    w,h,hor,tri=json.load(open('tmp/shadow%d.json'%num))
    washes=[]
    for i in (0,1):
        im=Image.new('L',(w,h),0)
        d=ImageDraw.Draw(im)
        for j,t,v in tri:
            if i==j:d.polygon([tuple(p) for p in v],int(255*t))
        washes.append(im)
    rng=np.random.default_rng(8762+num)
    y,x=np.mgrid[:h,:w]
    # Brushed ground and pale paper sky. The same linen plate supplies the dry horizontal skips.
    br=np.array(Image.open('paint/linen.png').convert('L'),dtype=float)[:543,:714]
    def brush(u,v):
        return (br[(v%481).astype(int)+30,(u%652).astype(int)+32]-208)/33
    soft=brush(6+x*.388,108+y*.44)
    floor=brush(.9*x,18*y+.85*x)+.56*brush(x*.35,41*y+1.05*x)
    z=np.maximum(0,y-hor)/(h-hor);air=np.maximum(0,hor-y)/hor
    a=2.3*soft*air+np.maximum(.02,z)*1.91*floor-12*air-7*z
    a-=np.exp(-.014*abs(y-hor))*10
    for _ in range(28):
        ux=rng.uniform(0,w)
        vy=rng.uniform(hor,h)
        length=rng.uniform(62,236)
        width=(vy-hor+26)/(h-hor)*rng.uniform(3,14)
        dx=x-ux
        dy=(y-vy+.092*dx)
        a-=np.clip(1-(dx/length)**2-(dy/width)**2,0,1)*np.maximum(0,1-floor*.64)*rng.uniform(3,14)
    for i,blur,val in [(0,14,23),(0,4,44),(0,1,32),(1,8,13),(1,2,28)]:
        sh=np.asarray(washes[i].filter(ImageFilter.GaussianBlur(blur)))/255
        a-=sh*val*(1+.075*floor)
    paper=np.array([243,238,227])+a[...,None]
    base=Image.fromarray(np.clip(paper,0,255).astype('uint8'))
    draw=Image.open('tmp/place%d.png'%num)
    base.paste(draw,mask=draw.getchannel('A'))
    base.save('tmp/scene%d.jpg'%num,quality=93)
    return base
def gallery(i):
    im=Image.open('tmp/gallery%d.png'%i);bg=('#e5dfd2','#d8d1c5')[i]
    base=Image.new('RGB',im.size,bg);base.paste(im,mask=im.getchannel('A'))
    d=ImageDraw.Draw(base)
    f=ImageFont.truetype('Courier New.ttf',21 if not i else 19)
    for j,x,w,b,n in json.load(open('tmp/labels.json')):
        if i!=j:continue
        l=f.getlength(n)/2
        d.line((x+25,b,x+w*.5-l-19,b),fill='#a9a195')
        d.line((x+w*.5+l+19,b,x+w-25,b),fill='#a9a195')
        d.text((x+w/2,b),n,fill='#2c2824',font=f,anchor='mm',stroke_width=0)
    return base
plates=[scene(1),scene(2),gallery(0),gallery(1)]
page=Image.new('RGB',(1600,sum(im.height for im in plates)+9),'#4a4339')
offset=0
for im in plates:page.paste(im,(0,offset));offset+=im.height+3
page.save('out/sheet.png')
