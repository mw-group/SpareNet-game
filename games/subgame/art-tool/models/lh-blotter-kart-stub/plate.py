"""Typeset the two rows of unlit, transparent Workbench renders."""
from PIL import Image,ImageDraw,ImageFont
import json,math
import numpy as np
from readglb import read
import os
S=2
W,H=1600,1024
ink='#1b2d3b';gold='#ffb822';red='#e34a32';cream='#fff5dc'
xx,yy=np.meshgrid(np.arange(W*S,dtype=np.float32)/S,np.arange(H*S,dtype=np.float32)/S)
def blend(lo,hi,t):
    return np.array(lo,dtype='f')+(np.array(hi,dtype='f')-np.array(lo,dtype='f'))*np.clip(t[:,:,None],0,1)
def g(x):return np.exp(-x*x)
base=blend([229,222,207],[250,248,240],g((yy-230)/340))
base+=g((xx-830)/729)[:,:,None]*1.7
k=649*S
base[k:]=blend([38,59,71],[19,32,47],(yy[k:]-648)/378)
def shade(x,y,w,a=.33):
    c=g((xx-x)/w)*g((yy-y)/12)*a+g((xx-x)/w*1.22)*g((yy-y)/4)*a*.68
    base[:]*=(1-c[:,:,None])
def frames(n,cols,rows):
    a=Image.open('tmp/'+n+'.png').convert('RGBA')
    sz=a.width//cols
    out=[]
    for j in range(rows*cols):
        x=j%cols*sz;y=j//cols*sz
        piece=a.crop((x,y,x+sz,y+sz))
        out.append(piece.crop(piece.getbbox()))
    return out
def dims(pic,h,w):
    zoom=min(w/pic.width,h/pic.height)
    return (round(pic.width*zoom*S),round(pic.height*zoom*S))
hero=frames('hero',4,1)
anim=frames('poses',3,2)
layout=[(161,550,405,277),(557,550,406,440),(952,550,405,283),(1337,564,430,429)]
objects=[]
for i,(x,y,h,w) in enumerate(layout):
    pic=hero[i]
    a,b=dims(pic,h,w)
    shade(x,y-(2 if i<3 else 10),a/S*.477,.24 if i<3 else .17)
    objects.append((pic,(a,b),(x*S-a//2,y*S-b)))
for i,pic in enumerate(anim):
    x=round((i+.5)*259+23)
    a,b=dims(pic,219,226)
    shade(x,898,a/S*.46,.27)
    objects.append((pic,(a,b),(x*S-a//2,898*S-b)))
sheet=Image.fromarray(base.clip(0,255).astype('uint8'))
d=ImageDraw.Draw(sheet)
for pic,size,at in objects:
    piece=pic.resize(size,Image.Resampling.LANCZOS)
    sheet.paste(piece,at,piece)
def line(x1,y1,x2,y2,color,width=1):
    d.line(tuple(int(round(q*S)) for q in (x1,y1,x2,y2)),fill=color,width=int(S*width))
def text(x,y,s,size,colour,spacing=1,anchor='middle',thick=0):
    font=ImageFont.load_default(size=S*size)
    widths=[d.textlength(a,font=font) for a in s]
    w=sum(widths)+S*spacing*(len(s)-1)
    pos=x*S-w*{'middle':.5,'left':0,'right':1}[anchor]
    for letter,a in zip(s,widths):
        d.text((round(pos),round(y*S)),letter,font=font,anchor='ls',fill=colour,stroke_width=thick,stroke_fill=colour)
        pos+=a+spacing*S
def shape(points,c,ox=0,oy=0,slant=0):
    d.polygon([((ox+x-slant*y)*S,(oy+y)*S) for x,y in points],fill=c)
def circle(x,y,r,c):
    d.ellipse(((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S),fill=c)
for i in range(3):
    line(39+8*i,58+10*i,76,58+10*i,red,5)
    circle(39+8*i,58+10*i,2.5,red)
circle(96,69,34,ink);circle(96,69,28,gold)
for t in [-1,1]:
    shape([(t*x,y) for x,y in [(1,-21),(12,2),(6,16),(1,19)]],ink,96,69,.17)
circle(96,69,3.2,gold)
# Cut racing lettering
for x,outline in [
    (159,[(8,0),(40,0),(40,10),(14,10),(13,12),(13,16),(33,16),(40,22),(40,36),(32,44),(0,44),(0,34),(26,34),(27,32),(27,28),(7,28),(0,22),(0,8)]),
    (204,[(0,0),(41,0),(41,11),(27,11),(27,44),(14,44),(14,11),(0,11)]),
    (250,[(0,0),(13,0),(13,33),(27,33),(27,0),(40,0),(40,36),(32,44),(8,44),(0,36)]),
    (297,[(0,0),(34,0),(41,7),(41,17),(36,21),(41,25),(41,37),(34,44),(0,44)])]:
    shape(outline,ink,x,47,.213)
for y in [10,27]:shape([(13,y),(26,y),(28,y+2),(28,y+5),(26,y+7),(13,y+7)],'#f6f3ea',297,47,.213)
line(381,69,952,69,'#b4b1a2',1.2)
g0,_,_=read('out/lh-blotter-kart-stub.glb')
n=g0['accessors'][g0['meshes'][0]['primitives'][0]['indices']]['count']//3
text(1557,75,f'{n:,} TRIANGLES    /    1024 x 1024 RGB    /    UNLIT',15,'#394e58',2.12,'right')
for (x,y,h,w),txt in zip(layout,['FRONT','SIDE','BACK','THREE QUARTERS']):
    text(x,605,txt,15,'#364d58',3.25)
line(0,647,1600,647,red,6)
line(0,647,210,647,gold,6)
line(1352,647,1600,647,gold,6)
for i,(label,fr) in enumerate([('IDLE',18),('LEAN',1),('AIR',5),('HIT',5),('LEAN',31),('CHEER',18)]):
    x=round((i+.5)*259+23)
    text(x,945,label,20,cream,2.6)
    text(x,973,'%.2f s'%(fr/24),15,'#ffc362',1.35)
sheet.resize((W,H),Image.Resampling.LANCZOS).save('out/sheet.png')
# Race scale check at 50 degrees vertical field of view, 540 display pixels.
proof=Image.new('RGB',(1050,340),(53,62,73))
for i,metres in enumerate([3,4,5]):
    z=round(540*1.57/(2*metres*math.tan(math.radians(25))))
    a=hero[2];a=a.resize((round(a.width*z/a.height),z),Image.Resampling.LANCZOS)
    proof.paste(a,(175+i*350-a.width//2,318-z),a)
proof.save('tmp/distance.png')
