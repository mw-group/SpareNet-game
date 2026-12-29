from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageFilter,ImageEnhance
import json,numpy as np
ink='#181e20';muted='#abaea7';white='#eeebe2';gold='#d99852';ivory='#dddcd3'
P=Image.new('RGB',(1600,4555),ink)
def label(x,y,text,size,c=ink,bold=0,align='lm',spacing=None):
 font=ImageFont.load_default(size=size)
 dr=ImageDraw.Draw(P)
 if spacing:
  for t in text:
   dr.text((x,y),t,font=font,fill=c,anchor=align,stroke_width=bold)
   x+=dr.textlength(t,font=font)+spacing
 else:dr.text((x,y),text,font=font,fill=c,anchor=align,stroke_width=bold)
def box(x,y,w,h,c): ImageDraw.Draw(P).rectangle([x,y,x+w-1,y+h-1],fill=c)
def get(n):return Image.open('tmp/'+n+'.png').convert('RGBA')
def place(n,pos,wh):
 im=get(n).resize(wh,Image.Resampling.LANCZOS)
 P.paste(im,pos,im)
box(45,33,6,68,gold)
label(72,52,'CANYON STATION',42,white,1,spacing=1.5)
label(74,94,'ARMOURY   /   HEAVY PISTOL',16,gold,spacing=2.4)
label(1554,54,'07   /   SATIN STEEL',21,white,0,'rm')
label(1554,91,'SHARED ATLAS     4096  x  4096',15,muted,0,'rm')
parts=json.load(open('tmp/parts.json'));world=np.load('tmp/world.npz')
nums=[sum(a[3] for a in parts),sum(len(world[str(i)+'f']) for i in range(len(parts)))]
for j,name in enumerate(('vm-pistol-heavy','w-pistol-heavy')):
 y=132+994*j
 box(0,y,1600,994,ivory)
 box(0,y+545,1600,449,'#bfc0b9')
 box(0,y,1600,2,ink)
 box(41,y+22,45,29,ink)
 label(51,y+37,'0'+str(j+1),17,white)
 label(102,y+36,name,31,ink,1)
 label(1558,y+38,f'{nums[j]:,} TRIANGLES      /      '+['FIRST PERSON','WORLD'][j],18,ink,0,'rm')
 box(42,y+68,1516,1,'#9c9b95')
 label(43,y+91,'STUDIO LIGHT     /     ALL MAPS',15,'#424847',0,spacing=1.3)
 label(43,y+571,'BASE COLOUR ONLY',15,'#424847',0,spacing=1.3)
 for i,k in enumerate('abcd'):
  nm='p'+str(j)+k
  im=get(nm)
  im=im.crop(im.getbbox())
  im.thumbnail((729,413 if i<2 else 375),Image.Resampling.LANCZOS)
  x=400+800*(i%2)-im.width//2
  yy=y+(321 if i<2 else 782)-im.height//2
  P.paste(im,(x,yy),im)
label(43,2164,'SURFACE STUDIES',24,white,1,spacing=1.6)
label(1556,2164,'MACHINED STEEL     /     SIGHT PICTURE     /     GRIP INLAY',15,muted,0,'rm')
for i in range(3):
 x=40+i*511
 box(x,2201,498,349,'#494c4b')
 place('macro'+str(i+1),(x,2201),(498,349))
label(43,2604,'PLAYER VIEW',29,white,1,spacing=1.3)
label(1556,2604,'POLICE     /     65 DEG VERTICAL     /     16:9     /     30 FPS',16,muted,0,'rm')
bg=Image.open('yard.png').convert('RGB')
for i,(k,title) in enumerate([('idle','Idle'),('run','Run'),('fire','Fire'),('aim','Aim'),('out','Reload   /   Withdrawal'),('in','Reload   /   Insertion'),('close','Empty reload   /   Slide locked'),('look','Inspection')]):
 x=40+i%2*768;y=2650+i//2*474
 tile=ImageOps.fit(bg,(752,423),Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(2.35))
 tile=ImageEnhance.Color(tile).enhance(.72)
 tile=Image.blend(tile,Image.new('RGB',tile.size,(89,100,111)),.18)
 P.paste(tile,(x,y));place(k,(x,y),tile.size)
 label(x+1,y+445,f'{i+1:02}',14,gold)
 label(x+38,y+445,title,18,white)
P.save('out/sheet.png')
