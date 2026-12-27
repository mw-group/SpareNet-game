from PIL import Image,ImageDraw
import sys,os
from pathlib import Path
fold=Path('tmp')/(sys.argv[1] if len(sys.argv)>1 else 'final')
def load(tag):return Image.open(fold/(tag+'.png')).convert('RGBA')
def tile(image,i,w=476,h=438,N=4):
    x=i%N*w;y=i//N*h
    return image.crop((x,y,x+w,y+h))
for n in ('turn','turn2','low-turn'):
    canvas=Image.new('RGB',(476*6,438*6),(187,186,183))
    dr=ImageDraw.Draw(canvas)
    for row,ang in enumerate(('front','side','hero')):
        im=load(n+'-'+ang)
        for k in range(12):
            shot=tile(im,k) if row<2 else tile(im,k,640,544).resize((476,405),Image.Resampling.LANCZOS)
            x,y=k%6*476,(row*2+k//6)*438
            dr.rectangle((x,y,x+475,y+437),fill=[(211,212,208),(191,194,191),(171,174,171)][row])
            dr.text((x+12,y+15),str(k*2.5),'#3a3a3a',font_size=24)
            if row<2:dr.line((x,y+412,x+476,y+412),'#a6a7a4',width=2)
            canvas.paste(shot,(x,y),shot)
    canvas.resize((1584,1458),Image.Resampling.LANCZOS).save(fold/(n+'-proof.jpg'),quality=92)
im=load('study')
c=Image.new('RGB',im.size,(198,200,198));c.paste(im,(0,0),im);c.resize((1450,884),Image.Resampling.LANCZOS).save(fold/'study.jpg',quality=90)
