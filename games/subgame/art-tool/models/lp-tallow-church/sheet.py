from PIL import Image, ImageDraw, ImageFont,ImageFilter
import numpy as np,sys
from review import read
order=['altar','tomb','bell','pew','stone','great','candle','candles']
from shots import shots
def contact(im,d,pos,name,j,size):
 # Orthographic projection of the feet and of the whole piece onto the floor.
 W,H=im.size
 a,e=np.radians(shots[name][j])
 c,s=np.cos(a),np.sin(a)
 tri=np.vstack([attr['POSITION'][idx] for _,_,attr,idx in d.values()])
 x,y,z=tri.transpose(2,0,1)
 high=y.max()-y.min()
 u=x*c-z*s;v=(x*s+c*z)*np.sin(e)-y*np.cos(e)
 floor=v+(y-y.min())*np.cos(e)
 k=min(size[0]/np.ptp(u),size[1]/np.ptp(v))
 U=(u-u.min())*k+pos[0];V=(floor-v.min())*k+pos[1]
 for height,opacity,blur in [(1.01,86,15),(.052,179,5)]:
  mask=Image.new('L',(W,440))
  draw=ImageDraw.Draw(mask)
  for t in np.where((y.min(axis=1)-y.min())<height*high)[0]:
   draw.polygon([(float(x),float(y)+38) for x,y in zip(U[t],V[t]-pos[1])],fill=opacity)
  mask=mask.filter(ImageFilter.GaussianBlur(blur))
  im.paste('#070d1b',(0,pos[1]-38,W,pos[1]+402),mask)
def sheet():
 W=1600;unit=414;top=102;H=top+4*unit+24
 x=np.linspace(-1,1,W)[None,:];y=np.arange(H)[:,None]
 strength=.34+.66*np.maximum(0,1-x*x)
 grad=np.sin(np.pi*(y-top)/unit)**2
 grad[y<top]=0;grad[y>H-24]=0
 c=np.array([26,33,49])+strength[...,None]*[7,10,13]+(strength**.3*grad)[...,None]*[25,28,32]
 im=Image.fromarray(c.astype('uint8'))
 # Typeset at 2x. The objects themselves are Cycles emission renders.
 overlay=Image.new('RGBA',(W*2,H*2))
 draw=ImageDraw.Draw(overlay)
 gold='#f4be73';milk='#eddfc6';muted='#a3b2c2'
 def label(x,y,s,size,space,color=milk,anchor='left'):
  font=ImageFont.load_default(size*2)
  n=[font.getlength(a)/2+space for a in s]
  if anchor=='right':x-=sum(n)-space
  if anchor=='center':x-=(sum(n)-space)/2
  for advance,ch in zip(n,s):
   draw.text((int(x*2),int(y*2)),ch,font=font,fill=color,anchor='ls')
   x+=advance
 def rule(x,x1,y,fill='#786453'):
  draw.line((x*2,y*2,x1*2,y*2),fill,width=2)
 def diamond(x,y,r):
  draw.polygon([(2*x,2*(y-r)),(2*x+r*1.25,2*y),(2*x,2*(y+r)),(2*x-r*1.25,2*y)],fill=gold)
 label(52,64,'TALLOW',33,10,gold)
 diamond(279,52,9)
 label(310,61,'CANDLEMAKERS’ CHAPEL',20,4.2)
 label(1548,60,'SHARED ATLAS   /   1024 x 1024   /   UNLIT',16,2.3,muted,'right')
 rule(52,1548,94)
 for i,name in enumerate(order):
  ox=(i%2)*800;oy=top+(i//2)*unit
  d=read('out/p-'+name+'.glb')[2]
  tris=sum(len(v[3]) for v in d.values())
  label(ox+50,oy+unit-30,'p-'+name,24,1.1,gold)
  rule(ox+218,ox+587,oy+unit-36,'#515565')
  label(ox+748,oy+unit-30,f'{tris:,} TRIANGLES',15,1.5,muted,'right')
  for j in (0,1):
   p=Image.open('tmp/%s-%d.png'%(name,j)).convert('RGBA')
   p=p.crop(p.getbbox())
   column=name in ('great','stone','candle','candles')
   if column:mw,mh,cx=[(369,316,221),(315,274,586)][j]
   else:mw,mh,cx=[(403,306,232),(296,263,609)][j]
   p.thumbnail((mw,mh),Image.Resampling.LANCZOS)
   cx+=ox
   ypos=oy+175-p.height//2
   if name=='bell':ypos-=4
   left=cx-p.width//2;yend=ypos+p.height
   if name!='bell':contact(im,d,(left,ypos),name,j,p.size)
   im.paste(p,(left,ypos),p)
 im.paste((o:=overlay.resize(im.size,Image.Resampling.LANCZOS)),(0,0),o)
 im.save('out/sheet.png')
if __name__=='__main__':sheet()
