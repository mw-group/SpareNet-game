from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
from pathlib import Path
import pickle
W=1600;H=3860
coal='#1b2224';paper='#e4e1d7';putty='#d1d0c7';shade='#555d5b';amber='#e5a250'
im=Image.new('RGB',(W,H),coal);dr=ImageDraw.Draw(im)
def label(x,y,word,size=18,color=paper,style='Arial',anchor='lm',gap=0):
 font=ImageFont.truetype('/System/Library/Fonts/Supplemental/'+style+'.ttf',size)
 if not gap:dr.text((x,y),word,fill=color,font=font,anchor=anchor)
 else:
  for char in word:
   dr.text((x,y),char,fill=color,font=font,anchor=anchor);x+=font.getlength(char)+gap
def rule(x,y,w,h,c):dr.rectangle([x,y,x+w-1,y+h-1],fill=c)
def pic(name,x,y,w,h,back=None):
 r=Image.open('tmp/'+name+'.png').convert('RGBA')
 if back:rule(x,y,w,h,back)
 if r.width*h==r.height*w:r=r.resize((w,h),Image.Resampling.LANCZOS)
 else:r=ImageOps.contain(r,(w,h),Image.Resampling.LANCZOS)
 im.paste(r,(int(x+(w-r.width)/2),int(y+(h-r.height)/2)),r)
rule(40,31,6,80,amber)
label(66,55,'CANYON STATION',59,paper,'DIN Alternate Bold')
label(69,105,'EQUIPMENT   /   BURST RIFLE',14,amber,gap=4)
label(1556,52,'FIELD STUDIES    02',25,paper,anchor='rm')
label(1556,98,'2 MODELS    /    1 ATLAS    /    4096 PX',16,'#b9bcb3',anchor='rm')
for i,p in enumerate(['v','w']):
 y=143+i*720
 rule(0,y,W,720,paper)
 rule(40,y+20,44,27,coal)
 label(62,y+34,'0'+str(i+1),16,paper,anchor='mm')
 label(99,y+31,('vm' if i==0 else 'w')+'-rifle-bullpup',31,coal,'Arial Bold')
 P=pickle.load(open('tmp/'+('uv' if i==0 else 'world')+'.pkl','rb'))
 n=sum(len(d['f']) for d in P)
 label(1557,y+35,('FIRST PERSON' if i==0 else 'WORLD')+'     /     '+f'{n:,} TRIANGLES',16,shade,anchor='rm')
 rule(40,y+64,1520,1,'#9c9e95')
 for xx in [44,800,1556]:rule(xx,y+58,1,13,shade)
 label(44,y+85,'SOFT LIGHT   /   ALL MAPS',13,shade,gap=2)
 for j in range(2):pic(p+str(j),18+j*786,y+77,774,362)
 rule(0,y+440,W,280,putty)
 label(44,y+462,'BASE COLOUR ONLY',13,shade,gap=2)
 for j in range(2):pic(p+str(j+2),18+j*786,y+452,774,266)
y=1583
label(40,y+38,'DETAILS',36,paper,'DIN Alternate Bold')
label(1558,y+38,'REAR SIGHT    /    RECEIVER    /    SHROUD',15,paper,anchor='rm')
pic('macro',40,y+70,752,421,'#757b7a')
pic('nose',808,y+70,752,421,'#757b7a')
y=2080
label(40,y+41,'PLAYER VIEW',36,paper,'DIN Alternate Bold')
label(1558,y+42,'POLICE     /     65° VERTICAL     /     16 × 9     /     30 FPS',15,paper,anchor='rm')
# A short depth of field separates the foreground render from the location plate.
views=[('idle',38,'Idle'),('run',9,'Run'),('fire',7,'Fire   /   Third shot'),('aim-idle',30,'Aim'),('reload',18,'Reload   /   Magazine out'),('reload',44,'Reload   /   Seating'),('reload-empty',66,'Reload empty   /   Charging'),('look',24,'Look')]
back=ImageOps.fit(Image.open('canyon.png').convert('RGB'),(752,423),method=Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(3.6))
back=Image.blend(back,Image.new('RGB',back.size,'#777c80'),.19)
im2=Image.new('RGB',(1600,y+80+4*479+16),coal);im2.paste(im);im=im2;dr=ImageDraw.Draw(im)
for i,(n,j,title) in enumerate(views):
 x=40+i%2*768;yy=y+80+i//2*479
 im.paste(back,(x,yy))
 pic(n+str(j),x,yy,752,423)
 label(x,yy+446,f'{i+1:02}',16,amber)
 label(x+36,yy+446,title,20)
 label(x+750,yy+446,f'F  {j:02}',15,'#a8b1ad',anchor='rm')
im.save('out/sheet.png')
