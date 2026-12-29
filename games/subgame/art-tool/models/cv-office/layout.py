from PIL import Image,ImageDraw,ImageFont,ImageFilter
from pathlib import Path
import json
import numpy as np
def face(name,v):
    im=Image.open('tmp/'+name+'_'+v+'.png').convert('RGBA')
    bbox=im.getbbox()
    crop=im.crop(bbox)
    crop.info['offset']=bbox[:2]
    crop.info['ground']=json.load(open('tmp/'+name+'_'+v+'.json'))
    return crop
pairs=['computer','fume','locker','cabinet','desk','desk-down','bench-lab','screen','chair','board','plant-dead','extinguisher']
w=1600;h=2484
paper=(223,222,213)
ink=(38,53,49)
ochre=(175,90,41)
sheet=Image.new('RGB',(w,h),paper)
d=ImageDraw.Draw(sheet)
def typeface(s):return ImageFont.load_default(size=s)
def label(x,y,string,s,c=ink):
    d.text((x,y),string,fill=c,font=typeface(s),anchor='ls')
def paste(im,center,y,w,h):
    dx,dy=im.info['offset']
    for threshold,opacity,blur in [(.32,48,13),(.11,64,5),(.004,110,1.8)]:
        mask=Image.new('L',(w+80,h+80))
        layer=ImageDraw.Draw(mask)
        for z,poly in im.info['ground']:
            if z>threshold:continue
            xy=[(40+(px-dx)*w/im.width,40+(py-dy)*h/im.height) for px,py in poly]
            layer.polygon(xy,fill=opacity)
            layer.line(xy+[xy[0]],fill=opacity,width=3 if threshold>.05 else 1)
        mask=mask.filter(ImageFilter.GaussianBlur(blur))
        left,top=int(center-w/2)-40,round(y-h)-40
        sheet.paste((34,31,21),(left,top,left+mask.width,top+mask.height),mask)
    im=im.resize((w,h),Image.Resampling.LANCZOS)
    sheet.paste(im,(int(center-w/2),round(y-h)),im)
d.rectangle((54,46,74,68),fill=ochre)
label(89,68,'OFFICES   /   LABORATORY',28)
label(1304,67,'UNLIT     /     1024  x  1024',18)
for j,name in enumerate(pairs):
    x=54+(j%2)*769
    y=105+(j//2)*394
    d.line((x,y,x+720,y),fill=(125,135,127),width=1)
    label(x+1,y+34,'%02d'%(j+1),18,ochre)
    label(x+45,y+34,name,24)
    a,b=face(name,'a'),face(name,'b')
    m=min(311/max(a.height,b.height),677/(a.width+b.width))
    if name in ('desk','desk-down','bench-lab'):m=min(310/max(a.height,b.height),696/(a.width+b.width))
    k=1 if name not in ('desk','desk-down','bench-lab','screen','computer') else 1.047
    A,B=int(a.width*m*k),int(b.width*m/k)
    Ah,Bh=int(a.height*m*k),int(b.height*m/k)
    gap=min(132,722-A-B)
    L=x+360-(A+B+gap)*.5
    ground=y+213+max(Ah,Bh)*.48
    for im,X,ww,hh in [(a,L+A*.5,A,Ah),(b,L+A+gap+B*.5,B,Bh)]:
        paste(im,X,ground,ww,hh)
sheet.save('out/sheet.png')
if all(Path('tmp/'+n+'_far.png').exists() for n in pairs):
    for p in [0,6]:
        verify=Image.new('RGB',(1350,6*246),(174,176,169))
        for i,n in enumerate(pairs[p:p+6]):
            for j,v in enumerate(['0','1','2','3','far']):
                im=Image.open('tmp/'+n+'_'+v+'.png')
                im.thumbnail((254,242))
                verify.paste(im,(j*270+9,i*246),im)
        verify.save('tmp/views'+str(p)+'.jpg',quality=94)
