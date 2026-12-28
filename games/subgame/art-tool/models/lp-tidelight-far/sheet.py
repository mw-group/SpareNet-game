"""Lay out the unlit orthographic renders, keeping their pixels independent of the backdrop."""
from PIL import Image,ImageDraw,ImageFont
import numpy as np
S=2
W,H=1600,1820
split=1304
def fade(c1,c2,h):
 return Image.fromarray(np.linspace(c1,c2,h*S).astype('uint8').reshape(h*S,1,3)).resize((W*S,h*S))
sheet=Image.new('RGB',(W*S,H*S))
sheet.paste(fade((211,227,231),(255,244,222),split))
sheet.paste(fade((39,76,103),(89,146,156),H-split),(0,split*S))
def label(s,x,y):
 draw=ImageDraw.Draw(sheet)
 font=ImageFont.load_default(size=21*S)
 track=5.15*S
 fill='#27475a' if y<split else '#fff7dd'
 ink='#bf7027' if y<split else '#ffc966'
 widths=[draw.textlength(c,font=font) for c in s]
 w=sum(widths)+track*(len(s)-1)
 start=x*S-w/2
 for c,t in zip(s,widths):
  draw.text((start,y*S),c,font=font,fill=fill,anchor='lm',stroke_width=0)
  start+=t+track
 for k in [-1,1]:
  a=x*S+k*(w/2+19*S);b=(y+1)*S
  draw.polygon([(a-4*S,b),(a,b-5*S),(a+4*S,b),(a,b+5*S)],ink)
  draw.line((a+k*9*S,b,a+k*66*S,b),fill=ink,width=2)
def shadow(x,y,rx,ry,opacity):
 x,y,rx,ry=map(lambda p:int(round(p*S)),(x,y,rx,ry))
 a=np.linspace(-2,2,4*rx,dtype='f')
 b=np.linspace(-2,2,4*ry,dtype='f')
 alpha=np.exp(-a[None]**2-b[:,None]**2)
 mask=Image.fromarray(np.uint8(alpha*opacity*255))
 sheet.paste((39,44,61) if y<split*S else (9,49,68),(x-2*rx,y-2*ry,x+2*rx,y+2*ry),mask)
def pair(name,x,Y,w,h):
 src=Image.open('tmp/large-'+name+'.png')
 frames=[]
 for i in range(2):
  im=src.crop((0,src.height*i//2,src.width,src.height*(i+1)//2))
  frames.append(im.crop(im.getbbox()))
 scale=min(min(w*S/im.width,h*S/im.height) for im in frames)
 for i,im in enumerate(frames):
  y=Y[i]
  a,b=round(im.width*scale),round(im.height*scale)
  im=im.resize((a,b),Image.Resampling.LANCZOS)
  left,top=round(x*S-a/2),round(y*S-b/2)
  foot=(top+b)/S
  if name=='hut':
   shadow(x,foot-12,143,13,.12)
   for t in np.array(im.getchannel('A'))[-4::-9][:10]:
    u=np.flatnonzero(t>200)
    for r in np.split(u,np.flatnonzero(np.diff(u)>1)+1):
     if len(r)<6:continue
     k=(left+np.mean(r))/S
     if any(abs(s-k)<12 for s in centres):continue
     touch=(top+np.flatnonzero(np.array(im.getchannel('A'))[:,r[len(r)//2]]>120)[-1])/S
     shadow(k,touch,26,5,.20)
     centres.append(k)
   centres.clear()
  elif name=='tide':shadow(x,foot-8,523,14,.28)
  else:
   shadow(x,foot-8,a*.35/S,14,.23)
   shadow(x,foot-4,a*.22/S,6,.184)
  sheet.paste(im,(left,top),im.getchannel('A'))
centres=[]
pair('hut',270,[323,924],470,556)
pair('isle',825,[332,928],602,540)
pair('lighthouse',1360,[316,919],395,570)
for n,x in [('HUT',270),('ISLE',825),('LIGHTHOUSE',1360)]:label(n,x,1258)
pair('tide',800,[1437,1657],1460,192)
label('TIDE',800,1780)
sheet.resize((W,H),Image.Resampling.LANCZOS).save('out/sheet.png')
