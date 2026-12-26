"""Set type and arrange the transparent Workbench passes on the proof sheet."""
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
from functools import lru_cache
import os
os.chdir(os.path.dirname(os.path.realpath(__file__)))
width,height=1600,3044
dark=(33,32,31);ivory=(238,234,224);ink=(49,47,43)
paper=(203,199,191)
canvas=Image.new('RGB',(width,height),paper)
draw=ImageDraw.Draw(canvas)
passes=[]
def band(a,b,c,x=0,w=1600):draw.rectangle((x,a,x+w-1,b-1),fill=c)
@lru_cache(None)
def font(face,size):
    for sub in ('','Supplemental/'):
        try:return ImageFont.truetype('/System/Library/Fonts/'+sub+face+'.ttc',size)
        except OSError:pass
    return ImageFont.load_default(size)
def title(x,y,t,size=14,c=ink,space=2,align='c',face='HelveticaNeue'):
    f=font(face,size)
    advances=[f.getlength(ch)+space for ch in t]
    width=sum(advances)-space
    if align=='c':x-=width/2
    if align=='r':x-=width
    for a,advance in zip(t,advances):
        draw.text((round(x),y),a,font=f,fill=c,anchor='lm')
        x+=advance
def floor(x,y,r,a=75):
    im=Image.new('L',(int(r*2.4),36))
    p=ImageDraw.Draw(im)
    p.ellipse((.22*r,14,2.18*r,22),a)
    im=im.filter(ImageFilter.GaussianBlur(4))
    canvas.paste((22,21,20),(int(x-r*1.2),int(y)-18,int(x-r*1.2)+im.width,int(y)+18),im)
def paste(n,x,y,ss=2):
    im=Image.open('tmp/'+n+'.png').convert('RGBA')
    im=im.resize((im.width//ss,im.height//ss),Image.Resampling.LANCZOS)
    passes.append((im,x,y))
band(0,94,dark)
title(42,51,'The Shut-in',56,ivory,1,'l','Baskerville')
title(1560,39,'THE DROPFIELDS     /     27',17,ivory,3,'r')
title(1560,66,'1.10  ×  0.60  ×  2.10 M      /      WALNUT  &  LINEN',12,paper,1.8,'r')
for x,r,txt in [(214,124,'FRONT     /     OPEN'),(505,91,'PROFILE'),(725,123,'BACK'),(1075,132,'THREE QUARTERS'),(1430,126,'FRONT     /     AJAR')]:
    floor(x,701,r)
    title(x,738,txt)
paste('turn',0,94)
band(766,1180,(176,172,165))
paste('cameo',0,766)
paste('slit',480,766)
for x in (1005,1190,1376):floor(x,1143,92,122)
paste('company',780,762)
title(1190,789,'BETWEEN WARDROBES      /      8 M',13)
band(1180,1226,dark)
title(36,1204,'VALUE STUDY',14,ivory,2.4,'l')
title(1564,1204,'UNLIT     /     FRONT',14,ivory,2.4,'r')
for j,col in enumerate(((4,4,4),(121,120,117),(239,236,227))):
    x=[0,533,1067][j]
    band(1226,1741,col,x,534)
    floor(x+201,1693,88)
    floor(x+453,1693,45)
    paste('range3',x,1240,3)
    paste('range10',x+392,1554,3)
    for off,t in [(201,'3 M'),(453,'10 M')]:title(x+off,1716,t,14,ivory if j<2 else ink)
band(1741,2174,(184,180,174))
for x,w,t in [(218,132,'REACH    /    1.20 M'),(628,185,'PRONE'),(1028,174,'SUPINE'),(1416,105,'KNEEL')]:
    floor(x,2118,w,85)
    title(x,2148,t)
paste('effort',0,1741)
for j,(n,rate,frames) in enumerate([('wait','5.0 S','150'),('idle','3.0 S','90'),('walk','1.3 S      /      1.2 M/S','39')]):
    y=2174+j*290
    band(y,y+39,dark)
    title(31,y+21,n.upper(),15,ivory,2.7,'l')
    title(1569,y+21,rate+'      /      '+frames+' FRAMES AT 30 FPS',13,ivory,2,'r')
    band(y+39,y+290,[(214,210,201),(196,192,184),(209,205,196)][j])
    for i in range(10):floor(i*160+80,y+272,64,83)
    paste(n,0,y+39)
# A fine, matte paper grain on the mounts
a=np.asarray(canvas)
r=np.random.default_rng(27)
noise=r.normal(0,1.55,(height,width,1))
noise[:94]*=.5
im=Image.fromarray(np.clip(a.astype(float)+noise+.5,0,255).astype('uint8'))
for layer,x,y in passes:im.paste(layer,(x,y),layer)
im.save('out/sheet.png')
