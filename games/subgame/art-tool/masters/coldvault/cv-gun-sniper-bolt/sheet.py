# Contact print for the studio. Lit and flat passes from Blender.
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np,os
from pathlib import Path
from ref import GL
W,H=1600,4446
ink='#1d2426';paper='#e3dfd3';brass='#da9441';fog='#b5b9b4'
page=Image.new('RGB',(W,H),ink);d=ImageDraw.Draw(page)
def font(size,style='regular'):
 family={'regular':'Arial','bold':'Arial Bold','narrow':'Arial Narrow Bold','mono':'Courier New','heavy':'Arial Narrow Bold'}[style]
 return ImageFont.truetype(family+'.ttf',size)
def text(x,y,msg,size,c=ink,style='regular',anchor='lm',tracking=0):
 f=font(size,style)
 if not tracking:d.text((x,y),msg,fill=c,font=f,anchor=anchor)
 else:
  for ch in msg:
   d.text((x,y),ch,font=f,fill=c,anchor=anchor);x+=f.getlength(ch)+tracking
def rect(x,y,w,h,c):d.rectangle((x,y,x+w-1,y+h-1),fill=c)
def image(name,x,y,w,h):
 im=Image.open('tmp/'+name+'.png').convert('RGBA')
 im=im.crop(im.getbbox());im.thumbnail((w,h),Image.Resampling.LANCZOS)
 page.paste(im,(int(x+(w-im.width)/2),int(y+(h-im.height)/2)),im)
def count(name):
 g=GL('out/'+name+'.glb')
 return sum(len(g.arr(p['indices']))//3 for mesh in g.j['meshes'] for p in mesh['primitives'])
def row(y,h,n,name,detail,c):
 rect(0,y,1600,h,c);rect(44,y+23,44,28,ink)
 text(66,y+37,n,16,paper,'bold','mm');text(102,y+37,name,31,ink,'bold')
 text(1556,y+38,'%s     /     %s TRIANGLES'%(detail,format(count(name),',')),17,'#515a58','regular','rm')
 rect(44,y+70,1512,1,'#a2a498')
 for x in (45,800,1554):
  rect(x,y+65,1,11,ink);rect(x-5,y+70,11,1,ink)
# Header and inventory
rect(42,29,7,84,brass)
text(70,57,'CANYON STATION',65,paper,'heavy',tracking=1)
text(74,107,'EQUIPMENT   /   PRECISION RIFLE',15,brass,'regular',tracking=4)
text(1556,52,'FIELD STUDIES    02',26,paper,'regular','rm')
text(1556,97,'2 MODELS    /    1 ATLAS    /    4096 PX',18,fog,'mono','rm')
def sub(y,msg):
 text(46,y,msg,13,'#515a58',tracking=2.7)
def spread(prefix,y,h=202):
 image(prefix+'-side',49,y,730,h);image(prefix+'-right',819,y,730,h)
row(144,1100,'01','vm-sniper-bolt','FIRST PERSON',paper)
sub(234,'SOFT LIGHT    /    ALL MAPS')
image('vmlit-side',53,256,1494,323)
rect(45,594,1510,1,'#cac7bc')
image('vmlit-right',53,606,1494,375)
rect(0,996,1600,248,'#d0cec2')
sub(1018,'BASE COLOUR ONLY')
spread('vm',1031,192)
row(1244,565,'02','w-sniper-bolt','WORLD',paper)
sub(1336,'SOFT LIGHT    /    ALL MAPS')
spread('wlit',1348,195)
rect(0,1561,1600,248,'#d0cec2')
sub(1583,'BASE COLOUR ONLY')
spread('w',1596,192)
rect(0,1809,1600,512,paper)
text(45,1852,'DETAILS',35,ink,'narrow')
text(1556,1853,'OPTICS    /    RECEIVER    /    STOCK',16,'#515a58','regular','rm')
for col,name in enumerate(('detail','action')):
 x=42+col*768
 y=1891
 rect(x,y,748,391,'#818989')
 im=Image.open('tmp/'+name+'.png').convert('RGBA').resize((782,391),Image.Resampling.LANCZOS).crop((17,0,765,391))
 page.paste(im,(x,y),im)
text(42,2380,'PLAYER VIEW',40,paper,'narrow')
text(1556,2381,'POLICE     /     65° VERTICAL     /     16:9     /     30 FPS',17,paper,'regular','rm')
back=Image.open('plate.png').convert('RGB').resize((882,504),Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(5.7))
keys=[('idle',32,'Idle'),('run',8,'Run'),('fire',2,'Fire'),('aim-idle',30,'Aim'),('reload',21,'Reload   /   Magazine out'),('reload',47,'Reload   /   Insertion'),('reload-empty',77,'Reload empty   /   Bolt open'),('look',25,'Look')]
for i,(ac,frame,label) in enumerate(keys):
 x=40+(i%2)*768;y=2432+(i//2)*497
 w,h=752,423
 dx,dy=[(56,32),(85,43),(53,13),(56,34),(68,44),(64,40),(46,39),(76,42)][i]
 bg=back.crop((dx,dy,dx+w,dy+h))
 Y,X=np.ogrid[-1:1:h*1j,-1:1:w*1j]
 pixels=np.array(bg,dtype=float)*(1.04-.062*(X**2+Y**2))[:,:,None]+np.random.default_rng(i+43).normal(0,2.1,(h,w,1))
 tile=Image.fromarray(np.clip(pixels,0,255).astype('B'))
 im=Image.open('tmp/lit-'+ac+str(frame)+'.png').resize((w,h),Image.Resampling.LANCZOS)
 tile.paste(im,(0,0),im);page.paste(tile,(x,y))
 text(x+1,y+445,'%02d'%(i+1),16,brass,'bold')
 text(x+36,y+446,label,21,paper)
 text(x+w-3,y+446,'F %02d'%frame,16,fog,'mono','rm')
page.save('out/sheet.png',compress_level=6)
