"""Compose the Cycles emission pass over a slate presentation ground."""
from PIL import Image,ImageDraw,ImageFont
import numpy as np,json,math
W,H,slots,shadows=json.load(open('tmp/layout.json'))
stats=json.load(open('tmp/stats.json'))
Y,X=np.mgrid[0:H,0:W]
base=np.zeros((H,W,3),np.float32)
base[:]=[31,39,54]
v=np.zeros((H,W),np.float32)
for nm,x,y,w,h in slots:
 yi,xi=np.mgrid[0:h,0:w]
 d=(((xi-w*.5)/(.75*w))**2+((yi-h*.6)/(.59*h))**2)
 v[y:y+h,x:x+w]+=np.maximum(0,1-d)**2
base+=v[:,:,None]*[15,19,23]
base+=np.clip(1-abs(X[...,None]-800)/1200,0,1)*[4,6,8]
base+=np.random.default_rng(17).normal(0,.59,(H,W,1))
for x,y,w,h,p in shadows:
 x0=max(0,int(x-2.8*w)); x1=min(W,int(x+2.8*w))
 y0=max(0,int(y-2.8*h)); y1=min(H,int(y+2.8*h))
 f=np.exp(-((X[y0:y1,x0:x1]-x)/w)**2-((Y[y0:y1,x0:x1]-y)/h)**2)
 base[y0:y1,x0:x1]*=1-p*f[:,:,None]
out=Image.fromarray(base.clip(0,255).astype('uint8')).convert('RGBA')
out.alpha_composite(Image.open('tmp/models.png').resize((W,H),Image.Resampling.LANCZOS))
d=ImageDraw.Draw(out)
amber='#f2bf78';pale='#eed4aa';cool='#b3c2d2';line='#58626f'
def font(px,index=0):return ImageFont.truetype('Avenir.ttc',px,index=index)
def words(x,y,msg,size,color,space=2,align=0,index=0):
 f=font(size,index)
 w=sum(f.getlength(c) for c in msg)+(len(msg)-1)*space
 x-=align*w
 for c in msg:
  d.text((x,y),c,fill=color,font=f,anchor='ls')
  x+=f.getlength(c)+space
 return x
def stud(x,y,r=4,color=amber):
 d.polygon([(x,y-r),(x+r,y),(x,y+r),(x-r,y)],fill=color)
words(46,62,'TALLOW STREET',36,amber,8,index=0)
words(W-48,58,'NINE PROPS     /     1024²     /     UNLIT',17,cool,2,1)
d.line((46,88,W-46,88),fill='#867562')
for nm,x,y,w,h in slots:
 r=x+w
 mid=x+w/2
 if nm!='cart':d.line((x+18,y,r-18,y),fill=line)
 if x!=28:d.line((x,y+24,x,y+h-21),fill='#48515e')
 Y=y+h-26
 edge=words(mid-23,Y,'p-'+nm,23,pale,1,1,index=0)
 stud(mid,Y-7,3)
 words(mid+22,Y-1,f"{stats[nm]:,} TRIANGLES",14,cool,1)
d.line((46,H-26,W-46,H-26),fill='#867562')
out.convert('RGB').save('out/sheet.png')
