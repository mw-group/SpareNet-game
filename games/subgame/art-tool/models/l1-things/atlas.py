"""Source swatches, trim layout in pixels, and analytic light bake.
All material coordinates use (0,0) at top left, including the layout below."""
import bpy, numpy as np
from pathlib import Path
C='concept'; J='joiner'; F='foundry'; T='tailor'
# destination x y w h, source, sample window x0 y0 x1 y1, lighting
tiles={
 'mark':((0,0,200,224),J,(2,1,416,417),'panel'),
 'crate':((200,0,184,224),J,(420,1,834,417),'panel'),
 'wheel':((384,0,224,224),J,(837,1,1253,417),'wheel'),
 'stone':((608,0,208,224),J,(1,837,417,1253),'stone'),
 'roof':((816,0,208,224),J,(419,837,836,1252),'roof'),
 'oak':((0,224,208,176),J,(2,420,416,834),'oak'),
 'beam':((208,224,256,176),J,(421,421,834,834),'beam'),
 'blue':((464,224,208,176),J,(838,419,1252,834),'panel'),
 'parcel':((672,224,160,176),J,(838,838,1252,1252),'panel'),
 'seal':((832,224,128,128),F,(2,420,416,834),''),
 'cord':((832,352,192,48),T,(650,963,1251,1097),''),
 'paper':((960,224,64,128),T,(660,642,818,743),'paper'),
 'wing':((0,400,288,204),T,(1,2,626,626),'cloth'),
 'sun':((288,400,176,204),T,(629,2,1253,625),'cloth'),
 'badge':((464,400,200,204),T,(1,629,626,1252),'cloth'),
 'face':((664,400,152,204),F,(2,838,416,1253),'face'),
 'sack':((816,400,208,204),F,(419,837,835,1253),'sack'),
 'bell':((0,604,336,184),F,(421,1,834,415),'bell'),
 'gold':((336,604,192,184),F,(2,3,416,413),'metal'),
 'iron':((528,604,112,184),F,(420,420,834,834),'metal'),
 'hay':((640,604,124,184),F,(838,838,1252,1252),'straw'),
 'mail':((764,604,152,96),T,(629,628,1251,958),''),
 'rope':((764,700,152,46),T,(631,1102,1249,1252),''),
 'glow':((764,746,152,42),T,(700,19,1193,560),'lit'),
 'band':((916,604,108,56),F,(838,131,1252,257),''),
 'fleur':((916,660,108,54),F,(838,269,1252,404),''),
 'shadow':((916,714,108,74),J,(1053,77,1080,121),'shade'),
 'front':((0,788,188,236),C,(157,257,455,702),'front'),
 'enamel':((188,788,190,236),C,(1115,258,1405,698),'back'),
 'dome':((378,788,180,108),C,(154,100,458,225),'dome'),
 'boot':((378,896,180,72),C,(147,770,460,877),''),
 'rim':((378,968,180,56),C,(144,168,462,220),''),
 'far':((558,788,152,236),C,(152,24,460,977),'far'),
 'trim':((710,788,188,80),C,(181,267,430,330),''),
 'honey':((710,868,188,156),J,(60,52,267,105),'beam'),
 'rock':((898,788,126,122),J,(11,863,131,965),'rock'),
 'bronze':((898,910,126,114),F,(421,293,832,411),'metal')
}
def uv(name,u,v):
 x,y,w,h=tiles[name][0]
 return ((x+5+u*(w-10))/1024,1-(y+5+v*(h-10))/1024)
def srgb(a):return np.where(a>.0031308,1.055*np.maximum(a,0)**(1/2.4)-.055,12.92*a)
def linear(a):return np.where(a>.04045,((np.maximum(a,0)+.055)/1.055)**2.4,a/12.92)
def pixels(im):
 w,h=im.size
 a=np.empty((h,w,4),np.float32);im.pixels.foreach_get(a.ravel())
 return srgb(a[::-1,:,:3]) if im.is_float else a[::-1,:,:3]
def img(a,name):
 h,w=a.shape[:2]; im=bpy.data.images.new(name,w,h,alpha=False,float_buffer=True)
 rgba=np.ones((h,w,4),np.float32);rgba[:,:,:3]=linear(a[::-1,:,:3])
 im.pixels.foreach_set(rgba.ravel());im.update()
 return im
def load(path):return bpy.data.images.load(str(Path(path).resolve()))
def save(im,path):
 s=bpy.context.scene;s.view_settings.view_transform='Standard'
 s.render.image_settings.file_format='JPEG' if path.endswith('jpg') else 'PNG'
 s.render.image_settings.quality=98;s.render.image_settings.color_mode='RGB'
 im.save_render(str(Path(path).resolve()),scene=s)
def sample(src,x,y):
 x=np.clip(x,0,src.shape[1]-1.01);y=np.clip(y,0,src.shape[0]-1.01)
 i=x.astype(int);j=y.astype(int);du=(x-i)[...,None];dv=(y-j)[...,None]
 return ((1-du)*src[j,i]+du*src[j,i+1])*(1-dv)+((1-du)*src[j+1,i]+du*src[j+1,i+1])*dv
