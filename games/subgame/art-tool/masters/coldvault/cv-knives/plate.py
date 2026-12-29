from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
import os,math
from functools import lru_cache
W=1600
ink='#202727';paper='#e7e4d9';pale='#d6d5cb';grey='#94958d';gold='#e59a46';muted='#505850'
I=Image.new('RGB',(W,7200),ink);D=ImageDraw.Draw(I)
@lru_cache(None)
def font(name,size):return ImageFont.truetype(name,size)
def text(x,y,label,size,col,style='Menlo',right=False):
 D.text((x,y),label,font=font(style,size),fill=col,anchor='rm' if right else 'lm')
def rect(x,y,w,h,col):D.rectangle((x,y,x+w-1,y+h-1),col)
def im(name):return Image.open('tmp/'+name+'.png').convert('RGBA')
def fit(o,w):
 return o.resize((w,int(o.height*w/o.width)),Image.Resampling.LANCZOS)
def cut(o,x,y,shadow=0):
 if shadow:
  alpha=o.getchannel('A').filter(ImageFilter.GaussianBlur(shadow)).point(lambda k:k*.21)
  I.paste((26,23,18),(x+2,y+shadow,x+o.width+2,y+o.height+shadow),alpha)
 I.paste(o,(x,y),o)
def panel(name,center,cy,w,shadow=0):
 o=fit(im(name),w)
 cut(o,center-o.width//2,cy-o.height//2,shadow)
bold='Arial Bold'
rect(46,37,7,85,gold)
text(78,68,'CANYON STATION',55,paper,bold)
text(80,113,'E Q U I P M E N T    /    B L A D E S',16,gold)
text(1553,60,'FIELD STUDIES    02',24,paper,bold,True)
text(1553,107,'4 MODELS   /   1 SHARED ATLAS   /   4096 PX',16,'#b7bab3',right=True)
y=158
for j,(prefix,who,n,tris,kind) in enumerate([('vm','police','P',6954,'FIRST PERSON'),('w','police','P',6954,'WORLD'),('vm','robber','R',6932,'FIRST PERSON'),('w','robber','R',6932,'WORLD')]):
 rect(0,y,W,487,paper)
 rect(45,y+25,50,30,ink)
 text(56,y+40,'0'+str(j+1),18,paper,bold)
 text(111,y+41,prefix+'-knife-'+who,32,ink,bold)
 text(1554,y+41,kind+'    /    '+('297' if n=='P' else '221')+' MM    /    '+str(tris)+' TRIANGLES',16,muted,right=True)
 rect(46,y+73,1508,1,grey)
 text(48,y+94,'SOFT LIGHT    /    ALL MAPS',14,muted)
 rect(799,y+112,1,170,'#bcbdb3')
 for k,x in enumerate((406,1194)):
  a=k if prefix=='vm' else k+2
  panel('light'+n+str(a),x,y+192,759,6)
 rect(0,y+297,W,190,pale)
 text(48,y+318,'BASE COLOR ONLY',14,muted)
 for k,x in enumerate((406,1194)):
  panel('base'+n+str(k if prefix=='vm' else 1-k),x,y+400,662)
 y+=488
y+=37
text(46,y,'DETAILS',26,paper,bold)
text(1554,y,'BLACK OXIDE  /  VULCANIZED RUBBER                   BRASS  /  HORN',16,'#c3c5b9',right=True)
y+=37
for x,n in ((46,'P'),(804,'R')):
 rect(x,y,750,353,'#94988f')
 panel('detail'+n,x+375,y+176,750)
y+=390
bg=Image.open('art/yard.png').convert('RGB')
bg=ImageOps.fit(bg,(372,209),method=Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(1.9))
bg=Image.blend(bg,Image.new('RGB',bg.size,(192,188,176)),.24)
duration={'idle':3,'run':.6,'draw':.6,'away':.3,'cut-left':.45,'cut-right':.45,'stab':.9,'look':2.5}
for n,who in [('P','police'),('R','robber')]:
 rect(46,y+11,6,43,gold)
 text(68,y+33,'PLAYER VIEW    /    vm-knife-'+who,28,paper,bold)
 text(1554,y+35,'POLICE ARMS    /    65° VERTICAL    /    16:9    /    60 FPS',16,'#c3c5b9',right=True)
 y+=63
 for j,(act,dur) in enumerate(duration.items()):
  text(46,y+21,'0'+str(j+1),16,gold)
  text(87,y+21,act,21,paper,bold)
  text(1554,y+21,('LOOP    /    ' if j<2 else '')+('%g'%dur)+' s',16,'#c3c5b9',right=True)
  y+=43
  for k in range(4):
   x=46+379*k
   o=im('act'+n+act+str(k)).resize(bg.size,Image.Resampling.LANCZOS)
   I.paste(bg,(x,y));cut(o,x,y)
  y+=214
 y+=23
I.crop((0,0,W,y+6)).save('out/sheet.png',compress_level=6)
print('sheet',W,y+6)
