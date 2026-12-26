"""Illustrated inventory. Renders directly from GLB geometry, texels and skin weights."""
from render import *
from validate import finalcheck
from PIL import ImageDraw,ImageFont
from workshop import models
import sys,os
W=1600;TOP=1220;ROW=312;BOTTOM=TOP+75+ROW*6;H=BOTTOM+480
keys=list(models)
names=['Lead cutter','Kindling axe','Morning board','Rope spool','Rust scraper','Folded quilt']
measure=['1.79 m','0.60 m','0.84 m across','0.67 m','0.47 m','0.56 m high']
bg='#ddd8ce';paper='#f0ece4';fg='#262421';muted='#676156'
canvas=Image.new('RGB',(W,H),bg)
d=ImageDraw.Draw(canvas)
def font(size,roman=False,index=None):
 name='Supplemental/Baskerville' if roman else 'Avenir Next'
 if index==None:index=0 if roman else 5
 return ImageFont.truetype('/System/Library/Fonts/'+name+'.ttc',size,index=index)
def title(x,y,value,size,color=fg,anchor='lm',i=0):
 d.text((x,y),value,font=font(size,True,i),fill=color,anchor=anchor)
def label(x,y,value,size,color=fg,anchor='lm',space=2,index=5):
 f=font(size,False,index)
 width=sum(d.textlength(c,font=f)+space for c in value)-space
 if anchor=='mm':x-=width*.5
 if anchor=='rm':x-=width
 for c in value:
  d.text((round(x),y),c,font=f,fill=color,anchor='lm')
  x+=d.textlength(c,font=f)+space
def rule(y,l=40,r=1560,color='#aea89e'):d.line((l,y,r,y),fill=color)
def box(l,t,r,b,c):d.rectangle((l,t,r,b),fill=c)
def shot(key,R=ry(0),scale=None,height=None,width=None,clip=None,time=0,ink=False,ss=3):
 a=project(scene(key,clip,time),R);lo,hi=bounds(a)
 scale=min(scale or 9999,(height or 9999)/(hi-lo)[1],(width or 9999)/(hi-lo)[0])
 return render(a,scale,ss,ink)
