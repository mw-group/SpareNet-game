"""Lay out only flat emission renders of the exported mesh."""
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
import numpy as np
navy='#2d4774'; gold='#e6a036'; paper='#f9f4e8'; ink='#243e66'
W=1600; H=1760
canvas=Image.new('RGB',(W,H),paper)
def grad(w,h,a,b):
 return ImageOps.colorize(Image.linear_gradient('L').resize((w,h)),a,b)
def pic(name):
 return Image.open('tmp/'+name+'.png').convert('RGBA')
def show(name,box,fit=True):
 x,y,w,h=box
 a=pic(name)
 if fit:
  a=a.crop(a.getbbox())
  a=ImageOps.contain(a,(w,h),Image.Resampling.LANCZOS)
  x+=(w-a.width)//2
  y+=(h-a.height)//2
 else:a=ImageOps.fit(a,(w,h),Image.Resampling.LANCZOS)
 canvas.paste(a,(x,y),a)
def frame(name,x,y,w,h,fit=False):
 canvas.paste(grad(w,h,'#c5deed','#f7f8ec'),(x,y))
 show(name,(x,y,w,h),fit)
canvas.paste(grad(W,840,'#e3eff0','#f9f4e8'),(0,92))
show('test',(42,123,1516,760))
canvas.paste(grad(W,482,'#e4eeea','#e3edee'),(0,925))
show('reverse',(26,991,751,367))
frame('play',800,955,756,394)
frame('wash',44,1438,433,262)
frame('study',497,1438,605,262)
frame('pots',1122,1438,434,262)
# Supersample the lettering and crest to keep the edges quiet.
inklayer=Image.new('RGBA',(W*2,H*2))
pen=ImageDraw.Draw(inklayer)
def line(x,y,r,b,c):pen.rectangle((x*2,y*2,2*r-1,2*b-1),fill=c)
def label(x,y,s,size=19,col=navy,space=0,align='mid'):
 font=ImageFont.load_default(size=size*2)
 bounds=font.getbbox(s)
 width=sum(font.getlength(q) for q in s)+space*2*(len(s)-1)
 p=x*2-{'mid':width/2,'left':0,'right':width}[align]
 top=y*2-(bounds[1]+bounds[3])*.5
 for q in s:
  pen.text((round(p),round(top)),q,font=font,fill=col)
  p+=font.getlength(q)+space*2
def dot(x,y,r):pen.ellipse(((x-r)*2,(y-r)*2,(x+r)*2,(y+r)*2),fill=navy)
line(0,0,W,10,navy)
line(0,10,W,14,gold)
line(0,90,W,92,'#d1d9d2')
line(0,923,W,925,'#c7d8d5')
line(0,1406,W,1408,'#c7d8d5')
for x in [52,84]:
 for y in [41,65]:dot(x,y,4.5)
dot(68,53,10)
label(111,52,'Bathhouse Terrace',41,ink,.1,'left')
label(1376,54,'TABLE TENNIS',18,navy,2.5,'right')
line(1408,39,1410,68,gold)
label(1555,53,'room3',31,ink,.5,'right')
def tag(y,x,s):
 line(x,y-1.5,x+32,y+1.5,gold)
 label(x+48,y,s,17,navy,1.65,'left')
tag(146,46,'FRONT')
tag(973,46,'REVERSE')
label(1178,1378,'PLAYER VIEW',16,navy,2.1)
for x,s in [(260,'Wash tub'),(800,'Bath towels'),(1339,'Terracotta pots')]:
 label(x,1729,s,21,navy,.4)
line(0,H-5,W,H,navy)
canvas.paste(inklayer.resize(canvas.size,Image.Resampling.LANCZOS),mask=inklayer.getchannel('A').resize(canvas.size,Image.Resampling.LANCZOS))
canvas.save('out/sheet.png',compress_level=6)
canvas.resize((1000,1100),Image.Resampling.LANCZOS).save('tmp/checksheet.png')
