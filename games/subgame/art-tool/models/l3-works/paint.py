"""Build the UV trim library from the three source paintings. Coordinates are pixels from upper left."""
from PIL import Image, ImageDraw
import numpy as np, json
from math import pi
def load(n): return Image.open(n+'.png').convert('RGB')
W,O,G=map(load,('wood','ornament','gear'))
book={}; atlas=np.zeros((1024,1024,3),np.uint8)
def tile(src,w,h):
 if isinstance(src,tuple):
  I,*bounds=src; I=I.crop(tuple(bounds))
 elif isinstance(src,np.ndarray): I=Image.fromarray(np.clip(src,0,255).astype('uint8'))
 else:I=src
 return np.array(I.resize((w,h),Image.Resampling.LANCZOS),float)
def uv(w,h):
 y,x=np.mgrid[:h,:w];return (x+.5)/w,(y+.5)/h
def mix(a,b,t):
 t=np.clip(t,0,1)[...,None]
 return a*(1-t)+b*t
def mult(a,f):return a*f[...,None]
def sat(a,f):
 g=a@[.26,.57,.17]; return mix(np.repeat(g[...,None],3,2),a,np.array(f))
def striphor(a,n): return np.concatenate([a]*n,axis=1)
def blob(x,y,a,b,u,v): return np.exp(-(((x-a)/u)**2+((y-b)/v)**2))
def tint(a,c):return a*np.array(c)
def blendseam(a,axis=1,width=.04):
 b=np.moveaxis(a,axis,0).copy()
 n=max(1,round(len(b)*width))
 t=np.arange(n)[:,None,None]/n
 b[:n]=b[-1:-1-n:-1]=(b[:n]+b[-1:-1-n:-1])*.5
 return np.moveaxis(b,0,axis)
def band(x,a,l):return np.exp(-((x-a)/l)**2)
def put(k,x0,y0,w,h,src,shade=None):
 p=5;w-=2*p;h-=2*p
 a=tile(src,w,h);x,y=uv(w,h)
 if shade:a=shade(a,x,y)
 book[k]=[x0+p+.5,y0+p+.5,w-1,h-1]
 atlas[y0:y0+h+2*p,x0:x0+w+2*p]=np.pad(np.clip(a,0,255).astype('uint8'),((p,p),(p,p),(0,0)),mode='edge')
def enamel(a,x,y):
 # Sun on the flare of the bow. Shadow of the sheer strake and the water.
 a=tint(a,[.94,1.07,1.10]);a=mult(a,1-.2*band(x,0,.08)-.18*band(x,1,.045)-.10*band(y,.32,.055)-.18*y**3)
 w,h=117,77
 b=tile((O,426,448,832,786),w,h)
 m=(b[:,:,0]-b[:,:,1]*.93-8)/41
 a[33:33+h,382:382+w]=mix(a[33:33+h,382:382+w],b,m*.92)
 return a
put('boat',0,0,544,144,(W,8,836,1247,1066),enamel)
def pier(a,x,y):
 a=tint(sat(a,.77),[.98,1,1.06]);a=mult(a,1-.17*band(x,0,.04)-.23*band(x,1,.04)-.14*x+.04*np.sin(x*4+y*8))
 for u in [.116,.89]:
  for v in [.13,.37,.62,.875]:
   xx=u+.014*np.sin(v*28+u); yy=v+.022*np.sin(u*7+v*28)
   a=mult(a,1-.42*blob(x,y,xx,yy,.017,.027))
   a=mix(a,[74,43,34],blob(x,y,xx,yy,.012,.022)*1.9)
   a=mix(a,[234,184,111],blob(x,y,xx-.002,yy-.005,.007,.012)*1.4)
 return a
put('pier',544,0,256,144,(W,3,2,846,231),pier)
put('pier2',800,0,224,144,(W,394,2,1252,231),lambda a,x,y:mult(pier(a,x,y),1-.5*blob(x,y,.047,.49,.13,.28)-.45*blob(x,y,.96,.5,.14,.3)))
put('kelp',0,144,512,128,(W,3,1067,1251,1254),lambda a,x,y:mult(a,1.14-.32*y*y))
def wear(a,x,y):
 b=tile((W,8,1069,1241,1254),*x.shape[::-1]);return mult(mix(a,b,.02+np.clip((y-.31-.06*np.sin(x*25))*1.48,0,1)),1.04-.22*y)
