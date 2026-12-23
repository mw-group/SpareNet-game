"""Build padded shared trims and receive LOD projections. Coordinates in texels from top left."""
from PIL import Image,ImageDraw,ImageFilter,ImageEnhance
import numpy as np, json, math
from math import pi
A=Image.new('RGB',(1024,1024),'#523131')
M,C,S=[Image.open(f+'.png').convert('RGB') for f in ['materials','concept','signs']]
coords={}
def crop(img,box,size):
 return np.array(img.crop(box).resize(size,Image.Resampling.LANCZOS),float)
def pixels(rgb):
 return Image.fromarray(np.uint8(np.clip(rgb,0,255)))
def trim(name,x,y,w,h,rgb,pad=5):
 if isinstance(rgb,Image.Image):rgb=np.asarray(rgb.resize((w,h),Image.Resampling.LANCZOS))
 assert rgb.shape==(h,w,3),(name,rgb.shape,h,w)
 A.paste(pixels(np.pad(rgb,((pad,pad),(pad,pad),(0,0)),mode='edge')),(x-pad,y-pad))
 coords[name]=[x,y,w,h]
def xy(w,h):
 y,x=np.mgrid[:h,:w].astype(float)
 return x/(w-1),y/(h-1)
def grade(a,k):
 return a*np.asarray(k)[...,None]
def edge(x,r=.09):return np.exp(-x/r)+np.exp((x-1)/r)
def mix(a,b,t):
 return a+grade(b-a,t)
def change(a,color):
 return grade(np.array(color,float),a.mean(2)/np.mean(a))
def stones(w,h,nx=4,ny=5,seed=32):
 # Hand-placed courses with irregular offset joints, soft grey mortar, sampled painted stone
 rng=np.random.default_rng(seed)
 out=Image.new('RGB',(w,h))
 src=[(231,421,507,494),(122,502,382,584),(43,592,259,660),(134,671,420,746),(253,758,476,832)]
 for j in range(ny):
  n=nx+j%2
  widths=rng.uniform(.78,1.35,n)
  if j%2:widths[[0,-1]]*=.64
  X=np.rint(np.cumsum(np.r_[0,widths])/sum(widths)*w).astype(int)
  for a,b in zip(X,X[1:]):
   top=round(j*h/ny);bot=round((j+1)*h/ny)
   xx,yy=xy(b-a,bot-top)
   u,v=xx-.5,yy-.5
   stone=crop(M,src[rng.integers(len(src))],(b-a,bot-top))
   if rng.random()>.54:stone=stone[:,::-1]
   d=.5-((u*(1+.06*np.sin(yy*5+j)))**6+(v*(1+.055*np.cos(xx*5+a)))**6)**(1/6)
   light=.95-.18*v-.1*u+.14*np.exp(-((d-.078)/.044)**2)*(-u-v+.5)-.32*np.exp(-d.clip(0)/.035)
   stone=grade(stone,light*rng.uniform(.91,1.16))+[1,6,12]
   out.paste(pixels(mix(stone,np.array([81,56,55]),np.clip(.48-d*14,0,1))),(a,top))
 return np.array(out,dtype=float)
x,y=xy(277,189)
wall=crop(M,(651,12,1220,409),(277,189))*[1,.985,1.04]
wall=mix(wall,np.array([108,63,57]),.63*np.exp(-y/.13)+.2*edge(x))
base=stones(277,49,6,2)
wall[-49:]=base
wall=grade(wall,1-.2*np.exp(-abs(y-.745)/.024)-.2*np.exp((y-1)/.064))
trim('plaster',5,5,277,189,wall)
x,y=xy(282,189)
log=crop(M,(46,4,620,414),(282,189))
log=grade(log,(.93+.15*x-.34*np.exp(-y/.17)-.08*edge(x)))+[4,3,6]
trim('log',292,5,282,189,log)
rock=stones(294,189,5,5)
trim('stone',584,5,294,189,rock)
door=crop(C,(128,477,331,674),(131,191))
trim('door',888,5,131,191,door)
g=change(door,[155,122,64])
mask=(door[:,:,0]>door[:,:,1]*1.89)&(door[:,:,1]<96)
amber=np.stack([door[:,:,0]*1.09,door[:,:,0]*.61,door[:,:,1]*.52],axis=2)
trim('honey',888,206,131,191,np.where(mask[...,None],amber,door))
x,y=xy(280,177)
snow=crop(M,(636,843,1246,1249),(280,177))
snow=mix(snow,np.array([255,250,249]),.76)
trim('snow',5,204,280,177,grade(snow,1-.052*y+.016*np.cos(x*5)))
trim('snowblue',295,204,280,177,snow*[.89,.92,1.00]+[4,4,6])
for i,(t,b) in enumerate([(838,925),(930,1012),(1018,1095),(1104,1176)]):
 x,y=xy(293,39)
 a=crop(M,(70,t,621,b),(293,39))
 a=grade(a,1-.21*y+.1*np.exp(-((y-.1)/.05)**2)-.15*edge(x,.045))
 trim(['wood','carve','dark','edge'][i],585,204+49*i,293,39,a*[1.06,.96,.73,1.23][i]+[1,2,4])
