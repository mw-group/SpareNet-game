from PIL import Image, ImageDraw, ImageFont, ImageOps
import os,numpy as np
from pathlib import Path
dark='#1c2223';ivory='#e2dfd6';text='#dcdad0';amber='#e6a354';faded='#9ca7a5';ink='#485152'
def F(n,b=0):return ImageFont.truetype(['Helvetica.ttc','Arial Bold.ttf','Menlo.ttc','DIN Alternate Bold.ttf'][b],n)
def rect(x,y,w,h,c):d.rectangle((x,y,x+w-1,y+h-1),fill=c)
def line(x,y,t,n,c=text,b=0,right=False):
 d.text((x,y),t,fill=c,font=F(n,b),anchor='rm' if right else 'lm')
def shot(s):return Image.open('tmp/'+s+'.png').convert('RGBA')
def paste(im,x,y):sheet.paste(im,(int(x),int(y)),im)
def put(name,x,y,w,h):
 im=shot(name)
 img=im.crop(im.getbbox());img.thumbnail((w,h),Image.Resampling.LANCZOS)
 paste(img,x+(w-img.width)//2,y+(h-img.height)//2)
Y=145;row=818;hero=593
game=Y+row*2+hero
sheet=Image.new('RGB',(1600,game+100+4*489+6),dark);d=ImageDraw.Draw(sheet)
rect(40,29,6,86,amber)
line(68,56,'CANYON STATION',58,text,1)
line(70,107,'E Q U I P M E N T   /   P O L I C E    ·    S C O P E D   R I F L E',15,amber,2)
line(1557,55,'FIELD STUDIES    02',25,text,0,True)
line(1557,105,'2 MODELS   /   1 ATLAS   /   4096 PX',16,faded,2,True)
for index,(k,name,desc) in enumerate([(1,'vm-rifle-scoped','FIRST PERSON    /    30,408 TRIANGLES'),(0,'w-rifle-scoped','WORLD    /    6,480 TRIANGLES')]):
 y=Y+index*row
 rect(0,y,1600,452,ivory);rect(0,y+452,1600,row-452,'#cecec4')
 rect(41,y+21,43,27,dark);line(53,y+34,str(index+1).zfill(2),15,ivory,2)
 line(99,y+33,name,31,dark,1);line(1556,y+36,desc,16,ink,2,True)
 rect(41,y+62,1517,1,'#a3a79d')
 line(43,y+82,'SOFT LIGHT   /   ALL MAPS',14,ink,2)
 line(43,y+474,'BASE COLOR ONLY',14,ink,2)
 for i,z in enumerate('ab'):
  put(f'gun{k}1{z}',29+772*i,y+97,766,337)
  put(f'gun{k}0{z}',42+772*i,y+491,740,304)
y=Y+2*row
line(39,y+38,'DETAIL',33,text,1);line(1558,y+42,'EYEPIECE    /    BRIDGE    /    FORE-END',15,faded,2,True)
# Optic close-up, plus the two axial inspections of the view model.
rect(40,y+75,1194,467,'#858c89');macro=shot('macro').resize((1194,467),Image.Resampling.LANCZOS);paste(macro,40,y+75)
for i,z in enumerate('ab'):
 x=1246+i*161
 rect(x,y+75,151,467,'#b5b7ae')
 put('end1'+z,x+6,y+90,139,437)
 line(x+75,y+563,['FRONT','REAR'][i],14,faded,2,True)
line(40,game+44,'PLAYER VIEW',34,text,1);line(1555,game+46,'POLICE   /   65° VERTICAL   /   16:9   /   30 FPS',16,text,2,True)
bg=Image.open('station.png').convert('RGBA')
labels=['Idle','Run','Fire','Aim','Reload  /  Magazine out','Reload  /  Seating','Reload empty  /  Charging','Look']
for i,label in enumerate(labels):
 x=40+(i%2)*768;y=game+87+(i//2)*489
 fg=shot('shot'+str(i))
 img=Image.alpha_composite(ImageOps.fit(bg,fg.size,Image.Resampling.LANCZOS),fg).resize((752,423),Image.Resampling.LANCZOS)
 paste(img,x,y)
 line(x,y+445,str(i+1).zfill(2),16,amber,2);line(x+37,y+445,label,21,text)
 line(x+750,y+445,'F '+str([32,11,2,18,20,46,67,32][i]).zfill(2),15,faded,2,True)
sheet.save('out/sheet.png')
sheet.thumbnail((900,3000));sheet.save('tmp/small.jpg',quality=92)