put('wash',512,144,344,128,(W,5,628,1248,834),wear)
def faded(a,x,y):
 b=tile((W,7,629,1250,834),*x.shape[::-1])
 return mult(mix(sat(a,.84),b,.08+.16*y+.1*np.sin(x*57+y*8)**8),.99-.4*y**4-.28*abs(2*x-1)**8)
put('horn',856,144,168,128,(O,420,421,835,802),faded)
def beam(a,x,y):
 a=sat(a,.73)
 return blendseam(mult(a, .81+.25*np.sin(y*6.28-.72)+.075*band(y,.31,.09)),0)
def rotate(rect):
 i,*coords=rect;return i.crop(coords).transpose(Image.Transpose.ROTATE_90)
put('beam',0,272,496,128,rotate((G,6,934,414,1254)),beam)
def interior(a,x,y):
 # Aft faces of the timbers sit in a broad pool of warm shadow.
 b=tile(rotate((W,87,284,289,372)),*x.shape[::-1])
 for u in [.056,.49,.915]:
  a=mult(a,1-.35*band(x,u+.015,.052))
  a=mix(a,b*[.81,.72,.66],np.clip((.026-abs(x-u-.013*y))*176,0,1))
 return mult(tint(sat(a,.76),[1.07,1.18,1.23]),.98-.35*band(y,0,.17)-.32*y**4-.24*(abs(x*2-1))**7)
put('inside',496,272,272,128,(W,4,418,1251,627),interior)
put('coil',768,272,128,128,(O,435,13,821,401))
put('cap',896,272,128,128,(O,426,808,829,1209),lambda a,x,y:sat(a,.79))
def landing(a,x,y):
 # warped net with broad soft shade between folds
 n=tile((O,0,0,418,418),135,139)
 a=tile(np.tile(n,(2,3,1)),*x.shape[::-1]);a=sat(a,.75)
 a=mult(tint(a,[.88,1.03,1.13]),.88-.14*np.cos(x*9*pi+.9*np.sin(y*5))-.15*band(y,0,.15)-.24*y**5)
 a[:,0:6]=tile(rotate((O,838,85,1252,156)),6,len(y))
 a[:,-6:]=a[:,0:6]
 a[-9:]=tile(striphor(tile((O,838,85,1252,156),70,10),6),a.shape[1],9)
 a[:9]=a[-9:]
 return a
put('net',0,400,368,176,(O,0,0,418,418),landing)
put('slats',368,400,192,176,(G,447,4,805,414),lambda a,x,y:mult(a,.68+.39*np.sin(y*pi)-.20*abs(2*x-1)**5))
put('funnel',560,400,128,128,(G,0,0,418,418),lambda a,x,y:mult(a, .96-.25*y))
put('scales',688,400,128,128,(O,889,812,1193,1148),lambda a,x,y:mult(a,1.08-.26*y))
def floatpaint(a,x,y):
 return blendseam(mult(a,.89+.18*np.sin(2*pi*x-.05)+.13*band(y,.21,.2)-.44*y**3))
put('buoy',816,400,208,176,(O,844,421,1164,714),floatpaint)
ropeline=(O,840,82,1251,156)
put('rope',560,528,256,48,striphor(tile(ropeline,168,32),2),lambda a,x,y:mult(a,.92-.35*abs(2*y-1)**3))
def lightpost(a,x,y):return blendseam(mult(a,.87+.18*np.sin(x*2*pi-.62)-.09*y))
def algae(a,x,y):
 a=mix(a,a*[.41,.7,.68]+[3,12,14],np.clip((y-.27)*2.7,0,1))
 return lightpost(a,x,y)
