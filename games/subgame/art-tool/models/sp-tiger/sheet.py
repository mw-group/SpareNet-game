"""Layout the actual unlit Cycles renders on a warm paper snowfield."""
import numpy as np,json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from math import sin,cos,pi
rng=np.random.default_rng(391)
views=json.load(open('tmp/views.json'))
W,H=1600,1550
# painted banks of sunlit snow on a warm cream ground
y,x=np.mgrid[:H,:W].astype('f')
rgb=np.zeros((H,W,3),'f')+[255,239,213]
def glaze(c,a):
 rgb[:]+=np.expand_dims(np.clip(a,0,1),2)*(np.asarray(c)-rgb)
def spot(x0,y0,w,h):
 return np.exp(-(((x-x0)/w)**2+((y-y0)/h)**2))
levels=[579,1010,1434]
for i,level in enumerate(levels):
 wave=(np.sin(x/155+i)*6+np.sin(x/60+i*.7)*3)
 glaze([255,197,168],.56*np.exp(-((y-level+100)/148)**2))
 glaze([251,204,197],.74*np.exp(-((y-level+51-wave)/88)**2))
 glaze([255,246,225],.94*np.exp(-((y-level+42-wave)/44)**2)*np.clip((y-level+65-wave)/8,0,1))
 glaze([194,174,217],.50*np.exp(-((y-level-4-wave)/38)**2))
 glaze([255,244,219],.97*np.exp(-((y-level-80)/50)**2))
glaze([255,203,138],.56*spot(119,35,499,231))
glaze([255,249,227],.69*spot(1100,35,588,402))
glaze([255,228,191],.57*spot(1580,860,211,1547))
out=Image.fromarray(np.clip(rgb+rng.normal(0,1.9,(H,W,1)),0,255).astype('uint8'))
d=ImageDraw.Draw(out,'RGBA')
def words(text,x,y,size,color,anchor='lm',weight=8):
 d.text((x,y),text,font=ImageFont.truetype('Avenir Next.ttc',size,index=weight),anchor=anchor,fill=color)
def flake(x,y,r,color):
 for j in range(6):
  a=pi*j/3-.5*pi;c=cos(a);s=sin(a)
  def point(t,q=0):return x+r*(c*t-q*s),y+r*(s*t+q*c)
  d.line((point(0),point(.96)),fill=color,width=4)
  for k in [-1,1]:d.line((point(.45),point(.72,k*.21)),fill=color,width=4)
  a,b=point(.96);d.ellipse((a-2,b-2,a+2,b+2),fill=color)
def star(x,y,r):
 d.polygon([(x,y-r),(x+1,y-1),(x+r*.67,y),(x+1,y+1),(x,y+r),(x-1,y+1),(x-r*.67,y),(x-1,y-1)],fill=(255,255,251,243))
for i in range(460):
 a,b=rng.integers(0,W),rng.integers(55,H)
 r=rng.uniform(.5,3.5)
 if i%13==0:star(a,b,r*2+5)
 else:d.ellipse((a-r,b-r,a+r,b+r),fill=(255,253,239,int(rng.uniform(92,225))))
ink='#104759';red='#CF4735';aub='#705267'
flake(60,54,24,red)
words('Snowball Fight',103,54,44,ink)
words('S A T S U M A    /    T I G E R',1553,41,23,ink,'rm')
words('21 ACTIONS     •     30 FPS     •     UNLIT',1553,75,16,aub,'rm',0)
for i,l in enumerate(levels[:2]):
 d.line((53,l+73,1547,l+73),fill=(187,107,82,69),width=1)
for i,(a,fr,sz,z0,z1) in enumerate(views):
 cx=[210,604,996,1383][i%4];level=levels[i//4]
 im=Image.open('tmp/view%02d.png'%i).convert('RGBA')
 im=im.crop(im.getbbox());w,h=im.size
 scale=min(372/w, (461 if i<4 else 319)/h)
 w,h=round(w*scale),round(h*scale)
 im=im.resize((w,h),Image.Resampling.LANCZOS)
 x0=cx-w//2;y0=level-h-(19 if i==6 else 0)
 # two scales of soft grounding shadow, centered under the area in contact
 mask=np.asarray(im)[:,:,3]
 center=int(np.where(mask[-max(h//10,1):]>128)[1].mean()+x0)
 dust=Image.new('RGBA',out.size)
 db=ImageDraw.Draw(dust)
 for r,t,opacity,blur in [(w*.51,15,48,11),(w*.30,9,77,6),(w*.21,5,94,3)]:
  if i==6:opacity=int(opacity*.4);blur=9;t*=1.3
  db.ellipse((center-r,level-1-t,center+r,level-1+t),fill=(109,64,108,opacity))
  box=(center-270,level-60,center+270,level+60)
  shadow=dust.crop(box).filter(ImageFilter.GaussianBlur(blur))
  out.paste(shadow,box[:2],shadow)
  db.rectangle(box,fill=(0,0,0,0))
 out.paste(im,(x0,y0),im)
 if i<4:
  words(['FRONT','SIDE','BACK','THREE QUARTERS'][i],cx,level+36,18,aub,'mm')
 else:
  words(a,cx,level+32,26,ink,'mm')
  words('F %02d'%fr,cx,level+57,15,red,'mm',0)
out.save('out/sheet.png')
