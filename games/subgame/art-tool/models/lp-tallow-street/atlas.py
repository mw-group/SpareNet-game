"""Pack and shade the four painted texture sources. All dimensions in texels, from upper left."""
from PIL import Image
import numpy as np,json
from math import *
S={k:Image.open('source/'+k+'.png').convert('RGB') for k in ('cloth','mason','boards','guild')}
sheet=np.zeros((1024,1024,3),'uint8')
tiles={}
def mix(a,b,t):
 return a+(b-a)*np.expand_dims(t,-1)
def crop(s,rect,w,h):
 return np.array(S[s].crop(rect).resize((w,h),Image.Resampling.LANCZOS),float)
def lit(pic,light):
 return pic*light[...,None]
def tone(pic,sat=1,val=1):
 grey=pic@np.array([.28,.52,.2])
 return (grey[...,None]*(1-sat)+pic*sat)*val
def item(key,x,y,width,height,s,r,effect=lambda a:a,sat=1,val=1):
 global u,v,X,Y,W,H
 W,H=width-12,height-12
 u,v=np.meshgrid(np.linspace(0,1,W),np.linspace(0,1,H))
 pic=crop(s,r,W,H) if s else np.zeros((H,W,3))
 pic=effect(tone(pic,sat,val))
 if key in ('turned','cast','bark','sack'):
  side=.5*(pic[:,:1,:]+pic[:,-1:,:])
  if key=='sack':
   # Crossfade the linen texture through the seam with a second, offset sample.
   side=np.roll(pic,W//2,axis=1)
  pic=mix(pic,side,np.exp(-(np.minimum(u,1-u)/(.08 if key=='sack' else .033))**2))
 if key=='turned':
  # Soot in the recesses, brass bounce at the feet.
  ring=np.interp(v,[0,.083,.145,.235,.275,.33,.36,.47,.54,.65,.75,.805,.88,.98,1],[.38,.78,1.21,.61,.69,.96,.88,1.1,.81,.56,.79,.51,.91,.85,.58])
  pic=lit(pic,ring)
 if key=='cast':
  pic=lit(pic,.67+.31*np.sin(v*24)**2+.2*(1-v))
 if key=='bark':
  lower=pic[(np.clip((v-.406)/.594,0,1)*(H-1)).astype(int),np.arange(W)]
  upper=crop('cloth',(2,3,625,245),W,H)
  upper=upper[(np.clip(v*1.94,0,1)*(H-1)).astype(int),np.arange(W)]
  upper=mix(upper,np.roll(upper,W//3,axis=1),np.exp(-((u-.48)/.21)**4))
  pic=lit(mix(upper,lower,np.clip((v-.356)*9.4,0,1)),.66+.35*np.sin(pi*u))
  pic+=np.array([5,5,8])
 tiles[key]=(x+6.5,y+6.5,W-1,H-1)
 sheet[y:y+height,x:x+width]=np.pad(pic.clip(0,255).astype('uint8'),((6,6),(6,6),(0,0)),mode='edge')
def glow(x,y,a,b):
 return np.exp(-((u-x)/a)**2-((v-y)/b)**2)
def smear(pic,base,peaks,mask=1):
 # Cooled wax has a round meniscus, a thin cast shadow, and a narrow reflection.
 z=base+.006*np.sin(21*u)+.005*np.sin(60*u)
 for x,w,h in peaks:z+=h*np.exp(-abs((u-x)/w)**3.5)+h*.24*np.exp(-abs((u-x)/(2*w))**1.25)
 m=(z-v)
 for x,w,h in peaks:
  disk=np.hypot((u-x)*1.55,(v-h*1.16-base)*.85)
  m=np.maximum(m,w*1.48-disk)
 def blur(a,n):
  for _ in range(n):
   a=(a+np.roll(a,1,0)+np.roll(a,-1,0)+np.roll(a,1,1)+np.roll(a,-1,1))*.2
  return a
 edge=blur((m>0).astype(float),2 if W<100 else 9)
 shadow=blur(np.roll(np.roll(edge,2 if W<100 else 4,0),1,1),3 if W<100 else 8)
 pic=lit(pic,1-.61*shadow)
 gx,gy=np.gradient(edge)
 bevel=np.clip(.60+gx*1.35+gy*.72+.08*np.sin(42*u)+.04*np.cos(109*u)+.12*np.cos(v*32)-v*.54,0,1)
 wax=mix(np.array([141.,57,20]),np.array([255.,192,74]),bevel*1.2)
 wax+=np.maximum(bevel-.79,0)[...,None]*[180,360,610]
 wax+=np.maximum(0,np.sin(97*u+np.cos(v*7))**35)[...,None]*[24,43,51]
 return mix(pic,wax,np.clip(1.95*edge-.39,0,1)*mask)
def board(a):return lit(a,1.01+.062*np.cos(u*pi)-v**3*.29)
item('crate',0,0,368,262,'boards',(2,1,766,510),board,.74,.91)
def cask(a):
 # Low-frequency cylindrical shading across the whole half-turn.
 mask=(u-.5)*2
 a=lit(a,.69+.39*np.cos(mask*1.48)-.12*mask-.31*v**3)
 return a+[9,9,14]
item('cask',0,262,368,222,'boards',(768,0,1536,511),cask,.72,.95)
item('wagon',0,484,368,162,'boards',(1,513,766,1023),board,.78,.99)
def desktop(a):
 x,y=(u-.5)*1.58,(.5-v)*1.05
 b=lit(a,.80+.17*glow(.3,.5,.45,.58)-.11*u)
 b+=glow(.234,.45,.26,.31)[...,None]*[51,36,12]
 rr=np.hypot(x+.42,y-.05)
 b=lit(b,1-.56*np.exp(-((rr/.155)**4)))
 # book stack and seal
 dx,dy=x-.37,y+.11
 xx,yy=dx*.97+dy*.243,dy*.97-dx*.243
 d=np.hypot(np.maximum(0,abs(xx)-.18),np.maximum(0,abs(yy)-.127))
 b=lit(b,1-.68*np.exp(-(d/.037)**1.38))
 xx=(x+.019)*.96-(y+.154)*.28
 yy=(y+.154)*.96+(x+.019)*.28
 d=np.hypot(np.maximum(0,abs(xx)-.12),np.maximum(0,abs(yy)-.15))
 b=lit(b,1-.68*np.exp(-(d/.015)**1.38))
 paper=crop('guild',(771,514,1534,1024),68,68)
 b[d==0]=paper[np.clip((33-yy[d==0]*215).astype(int),0,67),np.clip((33+xx[d==0]*271).astype(int),0,67)]
 return b
item('desk',0,646,368,246,'boards',(769,514,1535,1024),desktop,.72,.98)
item('seat',0,892,368,132,'boards',(769,514,1535,826),lambda a:lit(a,1-.28*(1-v)**3-.17*np.exp(-((abs(u-.5)-.40)/.036)**2)),.74,.97)
# cloth and bark
item('bark',368,0,304,324,'cloth',(2,2,625,625),lambda a:lit(a,1.04-.38*v**5)+[5,4,7],.70,1.08)
item('sack',368,324,304,199,'cloth',(628,2,1253,626),lambda a:lit(a,.86+.12*np.cos((u-.35)*4.8)+.1*np.sin(20*u+5*v)*np.exp(-v*4))+[11,8,6],.82,1)
item('quilt',368,523,304,241,'cloth',(2,628,625,1253),lambda a:lit(a+[0,16,22],.72+.35*np.sin(pi*u)**.4),1,1.13)
item('tuft',368,764,156,152,'cloth',(629,629,1252,1253),lambda a:a+[2,6,6],.84,1)
item('glass',524,764,148,152,'mason',(628,596,1253,1253),lambda a:a,1,1.025)
item('carve',368,916,304,62,'guild',(0,1,767,125),lambda a:a,.78,.99)
item('inlay',368,978,304,46,'guild',(770,1,1534,127))
# masonry and trims
def wall(a):
 a=lit(a,.82+.16*(1-u)+.13*np.sin(pi*v)-.28*v**5-.33*(1-v)**10)+[6,4,3]
 return a
item('wall',672,0,352,207,'mason',(1,1,626,594),wall,.77,.99)
def cope(a):return lit(a,.96+.12*np.sin(pi*v))
item('cope',672,207,352,78,'mason',(628,150,1253,300),cope,.82,1.05)
def crown(a):
 # Cooled puddle along the moulding.
 a=smear(a,-.017+glow(.184,0,.127,1)*.54,[(.175,.026,.15)])
 return a
item('ledge',672,285,352,73,'mason',(628,3,1253,150),crown,.81,1.03)
item('water',672,358,188,128,'mason',(0,596,626,1253),lambda a:lit(a,.29+.90*glow(.48,.5,.5,.5)))
item('spill',672,486,188,56,'mason',(628,302,1252,449),lambda a:smear(a,-.03+glow(.184,0,.13,.94)*.45,[(.12,.016,.50),(.184,.02,.825),(.274,.018,.35)]),.77,.97)
def lid(a):
 dx,dy=u-.5,v-.5
 r=np.hypot(dx,dy)
 a=lit(a,np.clip(1.14-.38*r-.32*(r/.5)**8,.5,1))
 # A branded guild seal, burned into both heads.
 logo=crop("guild",(285,6,488,121),W,H)
 f=(np.hypot(dx,dy)<.26)
 i=np.clip(((u-.225)*W/.55).astype(int),0,W-1)
 j=np.clip(((v-.26)*H/.48).astype(int),0,H-1)
 fire=np.clip((logo[j,i,0]-165)*.019,0,1)
 mark=np.clip(f*fire+np.clip(.9-abs(r-.246)*99,0,1)+np.clip(.75-abs(r-.267)*144,0,1),0,1)
 return lit(a,1-.67*mark+.2*np.roll(mark,1,axis=0))
item('lid',860,358,164,184,'boards',(784,518,1523,1019),lid,.71,.91)
for k,y,h,yy,y2,sat,val in [('oak',542,68,128,249,.76,1),('walnut',610,60,254,376,.75,.95),('smoke',670,54,383,509,.7,.8),('iron',724,68,130,250,.88,1.10),('gold',792,66,255,379,.8,1.01)]:
 x=769 if k in ['iron','gold'] else 1
 def relief(a):
  return lit(a,.74+.18*np.sin(pi*u)+.14*np.cos(pi*v)+.11*np.sin(2*pi*u))+[6,5,8]
 item(k,672,y,352,h,'guild',(x,yy,x+765,y2),relief,sat,val)
item('book',672,858,154,105,'guild',(1,514,765,1023))
item('hide',672,963,64,61,'guild',(770,388,1534,1022-517))
def wax(a):
 gradient=.68+.12*np.sin(u*21+v*3)+.07*np.sin(u*52)+.14*np.sin(u*9)-.29*v
 a=mix(np.array([163.,80.,34.]),np.array([255.,222.,145.]),gradient)
 a+=glow(.51,0,.33,.43)[...,None]*[75,63,49]
 return smear(a,.18,[(.15,.036,.17),(.29,.04,.42),(.39,.015,.1),(.63,.032,.58),(.84,.06,.29)])
item('wax',736,963,90,61,None,None,wax)
def turning(a):
 # Metal and turned timber, reflected warm and cool studio gradients for profiles.
 phase=2*pi*(u-.27)
 light=.54+.15*np.cos(phase)+.25*np.cos(2*phase)+.095*np.cos(3*phase)
 a=lit(a,light+.16+v*.09)
 a+=np.maximum(0,np.cos(phase+.36))[:,:,None]**65*[66,50,38]
 a+=np.maximum(0,np.cos(phase-2.64))[:,:,None]**26*[33,34,50]
 return a+[6,5,8]
item('cast',826,858,99,166,'guild',(878,153,1236,227),turning,.84,1.48)
item('turned',925,858,99,166,'guild',(263,272,570,359),lambda a:turning(a[::-1].copy()),.74,1.48)
Image.fromarray(sheet).save('tmp/tallow.jpg',quality=97,subsampling=0)
json.dump(tiles,open('tmp/tiles.json','w'))
