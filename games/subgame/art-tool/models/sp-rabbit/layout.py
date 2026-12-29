"""Typeset the unlit Workbench proofs. No filters or lighting on the model."""
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from poses import moments
from math import sin,cos,pi
W,H=1600,1770
gold='#d1874c';tomato='#cf3934';ink='#114958';deep='#574361';teal='#08686a'
rng=np.random.default_rng(71)
y,x=np.mgrid[0:H,0:W].astype('f')
base=np.zeros((H,W,3),'f')
bands=[0,115,420,670,729,797,798,1020,1143,1187,1245,1246,1490,1630,1673,1770]
cols=['ffeacb','ffefd6','fce9df','f3cfc3','e3bcc1','ffe4ce','fff0d9','fbe5d3','f7d3cd','f1ccd0','ffe5d6','ffedd7','ffe8ce','e3ccda','e5cfdd','ffead7']
for i in range(3):base[:,:,i]=np.interp(y,bands,[int(c[2*i:2*i+2],16) for c in cols])
base+=rng.normal(0,1.55,(H,W,1)).astype('f')
base+=(2.4*np.sin(x/226+y/131))[:,:,None]
# Soft snow contact on the ground plane
centers=[207,592,973,1374]
for row,bottom in enumerate([725,1155,1615]):
 for j,cx in enumerate(centers):
  sx=[125,106,117,126][j] if row==0 else [82,81,98,95][j]
  sy=17 if not row else 11
  r=((x-cx)/sx)**2+((y-bottom)/sy)**2
  base-=np.exp(-r*.34)[:,:,None]*[26,20,11]
  base-=np.exp(-r*1.62)[:,:,None]*[34,27,13]
canvas=Image.fromarray(np.clip(base,0,255).astype('uint8')).convert('RGBA')
draw=ImageDraw.Draw(canvas,'RGBA')
for _ in range(450):
 x0=rng.integers(7,1592);y0=rng.integers(96,1700)
 r=rng.choice([.4,.5,1,1,2,2.6])
 draw.ellipse((x0-r,y0-r,x0+r,y0+r),'#fff9e8')
 if rng.random()<.123:
  d=5+r
  draw.polygon([(x0,y0-d),(x0+1,y0-1),(x0+d*.8,y0),(x0+1,y0+1),(x0,y0+d),(x0-1,y0+1),(x0-d*.8,y0),(x0-1,y0-1)],'#fffdfa')
def label(x,y,t,size,fill,stroke=0,align=0,spacing=0):
 f=ImageFont.load_default(size=size)
 if spacing==0:
  a,b,w,h=f.getbbox(t);draw.text((round(x-(w-a)*(.5+.5*align)),round(y-(b+h)*.5)),t,font=f,fill=fill,stroke_width=stroke,stroke_fill=fill)
 else:
  widths=[f.getlength(c) for c in t];w=sum(widths)+spacing*(len(t)-1)
  xx=x-w*(.5+.5*align)
  for c,d in zip(t,widths):
   if c!=' ':draw.text((round(xx),round(y-size*.65)),c,font=f,fill=fill,stroke_width=stroke,stroke_fill=fill)
   xx+=d+spacing
def star(x,y,r,c):
 for i in range(6):
  a=pi*i/3+pi/2
  def pt(t,q=0):return round(x+r*(sin(a)*t+cos(a)*q)),round(y+r*(cos(a)*t-sin(a)*q))
  draw.line((pt(0),pt(1)),c,4)
  for s in [-1,1]:
   draw.line((pt(.55),pt(.81,s*.26)),c,3)
   draw.line((pt(.2),pt(.37,s*.20)),c,3)
star(71,57,30,tomato)
label(123,55,'Snowball Fight',57,ink,2,-1)
label(1552,41,'SAFFRON   /   RABBIT',24,ink,1,1,2)
label(1552,79,'MOTION SHEET     +     30 FPS     +     UNLIT',15,deep,0,1,1)
def figure(f,cx,bottom,maxw,maxh):
 im=Image.open('tmp/'+f+'.png').convert('RGBA');im=im.crop(im.getbbox())
 s=min(maxh/im.height,maxw/im.width)
 im=im.resize((round(im.width*s),round(im.height*s)),Image.Resampling.LANCZOS)
 canvas.alpha_composite(im,(round(cx-im.width/2),round(bottom-im.height)))
for j,l in enumerate(['FRONT','SIDE','BACK','THREE-QUARTER']):
 figure('hero'+str(j),centers[j],722,372,604)
 label(centers[j],765,l,17,deep,1,0,2)
for y1 in (797,1245):
 for x0 in range(44,1549,18):draw.line((x0,y1,x0+10,y1),fill='#dcae9a',width=2)
for j,(act,fr,a,b) in enumerate(moments):
 col=j%4;row=j//4;cx=centers[col];by=1153+row*460
 figure('act'+str(j),cx,by-[0,8,9,24,0,15,0,0][j],352,[306,320,302,284,323,312,324,301][j])
 label(cx,by+37,act,28,ink,1)
 label(cx,by+71,'F%02d'%fr,15,deep,0,0,2)
star(70,1731,14,tomato)
label(103,1731,'SAFFRON',15,ink,1,-1,2)
label(1554,1731,'21 CLIPS    /    42 BONES    /    5,318 TRIANGLES',15,deep,0,1,1)
canvas.convert('RGB').save('out/sheet.png')

# The same orthographic frustum and plain wool for all six portraits.
# Keep full bleeds at ear and scarf crops, with captions outside the renders.
from poses import portraits
W,H=1600,1140
y,x=np.mgrid[:H,:W].astype('f')
background=np.zeros((H,W,3),'f')
stops=[0,82,83,410,704,705,779,780,1090,1091,1140]
shades=['fff3d9','ffedd2','ffebcb','ffe8dd','efc8c7','fff0da','fff0da','ffecd3','eed0ce','ffeed5','ffefd7']
for i in range(3):
 background[:,:,i]=np.interp(y,stops,[int(c[2*i:2*i+2],16) for c in shades])
background+=rng.normal(0,1.3,(H,W,1)).astype('f')
canvas=Image.fromarray(np.clip(background,0,255).astype('uint8')).convert('RGBA')
draw=ImageDraw.Draw(canvas,'RGBA')
star(59,41,21,tomato)
label(98,40,'Saffron',42,ink,1,-1)
label(1554,41,'SNOWBALL FIGHT     /     FACIAL EXPRESSIONS',18,deep,0,1,2)
def portrait(key,left,top,w,h):
 im=Image.open('tmp/face-'+key+'.png').convert('RGBA')
 assert im.size==(1080,840)
 canvas.alpha_composite(im.resize((w,h),Image.Resampling.LANCZOS),(left,top))
for j,key in enumerate(('before','rest')):
 portrait(key,800*j,83,800,622)
 label(400+800*j,742,('Before','After')[j],32,deep if not j else ink,1)
for j,(key,action,f) in enumerate(portraits[1:]):
 portrait(key,400*j,780,400,311)
 label(400*j+24,1114,key.capitalize(),24,ink,1,-1)
 label(400*j+376,1115,action+'   /   F%02d'%f,16,deep,0,1,1)
for top,bottom,count in [(83,704,2),(780,1090,4)]:
 for i in range(1,count):
  q=1600*i//count
  draw.line((q,top,q,bottom),'#fff2da',4)
 for pos in [top-1,bottom+1]:
  draw.line((0,pos,1599,pos),'#dda598',1)
canvas.convert('RGB').save('out/proof-face.png')
