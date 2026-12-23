"""Typeset the Workbench turnarounds at 1600 pixels. No colour grading of the renders."""
from pathlib import Path
import json
from PIL import Image,ImageFont,ImageDraw,ImageFilter
info=json.loads(Path('tmp/info.json').read_text())
ink='#372d38';rose='#8a3641';gold='#a27048';muted='#735554';rule='#dbc1a5'
W=1600;H=3480
paper=Image.new('RGB',(W,H),'#fff6e6')
draw=ImageDraw.Draw(paper)
def text(x,y,txt,size=24,col=ink,anchor='la',stroke=0):
 draw.text((x,y),txt,font=ImageFont.load_default(size),fill=col,anchor=anchor,stroke_width=stroke,stroke_fill=col)
def line(x,y,X,Y,color=rule,w=1):
 draw.line((x,y,X,Y),fill=color,width=w)
def place(name,side,x,y,w,h,scale=1):
 obj=Image.open('tmp/s-'+name+'-'+str(side)+'.png').convert('RGBA')
 obj=obj.crop(obj.getbbox())
 obj.thumbnail((int(w*scale),int(h*scale)),Image.Resampling.LANCZOS)
 X=x+(w-obj.width)//2;Y=y+(h-obj.height)//2
 if name not in ('gallery','hand'):
  blur=Image.new('L',(w+120,110))
  weight=.71 if name in ['pillar','stairs'] else .92
  d=ImageDraw.Draw(blur)
  for power,add in [(29,8),(38,0)]:
   R=int(obj.width*weight*.5)
   c=60+w*.5
   d.ellipse((c-R-add,48-add,c+R+add,58+add),power)
  blur=blur.filter(ImageFilter.GaussianBlur(10 if w>400 else 8))
  paper.paste((94,40,37),(x-60,Y+obj.height-65,x+w+60,Y+obj.height+45),blur)
 paper.paste(obj,(X,Y),obj)
def label(idx,name,x,y,X):
 text(x,y+3,'%02d'%idx,19,gold,stroke=0)
 text(x+42,y,'m5-'+name,26,rose if name.endswith('far') else ink,stroke=0)
 text(X,y+6,f"{info[name][0]:,} tris",17,muted,anchor='ra')
def cell(idx,name,x,w,top,bottom,scale=1.):
 label(idx,name,x,top+18,x+w)
 for i in range(2):
  place(name,i,x+i*(w//2)+6,top+72,w//2-12,bottom-top-110,scale)
def rule_y(y):
 line(48,y,1552,y)
def between(x,top,bottom):
 line(x,top+15,x,bottom-23)
text(48,30,'LAND  V     /     HEART OF THE BRAMBLES',18,rose,stroke=0)
text(46,61,'The Great Post Office',52,ink,stroke=1)
text(1551,48,'THE RUINED HALL',17,rose,anchor='ra')
text(1551,85,'Unlit    /    16 meshes    /    one 1024 x 1024 atlas',21,muted,anchor='ra')
line(48,144,1552,144,gold,2)
cell(1,'front',48,1170,144,729)
between(1240,144,729)
label(2,'front-far',1266,163,1552)
for i in range(2):place('front-far',i,1268,222+i*246,284,225)
y=729
for num,(name,rh) in enumerate([('wall-high',432),('wall-long',356),('wall-end',398),('arch',419)]):
 rule_y(y);between(945,y,y+rh)
 cell(num*2+3,name,50,871,y,y+rh)
 cell(num*2+4,name+'-far',973,578,y,y+rh,.94)
 y+=rh
for num,(left,right,rh) in enumerate([('wall-low','floor',313),('stairs','gallery',372),('pillar','hand',335)]):
 rule_y(y);between(800,y,y+rh)
 cell(11+num*2,left,48,724,y,y+rh)
 cell(12+num*2,right,828,724,y,y+rh)
 y+=rh
line(48,y,1552,y,gold,2)
text(48,y+22,'THE GREAT POST OFFICE',16,rose)
text(1552,y+20,'Front and reverse views     /     Individual scales',18,muted,anchor='ra')
paper.crop((0,0,W,y+65)).save('out/sheet.png')
