"""Lay out the rendered turntable, surface crops and in-game frames."""
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageFilter
from playback import *
from functools import lru_cache
@lru_cache(None)
def font(size,weight):
 return ImageFont.truetype('Menlo.ttc' if weight==10 else 'HelveticaNeue.ttc',size,index=weight if weight!=10 else 0)
charcoal='#1b2123'; bone='#e6e3d9';ink='#1e2527';faint='#535b5c';muted='#b5b9b4';gold='#e4a048';pale='#d3d2c9'
sheet=Image.new('RGB',(1600,4050),charcoal);d=ImageDraw.Draw(sheet)
def text(x,y,s,size,color=bone,style=0,right=False):
 d.text((x,y),s,fill=color,font=font(size,style),anchor='rm' if right else 'lm')
def box(x,y,w,h,color):
 d.rectangle([x,y,x+w-1,y+h-1],fill=color)
def render(k):
 return Image.open('tmp/'+k+'.png').convert('RGBA')
def center(im,x,y,w,h):
 im=ImageOps.contain(im,(w,h),method=Image.Resampling.LANCZOS)
 sheet.paste(im,(int(x-im.width*.5),int(y-im.height*.5)),im)
def lay():
 box(40,31,6,88,gold)
 text(69,60,'CANYON STATION',54,bone,1)
 text(71,109,'E Q U I P M E N T    /    S E L F - L O A D I N G   S H O T G U N',15,gold,1)
 text(1560,52,'FIELD STUDIES    02',26,bone,0,True)
 text(1560,101,'2 MODELS    /    1 ATLAS    /    4096 PX',17,muted,10,True)
 for j,which in enumerate(('view','world')):
  y=150+710*j
  box(0,y,1600,710,bone)
  box(40,y+23,42,28,ink)
  text(51,y+36,'0'+str(j+1),16,bone,10)
  text(99,y+34,['vm-shotgun-auto','w-shotgun-auto'][j],32,ink,1)
  t=sum(len(i)//3 for a,i in arrays(*[(view,V),(worldasset,W)][j]))
  text(1560,y+36,('FIRST PERSON' if j==0 else 'WORLD')+'    /    '+format(t,',')+' TRIANGLES',17,faint,10,True)
  box(40,y+69,1520,1,'#999c97')
  for x in [41,800,1559]:box(x,y+64,1,11,faint)
  for row,style in enumerate(('lit','unlit')):
   if row:box(0,y+408,1600,302,pale)
   text(42,y+(434 if row else 92),'BASE COLOR ONLY' if row else 'SOFT LIGHT   /   ALL MAPS',15,faint,10)
   for i in range(2):
    im=render(which+style+str(i));im=im.crop(im.getbbox())
    center(im,417+766*i,y+(567 if row else 249),670 if row else 744,249 if row else 289)
 y=1570
 text(40,y+46,'DETAILS',32,bone,1)
 text(1560,y+46,'APERTURE    /    HEAT SHIELD    /    BOLT',16,muted,10,True)
 for i in range(3):
  im=render('detail'+str(i))
  im=ImageOps.fit(im,(496,332),method=Image.Resampling.LANCZOS)
  x=40+512*i
  box(x,y+87,496,332,'#858985');sheet.paste(im,(x,y+87),im)
 text(40,2056,'PLAYER VIEW',32,bone,1)
 text(1560,2056,'POLICE    /    65° VERTICAL    /    16:9    /    30 FPS',16,muted,10,True)
 plate=ImageOps.fit(Image.open('art/station.png').convert('RGB'),(752,423),method=Image.Resampling.LANCZOS)
 # Defocused environment on the backing layer keeps the hands in focus.
 plate=plate.filter(ImageFilter.GaussianBlur(3.1))
 labels=['Idle','Run','Fire','Aim','Reload  /  Magazine out','Reload  /  Seating','Reload empty  /  Charging','Look']
 for j,((k,f),label) in enumerate(zip(frames(),labels)):
  x=40+(j%2)*768;y=2100+(j//2)*482
  sheet.paste(plate,(x,y))
  im=render('game'+str(j)).resize((752,423),Image.Resampling.LANCZOS);sheet.paste(im,(x,y),im)
  text(x,y+446,'0'+str(j+1),15,gold,10)
  text(x+37,y+446,label,21,bone)
  text(x+752,y+446,'F '+str(f).zfill(2),15,muted,10,True)
 sheet.save('out/sheet.png',compress_level=6)
if __name__=='__main__':lay()
