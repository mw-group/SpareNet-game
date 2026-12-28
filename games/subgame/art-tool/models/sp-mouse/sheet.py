"""Typeset the unlit Blender stills at print resolution."""
from PIL import Image, ImageFont, ImageDraw, ImageFilter
import numpy as np
from math import *
W=1600
H=1420
S=2
rng=np.random.default_rng(237)
ivory='#fff8ec';berry='#a7323a';ink='#173f49';plum='#694964';gold='#df803c'
def rgb(c):
 return [int(c[i:i+2],16)for i in (1,3,5)]
def bg():
 keys=[0,132,305,530,614,615,788,956,1015,1016,1150,1350,1420]
 stops=['#fff2dc','#ffe7cb','#ffe8d4','#f5cec3','#f8dcd2','#fff1de','#ffebd9','#f4d8d3','#f9e5d6','#fff1df','#ffe8d5','#f5d9d4','#f9e5d6']
 colors=np.array([rgb(c)for c in stops])
 c=np.stack([np.interp(np.arange(H),keys,ch) for ch in colors.T],axis=-1)[:,None,:]
 a=np.clip(c+rng.normal(0,1.37,(H,W,1)),0,255).astype('uint8')
 return Image.fromarray(a).resize((W*S,H*S)).convert('RGBA')
im=bg()
dr=ImageDraw.Draw(im)
def text(pt,t,size,c,anchor='mm',bold=0):
 x,y=[round(S*z)for z in pt];font=ImageFont.load_default(size*S)
 dr.text((x,y),t,font=font,fill=c,anchor=anchor,stroke_width=round(bold*S),stroke_fill=c)
def line(pts,c,w):
 dr.line([(x*S,y*S)for x,y in pts],fill=c,width=round(w*S),joint='curve')
def star(x,y,r,c):
 for i in range(6):
  a=i*pi/3-pi/2
  def p(u,v=0):return (x+r*(u*cos(a)-v*sin(a)),y+r*(u*sin(a)+v*cos(a)))
  line([p(0),p(1)],c,r*.078)
  for t in [.48,.72]:line([p(t+.18,-.19),p(t),p(t+.18,.19)],c,r*.065)
def snow(x,y,r):
 c='#fff9eb'
 if r>3:
  dr.polygon([(int((x+u*r)*S),int((y+v*r)*S)) for u,v in [(0,-1),(.13,-.18),(.79,0),(.14,.15),(0,1),(-.15,.16),(-.86,0),(-.13,-.16)]],fill=c)
 else:dr.ellipse(((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S),fill=c)
for top,bottom in [(114,533),(630,932),(1038,1328)]:
 for i in range(161):
  x,y=rng.uniform(12,1588),rng.uniform(top,bottom)
  snow(x,y,rng.uniform(.45,2.25) if i>14 else rng.uniform(4,10))
for j in [615,1016]:
 for i in range(43,1558,17):line([(i,j),(i+9,j)],'#d7ac9c',1)
star(77,56,32,berry)
text((133,53),'Mulberry',66,ink,'lm',2)
text((1553,40),'SNOWBALL FIGHT    /    MOUSE',26,ink,'rm',1)
text((1553,77),'21 ACTIONS     /     30 FPS     /     UNLIT',16,plum,'rm',.65)
labels=['FRONT','SIDE','BACK','THREE-QUARTER','knead','throw','fall-back','fall-front','dizzy','run','glad','sad']
for i,label in enumerate(labels):
 col=i%4;row=i//4
 a=Image.open('tmp/hero%d.png'%i).convert('RGBA');a=a.crop(a.getbbox())
 x=[222,609,994,1380][col]
 base=[542,949,1348][row]
 dy=0
 if row==0:
  scale=min(422/a.height,377/a.width)
  if i==1:scale=min(422/a.height,357/a.width)
  ly=578
 else:
  ly=base+34
  scale=min(300/a.height,341/a.width)
  if i in (6,7):dy=15
  if i in (9,10):dy=9
 w,h=round(a.width*scale*S),round(a.height*scale*S)
 a=a.resize((w,h),Image.Resampling.LANCZOS)
 # soft violet contact on rose snow
 shadow=Image.new('RGBA',(750*S,80*S))
 pen=ImageDraw.Draw(shadow)
 width=min(141,w/S*.33)
 if i in [6,7]:width=145
 for q,f in [(width,57),(.59*width,56 if not dy else 19)]:
  pen.ellipse(((375-q)*S,31*S,(375+q)*S,49*S),fill=(134,76,125,f))
 shadow=shadow.filter(ImageFilter.GaussianBlur(10*S))
 im.alpha_composite(shadow,((x-375)*S,(base-40)*S))
 im.alpha_composite(a,(x*S-w//2,(base-dy)*S-h))
 if row==0:text((x,ly),label,18,plum,bold=.75)
 else:
  text((x,ly),label,25,ink,bold=.95)
im.convert('RGB').resize((W,H),Image.Resampling.LANCZOS).save('out/sheet.png')
