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
heights=[520,525,507,498,384,369,380,485,498,490,491,493]
w=1600;h=174+sum(heights)+42
paper=(219,218,210)
ink=(29,48,45)
ochre=(163,76,30)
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
d.rectangle((0,0,w,100),fill=ink)
d.rectangle((47,35,54,65),fill=(223,155,58))
label(75,63,'OFFICES   /   LABORATORY',34,(245,244,233))
label(1088,59,'PBR      /      SHARED ATLAS      /      4096 x 4096',19,(234,232,213))
for i,txt in enumerate(['01     FRONT   /   STUDIO','02     REVERSE   /   STUDIO','03     BASE COLOR ONLY']):
    label(51+i*510,148,txt,18,ink)
data=json.load(open('tmp/count.json'))
y=173
for j,name in enumerate(pairs):
    d.line((48,y,1552,y),fill=(136,146,135),width=1)
    label(50,y+37,'%02d'%(j+1),18,ochre)
    label(91,y+38,name,25)
    tr,ns,dims=data[name]
    label(1303,y+33,'%s  TRIANGLES'%format(tr,','),17,ink)
    ims=[face(name,k) for k in ('bac' if name=='desk-down' else 'abc')]
    H=heights[j]
    scale=min((H-84)/max(im.height for im in ims),475/max(im.width for im in ims))
    ground=y+H*.5+13+max(im.height for im in ims)*scale*.5
    for im,center in zip(ims,[291,800,1309]):
        paste(im,center,ground,int(im.width*scale),int(im.height*scale))
    y+=H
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