for i,box in enumerate([(359,503,557,618),(157,255,335,345),(389,255,563,345)]):
 a=crop(C,box,(166,103))
 x,y=xy(166,103)
 if not i:
  # fill small reveal at shutter corners
  a[:7,:37]=a[8,:37];a[:7,-41:]=a[8,-41:]
  a[-6:,:37]=a[-10,:37];a[-6:,-41:]=a[-10,-41:]
 trim(['pine','berry','gold'][i],5+176*i,391,166,103,grade(a,1-.13*edge(x)-.14*edge(y)))
trim('rail',533,399,206,77,C.crop((107,361,337,438)))
trim('shingle',749,407,169,104,M.crop((630,424,1243,750)))
trim('stack',928,407,91,146,stones(91,146,2,4))
trim('sun',5,504,284,112,C.crop((169,80,555,230)))
trim('bread',299,504,202,112,S.crop((631,4,1249,414)))
trim('horn',511,504,121,121,S.crop((104,3,520,413)))
trim('letter',642,521,120,78,S.crop((0,422,627,832)))
trim('end',772,521,64,65,C.crop((1249,630,1285,666)))
trim('flower',846,521,70,70,C.crop((332,56,390,115)))
trim('coal',928,563,91,42,grade(crop(M,(150,222,521,285),(91,42)),.23)+[11,11,16])
# Long painted panel incorporating the enamel mail mark
x,y=xy(237,94)
panel=crop(S,(630,419,1251,831),(237,94))
patch=crop(S,(2,448,625,799),(106,61))
panel[15:76,66:172]=patch
trim('car',5,626,237,94,grade(panel,1-.23*edge(x)-.26*y+.09*np.sin(pi*y))+[5,6,3])
trim('red',252,626,175,94,crop(S,(630,419,1252,833),(175,94))*[.94,.97,.99]+[3,4,6])
trim('cream',437,635,163,85,S.crop((3,838,624,1252)))
trim('iron',610,635,145,85,S.crop((628,837,1252,1253)))
x,y=xy(254,96)
t=crop(M,(720,24,1230,369),(254,96))
k=np.cos(2*pi*y)
cloth=grade(t,.88+.17*k+.06*np.sin(x*14+y*8)-.08*np.sin(x*14-y*7))
cloth[:,(np.arange(254)//64)%2==0]*=[1.03,.68,.24]
cloth=grade(cloth,1-.2*np.exp(-np.abs(4*x-np.round(4*x))/.026))
trim('cloth',765,615,254,96,cloth)
# Lower left 500 x 290 reserved for distant silhouettes
for i in range(2):
 x,y=xy(249,72)
 a=crop(M,(641,846,1246,1246),(249,72))
 cols=np.array([[249,244,245],[255,248,242],[235,230,244],[189,191,226],[144,142,186],[103,94,137]])
 if i: cols=cols*[.93,.95,1.01]
 b=np.stack([np.interp(y,[0,.22,.45,.71,.88,1],c) for c in cols.T],2)
 trim(['lip','shadelip'][i],511+259*i,730,249,72,b+(a-228)*.32)
# Custom band for deep masonry at the eaves, weathered riveted iron / terracotta / brass
x,y=xy(252,149)
trim('rock',511,812,252,149,grade(stones(252,149,4,4,seed=14),1-.44*np.exp(-y/.19)-.17*np.exp((y-1)/.1)))
for i,name in enumerate(['metal','brass','ruby','bone']):
 x,y=xy(246,43)
 pat=crop(S,[(680,935,1213,1150),(14,923,512,1148),(710,487,1207,791),(35,925,592,1182)][i],(246,43))
 f=[(66,67,76),(219,141,52),(163,46,35),(241,202,155)][i]
 trim(name,773,812+i*53,246,43,grade(change(pat,f),.95+.23*np.exp(-((y-.18)/.104)**2)-.35*y-.18*edge(x,.03)))
x,y=xy(252,48)
trim('ice',511,971,252,48,grade(crop(M,(654,902,1245,1157),(252,48)),1-.35*y)*[.95,.96,1])
# oven firebox
x,y=xy(126,107)
a=crop(C,(128,477,331,674),(126,107))
d=(np.sqrt(((x-.5)*1.02)**2+np.minimum(y-.43,0)**2))
a=mix(a,[29,21,26],np.clip((.373-d)*20,0,1))
for i in [.26,.4,.57,.683,.78]:
 a+=np.exp(-((x-i)**2*260+(y-.89)**2*110))[:,:,None]*[147,52,7]
trim('oven',365,912,126,107,a)
A.save('tmp/paint.png')
json.dump(coords,open('tmp/trims.json','w'))
