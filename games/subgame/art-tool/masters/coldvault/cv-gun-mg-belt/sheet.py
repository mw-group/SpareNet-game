# Print layout. All views and lighting come from the exports loaded by studio.py.
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageFilter
import numpy as np
from functools import lru_cache
from rig import readglb
def count(name):
 doc,_=readglb('out/'+name+'-mg-belt.glb')
 return sum(doc['accessors'][m['primitives'][0]['indices']]['count']//3 for m in doc['meshes'])
VM=count('vm');WORLD=count('w')
paper='#e9e6dd';ink='#1b2224';orange='#edb35b';faint='#b1b2a9'
W=1600
out=Image.new('RGB',(W,4390),ink)
d=ImageDraw.Draw(out)
@lru_cache(None)
def face(sz,k):
 return ImageFont.truetype(['Arial.ttf','Arial Bold.ttf','Menlo.ttc'][k],sz)
def word(x,y,txt,sz,c,k=0,anchor='lm'):
 d.text((x,y),txt,font=face(sz,k),fill=c,anchor=anchor)
def tile(name):return Image.open('tmp/'+name+'.png').convert('RGBA')
def put(im,x,y):
 out.paste(im,(x,y),im)
def fit(im,w,h):
 im=im.crop(im.getbbox());im.thumbnail((w,h),Image.Resampling.LANCZOS);return im
def profile(name,x,y,ww,hh):
 im=fit(tile(name),ww,hh);put(im,x+(ww-im.width)//2,y+(hh-im.height)//2)
def bg(y,h,a,b):
 v=(np.arange(h)/h)[:,None]
 line=np.array(a)*(1-v)+np.array(b)*v
 im=Image.fromarray(np.uint8(np.repeat(line[:,None,:],W,axis=1)))
 out.paste(im,(0,y))
def tag(x,y,v):
 d.rectangle((x,y-15,x+52,y+14),fill=ink);word(x+26,y,str(v).zfill(2),18,paper,2,'mm')
def small(y,v):
 word(45,y,v,16,'#535858',2)
 d.line((344,y,1555,y),fill='#b1afa5',width=1)
 d.line((1555,y-5,1555,y+5),fill='#747773',width=2)
 d.line((800,y-4,800,y+4),fill='#747773',width=2)
d.rectangle((45,42,51,124),fill=orange)
word(78,72,'CANYON STATION',57,paper,1)
word(82,118,'E Q U I P M E N T    /    B E L T - F E D   L I G H T   M A C H I N E   G U N',16,orange,2)
word(1555,65,'FIELD STUDIES     02',21,paper,2,'rm')
word(1555,112,'2 MODELS    /    1 ATLAS    /    4096 PX',17,faint,2,'rm')
y=162
for i,name in enumerate(['vm','w']):
 d.rectangle((0,y,W,y+387),fill=paper)
 d.rectangle((0,y+388,W,y+687),fill='#d7d6cb')
 tag(45,y+42,i+1);word(115,y+43,name+'-mg-belt',33,ink,1)
 word(1555,y+42,('FIRST PERSON    /    {:,} TRIANGLES'.format(VM) if not i else 'WORLD    /    {:,} TRIANGLES'.format(WORLD)),18,'#424a4c',2,'rm')
 small(y+91,'SOFT LIGHT   /   ALL MAPS')
 small(y+419,'BASE COLOR ONLY')
 for j in (0,1):
  x=36+j*779
  profile(name+'Lit'+str(j),x,y+110,750,255)
  profile(name+'Flat'+str(j),x,y+439,750,228)
 y+=688
word(45,y+57,'RECEIVER & HEAT SHIELD',28,paper,1)
word(1555,y+57,'FEED TRAY    /    WINDAGE    /    FOLDED BIPOD',16,faint,2,'rm')
for x,w,name in ((45,882,'hero'),(944,611,'cooler')):
 im=ImageOps.fit(tile(name),(w,376),method=Image.Resampling.LANCZOS)
 d.rectangle((x,y+103,x+w-1,y+478),fill='#949895')
 put(im,x,y+103)
y+=490
word(45,y+60,'PLAYER VIEW',30,paper,1)
word(1555,y+60,'POLICE    /    65° VERTICAL    /    16:9    /    30 FPS',17,faint,2,'rm')
y+=110
back=ImageOps.fit(Image.open('courtyard.png').convert('RGB'),(744,419),method=Image.Resampling.LANCZOS)
# Lens falloff on the environment plate. The model layer stays at full resolution.
back=back.filter(ImageFilter.GaussianBlur(3.3))
for i,(name,f) in enumerate([('Idle',0),('Run',9),('Fire',2),('Aim',0),('Reload   /   Lifting cover',18),('Reload   /   Box out',42),('Reload empty   /   Charging',99),('Look',32)]):
 x=45+(i%2)*766;yy=y+i//2*495
 pic=tile('game'+str(i)).resize(back.size,Image.Resampling.LANCZOS)
 out.paste(back,(x,yy));put(pic,x,yy)
 word(x,yy+449,'{:02d}'.format(i+1),17,orange,2)
 word(x+43,yy+449,name,20,paper,1)
 word(x+744,yy+449,'F {:03d}'.format(f),16,faint,2,'rm')
y+=4*495
d.line((45,y,1555,y),fill='#51585a')
word(45,y+43,'MG-BELT',16,orange,2)
word(1555,y+43,'BLUED STEEL    /    PHENOLIC    /    ENAMEL    /    BRASS',16,faint,2,'rm')
out=out.crop((0,0,W,y+84));out.save('out/sheet.png')
out.thumbnail((800,2250),Image.Resampling.LANCZOS);out.save('tmp/page.png')