put('tide',0,576,128,208,(O,3,808,415,1250),algae)
put('weed',128,576,128,208,(G,837,790,1252,1253),lambda a,x,y:lightpost(tint(a,[.68,.86,.79])+[0,6,12],x,y))
put('wrap',256,576,128,208,(G,0,790,418,1253),lambda a,x,y:lightpost(mult(a,1-.32*y**4),x,y))
put('gauge',384,576,112,208,(G,420,790,835,1254),lambda a,x,y:mult(a,1-.34*abs(2*y-1)**5-.23*abs(2*x-1)**3))
put('wave',496,576,144,104,(O,1,422,323,803),lambda a,x,y:mult(a,1-.18*y))
put('stone',496,680,144,104,(G,837,3,1254,416),lambda a,x,y:mult(tint(sat(a,.7),[.81,.94,1.07]),.96-.32*y))
put('rail',640,576,384,64,(W,5,231,1249,416),lambda a,x,y:sat(a,.86))
put('grey',640,640,384,64,(W,4,119,1249,174),lambda a,x,y:mult(tint(sat(a,.64),[.9,.91,1.02]),1.18-.45*y))
def floor(a,x,y):
 return mult(tint(a,[.85,.73,.71]),.99-.36*abs(2*y-1)**4-.28*abs(2*x-1)**5-.44*band(x,.265,.064)-.45*band(x,.59,.076)-.4*blob(x,y,.755,.51,.067,.42))
put('floor',640,704,384,80,(W,7,4,1246,230),floor)
put('lash',0,784,224,80,(O,837,8,1253,238),lambda a,x,y:lightpost(a,x,y))
put('glass',224,784,96,112,(G,451,419,812,780),lambda a,x,y:mult(a,1.11-.23*y))
put('cork',320,784,96,112,(G,866,420,1221,785))
put('rust',416,784,160,112,(G,2,422,416,783),lambda a,x,y:lightpost(sat(a,.76),x,y))
def metal(a,x,y):
 g=(a[:,:,0]+a[:,:,1])*.0025
 f=.79+.26*np.sin(2*pi*x-.51)+.16*band(x,.25,.062)+.26*band(y,.23,.1)-.46*y**3
 a=mult(a*[1,.93,.81],f)+(f**5)[...,None]*[8,10,12]
 return blendseam(a*.88+[32,17,5])
put('gold',576,784,160,112,(O,1007,919,1063,989),metal)
put('red',736,784,144,112,(O,1001,425,1104,485),lambda a,x,y:lightpost(mult(a,1.11-.23*y**2),x,y))
put('milk',880,784,144,112,(O,999,517,1085,598),lambda a,x,y:lightpost(a,x,y))
put('trim',0,864,224,32,(O,7,419,413,462))
put('dark',0,896,384,128,(W,9,418,1251,626),lambda a,x,y:mult(tint(sat(a,.56),[.83,.85,1.0]),.93-.29*y))
def bundle(a,x,y):
 a=tile(np.tile(a,(3,2,1)),*x.shape[::-1])
 return mult(tint(sat(a,.71),[.96,1.02,1.21]),.9+.21*np.cos(y*2*pi-.17)-.13*abs(2*x-1)**5-.2*(band(x,.22,.03)+band(x,.8,.03)))
put('bundle',384,896,208,128,(O,0,0,418,418),bundle)
put('brine',592,896,208,128,rotate((G,837,791,1252,1251)),lambda a,x,y:beam(a*[.55,.82,.73]+[0,11,15],x,y))
put('farDeck',800,896,104,64,np.tile(tile((W,3,2,846,231),92,22),(3,1,1)),pier)
def pilings(a,x,y):
 b=tile((G,838,793,1250,1244),*x.shape[::-1])
 return mix(a,b*[.66,.82,.78]+[0,9,11],(y-.124)*9)
put('farPole',904,896,40,128,(O,3,808,415,1250),pilings)
put('farRib',944,896,40,128,(G,2,916,415,1254),lambda a,x,y:algae(a,x,y**1.85))
put('farWet',984,896,40,128,(W,5,1067,1249,1252),lambda a,x,y:mult(tint(a,[.74,.83,.74]),.9+.08*np.sin(x*19.2)))
put('farHorn',800,960,104,64,(O,420,421,835,802),faded)
Image.fromarray(atlas).save('tmp/coast.jpg',quality=97,subsampling=0,optimize=True)
Image.open('tmp/coast.jpg').resize((512,512),Image.Resampling.LANCZOS).save('tmp/mip.png')
json.dump(book,open('tmp/map.json','w'))
