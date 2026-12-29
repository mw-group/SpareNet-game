"""Compose the contact sheet from the actual exported-asset renders."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
import inspectref as rd, pickle
from functools import lru_cache
paper='#e7e4d9';news='#d5d5c9';night='#1c2527';ink='#1e2828';muted='#545f5d';amber='#e29a4d'
I=Image.new('RGB',(1600,4106),paper)
D=ImageDraw.Draw(I)
@lru_cache(None)
def font(size,face):
 try:return ImageFont.truetype(face,size)
 except:return ImageFont.load_default(size=size)
def text(x,y,s,size,col,face='Helvetica',anchor='lm'):
 D.text((x,y),s,col,font=font(size,face),anchor=anchor)
def rule(y,x0=40,x1=1560,col='#a8aaa2'):
 D.line((x0,y,x1,y),col,1)
def box(x,y,w,h,col):D.rectangle((x,y,x+w-1,y+h-1),col)
def cutout(file,x,y,w,h):
 im=Image.open('tmp/'+file+'.png').convert('RGBA')
 im=im.crop(im.getbbox());im.thumbnail((w,h),Image.Resampling.LANCZOS)
 I.paste(im,(int(x+(w-im.width)/2),int(y+(h-im.height)/2)),im)
def stats(mode):
 g,_=rd.read('out/'+mode+'-sniper-light.glb')
 return sum(g['accessors'][q['indices']]['count']//3 for m in g['meshes'] for q in m['primitives']),len(pickle.load(open('tmp/'+mode+'.pkl','rb')))
box(0,0,1600,152,night)
box(40,30,6,90,amber)
text(67,61,'CANYON STATION',62,paper,'Arial Bold')
text(70,111,'E Q U I P M E N T     /     L I G H T    S P O R T I N G    R I F L E',15,amber)
text(1560,55,'FIELD STUDIES     02',26,paper,'Helvetica','rm')
text(1560,107,'2 MODELS   /   1 ATLAS   /   4096 PX',17,'#abb5ac','Menlo','rm')
for index,mode in enumerate(['vm','w']):
 y=152+index*648
 tris,shells=stats(mode)
 box(41,y+27,42,25,ink)
 text(62,y+40,'0'+str(index+1),16,paper,'Menlo','mm')
 text(98,y+38,mode+'-sniper-light',32,ink,'Arial Bold')
 text(1558,y+40,('FIRST PERSON' if not index else 'WORLD')+f'     /     {tris:,} TRIANGLES',17,muted,'Helvetica','rm')
 rule(y+74)
 for x in (44,800,1556):D.line((x,y+68,x,y+80),muted)
 text(43,y+98,'S O F T   L I G H T     /     A L L   M A P S',14,muted)
 if not index:
  cutout(mode+'q',40,y+112,743,248)
  cutout(mode+'side',816,y+112,743,248)
 else:
  cutout(mode+'side',40,y+112,743,248)
  cutout(mode+'q',816,y+112,743,248)
 box(0,y+386,1600,262,news)
 text(43,y+408,'B A S E   C O L O U R   O N L Y',14,muted)
 cutout(mode+'flatl',42,y+434,738,187)
 cutout(mode+'flatr',820,y+434,738,187)
box(0,1448,1600,2800,night)
text(40,1496,'DETAILS',34,paper,'Arial Bold')
text(1560,1497,'RECEIVER   /   MUZZLE   /   BUTT',16,news,'Menlo','rm')
box(40,1538,970,510,'#858c85')
close=ImageOps.fit(Image.open('tmp/close.png').convert('RGBA'),(970,510),centering=(.5,.38))
I.paste(close,(40,1538),close)
for x,tag in [(1027,'front'),(1303,'back')]:
 box(x,1538,257,510,'#979c91')
 cutout(tag,x+8,1554,241,478)
text(40,2100,'PLAYER VIEW',36,paper,'Arial Bold')
text(1560,2103,'POLICE   /   65° VERTICAL   /   16:9   /   30 FPS',16,news,'Menlo','rm')
back=ImageOps.fit(Image.open('station.png').convert('RGB'),(752,423),method=Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(2.15))
back=Image.blend(back,Image.new('RGB',back.size,(127,134,139)),.21)
samples=[('idle',38,'Idle'),('run',9,'Run'),('fire',2,'Fire'),('aim-idle',30,'Aim'),('reload',18,'Reload   /   Magazine out'),('reload',45,'Reload   /   Seating'),('reload-empty',84,'Reload empty   /   Bolt back'),('look',25,'Look')]
for i,(tag,t,caption) in enumerate(samples):
 x=40+(i%2)*768;y=2146+(i//2)*488
 I.paste(back,(x,y))
 render=Image.open('tmp/'+tag+str(t)+'.png').convert('RGBA').resize(back.size,Image.Resampling.LANCZOS)
 I.paste(render,(x,y),render)
 text(x,y+450,f'{i+1:02d}',16,amber,'Menlo')
 text(x+37,y+450,caption,22,paper)
 text(x+752,y+450,f'F {t:02d}',16,'#adb7ae','Menlo','rm')
I.save('out/sheet.png')
I.resize((900,2310),Image.Resampling.LANCZOS).save('tmp/small.png')