def bake():
 sources={k:pixels(load(k+'.png')) for k in [J,F,T,C]}
 out=np.zeros((1024,1024,3),np.float32)
 # Average four jitter-free samples per texel, extruding the edges into gutters.
 for name,((X,Y,W,H),sheet,(x0,y0,x1,y1),mode) in tiles.items():
  v,u=np.mgrid[:H-10,:W-10]
  a=0
  for du,dv in ((.25,.25),(.75,.25),(.25,.75),(.75,.75)):
   s=(u+du)/(W-10);t=(v+dv)/(H-10)
   x=x0+s*(x1-x0);y=y0+t*(y1-y0)
   # Inverse cylindrical projection on the postbox. Narrowing on the cap
   # keeps every lookup inside the painted dome.
   if mode in ('front','back','dome'):
    x=(x0+x1)/2+(x1-x0)*.5*np.sin((s-.5)*np.pi)
    if mode=='dome': x=306+(x-306)*np.interp(t,[0,.08,.25,.45,.64,1],[.18,.46,.75,.94,1,1])
   if name=='boot': x=304+(x-304)*np.interp(t,[0,.36,.75,1],[.98,1,1.17,1.19])
   if name=='trim': x=305+(x-305)*(.7+.29*np.sin(t*1.8));y=269+44*t+(s-.5)**2*79
   if mode=='far':
    f=abs(s-.5)<.25
    phi=(s-.5)*2*np.pi
    y=np.interp(t,[0,.074,.092,.129,.216,.267,.291,.331,.355,.394,.543,.654,.694,.717,.795,.86,1],[46,89,101,133,190,229,257,268,315,360,487,685,724,771,873,969,969])
    rad=np.interp(y,[20,55,90,115,168,212,252,721,780,842,882,970],[13,41,26,102,164,182,150,152,155,191,203,211])
    x=np.where(f,306,1260)+np.where(t<.128,rad*.56,rad*.93)*np.sin(phi)
    x=np.where((t>.30)&(t<.696),np.where(f,306,1260)+np.sin(phi)*(rad*.94+26*np.cos(phi)**2),x)
    y=np.minimum(970,y)
   a=a+sample(sources[sheet],x,y)*.25
  u=(u+.5)/(W-10);v=(v+.5)/(H-10)
  g=lambda d,w:np.exp(-(d/w)**2)
  edges=lambda q,w:g(q,w)+g(1-q,w)
  m=np.ones_like(u)
  if mode=='panel':m=1.035-.1*u-.15*v-.09*edges(u,.08)-.09*edges(v,.08)
  if mode=='wheel':m=1.04-.23*v-.05*u
  if mode=='stone':m=.97-.22*g(v,.08)-.37*g(v-1,.22)-.095*np.cos(2*np.pi*u)
  if mode=='rock':m=1.16-.30*u-.25*v-.18*edges(v,.09)
  if mode=='roof':m=1.02-.29*g(v,.12)-.10*v-.09*edges(u,.24)
  if mode=='oak':m=1.05-.29*g(v,.19)-.16*v-.19*edges(u,.12)
  if mode=='beam':
   m=.86+.39*g(v-.13,.17)-.38*v-.23*edges(u,.085)-.23*edges(v,.034)
   a=a*[1.13,1.13,1.12]
  if mode=='cloth':m=1.06-.14*v-.16*edges(v,.135)-.08*edges(u,.15)
  if mode=='face':m=1.105-.23*u-.41*g(v,.2)-.23*edges(u,.16)-.28*g(v-1,.18)
  if mode in ('sack','straw'):m=1.10-.21*u-.17*edges(u,.12)-.32*edges(v,.13)-.08*v
  if mode=='bell':m=1.16-.23*g(v,.08)-.17*v-.09*u
  if mode=='metal':m=1.10-.16*g(v,.095)-.41*v**3+.12*g(v-.17,.075)
  if mode=='front' or mode=='back':m=1.05-.17*g(v,.04)-.13*g(v-1,.05)-.03*v
  if mode=='shade':
   a=np.array([.066,.045,.087])+(a-.15)*.047+np.array([.129,.070,.015])*v[...,None]
   a+=np.array([.0,.09,.104])*g(v-.61,.24)[...,None]
  if mode=='paper':m=1.09-.42*v
  if mode=='lit':
   amber=g(u-.47,.468)*g(v-.51,.519)
   a=a*[.32,.17,.12]+np.array([.62,.26,.025])+np.array([.54,.68,.64])*amber[...,None]
  a=a*m[...,None]
  out[Y:Y+H,X:X+W]=np.pad(np.clip(a,0,1),((5,5),(5,5),(0,0)),mode='edge')
 save(img(out,'paint'),'atlas.jpg')