def spread():
 # gently mottled warm grey paper, without scene lights
 rng=np.random.default_rng(35)
 v=np.asarray(canvas)[:TOP].astype('f')
 v+=rng.normal(0,1.26,(TOP,W,1))
 canvas.paste(Image.fromarray(v.astype('B')))
 title(42,59,'Six things to hold',61)
 label(1557,48,'FOUNDRY    /    HOUSEHOLD',16,fg,'rm',3,2)
 label(1557,78,'UNLIT     •     FACE AND REVERSE',13,muted,'rm',2)
 rule(112,color='#6d685f')
 # Each pair at its own enlargement
 views=[
  [(100,rz(-12)@ry(90)),(293,rz(-12)@rx(-9)@ry(-65))],
  [(143,rz(-12)@rx(7)@ry(85)),(364,rz(-12)@rx(-10)@ry(-64))],
  [(162,rz(-5)@rx(40)@ry(-18)),(481,rz(4)@rx(-26)@ry(200))],
  [(120,rz(-9)@rx(14)@ry(79)),(337,rz(-9)@rx(-11)@ry(-74))],
  [(102,rz(-14)@rx(-5)@ry(86)),(282,rz(-14)@rx(4)@ry(-60))],
  [(192,rx(7)@ry(-12)@rz(4)),(557,rx(-9)@ry(138)@rz(-4))]]
 cells=[(24,426),(430,925),(925,1582),(24,479),(490,865),(850,1590)]
 for i,(key,pair) in enumerate(zip(keys,views)):
  y=116+545*(i//3)
  l,r=cells[i];cx=(l+r)//2
  for j,(dx,R) in enumerate(pair):
   im=shot(key,R,height=[432,428,412,426,428,398][i],width=[158,204,308,207,179,349][i],ss=4)
   paste(canvas,im,l+dx,y+236)
  title(cx,y+482,names[i],31,fg,'mm')
  label(cx,y+512,'0%d    /    sw-%s    /    %s'%(i+1,key,measure[i]),14,muted,'mm',.85)
 rule(658)
def proofs():
 box(0,TOP,W,TOP+75,'#262522')
 title(41,TOP+39,'In the hand',35,paper)
 label(1556,TOP+38,'SWORD    1.09 m      /      TOOL      /      TRAVELLER    1.80 m',15,paper,'rm',2)
 poses=[
 [('brace',-60,5,0),('brace',-101,6,0),('brace',120,9,0)],
 [('lift',-44,6,0),('ready',-73,8,0),('lift',119,8,1.2)],
 [('push',-67,6,0),('push',-109,13,0),('push',118,19,0)],
 [('lift',-57,5,0),('light1',-21,7,.195),('ready',107,9,0)],
 [('lift',-45,6,0),('ready',-64,12,0),('lift',147,7,1.5)],
 [('ward',-14,4,0),('ward',38,11,0),('ward',-99,7,0)]]
 rot=[ry(90),ry(90),rx(-22),rx(9)@ry(90),ry(90),rx(7)@ry(-7)]
 xedges=[0,534,1067,1600]
 for j,col in enumerate(['#000000','#827f7a',paper]):
  L=xedges[j];R=xedges[j+1]
  box(L,TOP+75,R,BOTTOM,col)
  color=['#aba69a','#eeeae3','#6a665c'][j]
  for i,key in enumerate(keys):
   y=TOP+75+ROW*i;cy=y+ROW*.5
   if i:rule(y,L+25,R-25,['#302e2b','#99968e','#d9d4c9'][j])
   label(L+18,y+26,'0%d'%(i+1),13,color,space=1)
   # all three share the exact same px/m in each comparison
   k,a,b,t=poses[i][j]
   rot0=rx(b)@ry(a)
   hero=project(scene(key,k,t),rot0)
   lo,hi=bounds(hero)
   item=project(scene(key),rot[i]);sz=np.ptp(np.array(bounds(item)),axis=0)
   scale=min(145,283/(hi-lo)[1],428/(sz[0]+(hi-lo)[0]))
   ref=shot('sword',scale=scale,ss=4)
   obj=render(item,scale,ss=4)
   person=render(hero,scale,ss=3)
   extra=(R-L-ref.width-obj.width-person.width-58)/2
   space=min(50,extra)
   x=L+31+ref.width/2
   paste(canvas,ref,x,cy)
   x+=ref.width/2+space+obj.width/2
   paste(canvas,obj,x,cy)
   x+=obj.width/2
   paste(canvas,person,(x+R+8)/2,cy)
   print(key,k,'scale',round(scale),flush=True)
def silhouettes():
 box(0,BOTTOM,W,H,bg)
 rule(BOTTOM,0,W,'#9f998d')
 title(42,BOTTOM+48,'Silhouettes',36)
 label(1550,BOTTOM+46,'ONE SCALE    /    PROFILE',14,muted,'rm')
 for i,(k,x,R) in enumerate(zip(['sword']+keys,[99,305,504,762,1055,1260,1467],[ry(0),ry(90),ry(90),rx(1),ry(90),ry(90),ry(0)])):
  im=shot(k,R,scale=182,ink=True,ss=4)
  paste(canvas,im,x,BOTTOM+403-im.height/2)
  label(x,BOTTOM+441,('Sword' if i==0 else names[i-1]).upper(),14,fg,'mm',1.3)
if __name__=='__main__':
 finalcheck()
 spread()
 canvas.crop((0,0,W,TOP)).save('tmp/menu.png')
 proofs()
 silhouettes()
 canvas.save('out/sheet.png')
 from pathlib import Path
 Path("out/notes.md").write_text(Path("notes.txt").read_text())
 thumb=canvas.resize((800,H//2),Image.Resampling.LANCZOS)
 thumb.save('tmp/small.png')
