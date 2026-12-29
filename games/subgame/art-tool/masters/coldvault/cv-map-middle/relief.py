"""Build periodic relief masters from native scan paintings. Heights use metres * 512.
Can run separately as python3 relief.py or via make.py. No image is resampled.
Each sample on the 2048² sculpt grid is projected vertically to its plane.
"""
import numpy as np
from pathlib import Path
from PIL import Image
import math,sys
from geo import art
S=2048
P=Path('paint')
O=Path('tmp/finish');O.mkdir(exist_ok=True)
Y,X=np.ogrid[:S,:S];Y=Y.astype('f');X=X.astype('f')
def sat(x):return np.clip(x,0.,1.)
def rgb(x):return np.asarray(x,dtype='f')
def mix(a,b,w):
 if isinstance(w,np.ndarray) and w.ndim==2:w=w[:,:,None]
 return a+(b-a)*w
def luma(c):
 return c[:,:,0]*.27+c[:,:,1]*.57+c[:,:,2]*.16
def noise(span,sy=None):
 # Stationary periodic two-dimensional random field
 sy=sy or span
 m,n=S//sy,S//span
 a=rng.standard_normal((m,n),dtype='f')
 def idx(k,j):
  x=np.arange(S,dtype='f')*k/S+rng.random()
  t=x.astype('i');d=x-t.astype('f');f=d*d*(3-2*d)
  return t%k,(t+1)%k,f if j else f[:,None]
 i,j,w=idx(n,1);p,q,f=idx(m,0)
 h=mix1(a[:,i],a[:,j],w)
 return mix1(h[p],h[q],f)
def mix1(a,b,w):return a+(b-a)*w
def source(name):
 a=np.array(Image.open(P/(name+'.png')).convert('RGB'),dtype='f')
 h,w,_=a.shape
 assert min(h,w)>=1130
 return a
def quilt(names,target=None,freq=1.):
 # Offset native patches on a torus, changing the seam route in every row.
 # Keep interiors at one painting pixel per output sample, including all grain.
 a=np.zeros((S,S,3),'f')
 dx=noise(128,256)*15+noise(16)*3
 dy=noise(256,128)*12+noise(16)*2
 total=np.zeros((S,S),'f')
 for j,n in enumerate(names):
  patch=source(n);h,w,_=patch.shape
  if target is not None:
   patch=rgb(target)+(patch-patch.mean(axis=(0,1),dtype='d').astype('f'))*freq
  cy,cx=(j//2)*1024+512,(j%2)*1024+512
  ix=(np.arange(cx-565,cx+565)%S)
  iy=(np.arange(cy-565,cy+565)%S)
  reg=np.ix_(iy,ix)
  u=int(rng.integers(w-1130+1));v=int(rng.integers(h-1130+1))
  patch=patch[v:v+1130,u:u+1130]
  xx=np.arange(-565,565,dtype='f')+.5
  q=sat((512-abs(xx+dx[reg].clip(-39,39)))/17+.5)*sat((512-abs(xx[:,None]+dy[reg].clip(-39,39)))/17+.5)
  a[reg]+=patch*q[:,:,None]
  total[reg]+=q
 return np.roll(a/total[:,:,None],(int(rng.integers(S)),int(rng.integers(S))),(0,1))
def period(x,k):
 return abs((x+k*.5)%k-k*.5)
def dist(x,y,rx,ry):
 return np.sqrt((period(x,rx)**2+period(y,ry)**2))
def normal_ao(name,c,h,r,m):
 # Heightfield bake. Ray slope horizons at 1, 3, 9 and 27 texels.
 # Positive y points up in the stored OpenGL tangent frame.
 du=(np.roll(h,1,1)-np.roll(h,-1,1))*.5
 dv=(np.roll(h,-1,0)-np.roll(h,1,0))*.5
 nz=1./np.sqrt(1+du*du+dv*dv)
 oc=np.zeros_like(h);curve=np.zeros_like(h)
 for i,j in ((1,0),(0,1),(-1,0),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
  horizon=0
  for d in (1,3,9,27):
   grad=(np.roll(h,(i*d,j*d),(0,1))-h)/(math.hypot(i,j)*d)
   if d==1 or d==3:curve-=grad*.0625
   horizon=np.maximum(grad,horizon)
  oc+=horizon/np.sqrt(horizon*horizon+1)*.125
 ao=np.clip(1-oc*.84+np.maximum(curve,0)*.15,.38,1)
 c=c*(.19+.81*ao+np.clip(curve*.21,-.17,.13))[:,:,None]
 n=np.stack((du*nz,dv*nz,nz),axis=2)
 orm=np.stack((ao,np.clip(r-.09*curve,.2,.995),sat(m+0*h)),axis=2)
 for img,suf in ((c,''),((n+1)*127.5,'_normal'),(orm*255,'_orm')):
  Image.fromarray(np.clip(img+.5,0,255).astype('uint8')).save(O/(name+suf+'.jpg'),quality=95,subsampling=0)
 print(name, 'mean RGB',c.mean(axis=(0,1),dtype='d').astype('i'), 'slope',round(float(np.std(du)),3),'roughness',round(float(orm[:,:,1].mean()),3),flush=True)
def cement(variant):
 form=quilt(['cement','form','form','cement'] if not variant else ['form','cement','cement','form'],[166,154,134],.86)
 c=form
 if variant:
  base=quilt(['oxide']*4,[171,88,48],.96)
  # Off-white sighting stripe on flaking burnt oxide paint
  e=Y+noise(32)*1.55+noise(4)*.95-.055*np.maximum(0,121-luma(base))
  keep=sat((e-1030)/2)*sat((1948-e)*.6)
  mask=sat(noise(26)*.14+noise(5)*.123+noise(2)*.11+noise(128)*.19+1.13-abs(luma(base)-115)*.004)
  keep*=mask
  stripe=sat((e-1030)*.46)*sat((1102-e)*.5)
  c=mix(c,mix(base,rgb([212,202,172])+(base-rgb([171,88,48]))*.7,stripe),keep)
 else:keep=0
 tick=noise(4)*.5+noise(32)*.9
 pin=dist(X+49,Y+57,512,512)
 joint=np.minimum(period(X+tick,1024),period(Y+tick*.36,512))
 cut=sat(1-joint/4.8)
 tie=sat(1-(pin-4)/3)
 c*=1-(cut*.39+tie*.61+sat(1-pin/14)*.16+sat(1-joint/27)*.074)[:,:,None]
 runs=sat((noise(16,256)+.48*noise(2,128)-.82)*.43)*(sat((Y-1640)/365)+sat(1-Y/147)+sat(1-joint/60))
 c-=runs[:,:,None]*rgb([31,34,34])
 cover=sat(1-(2030-Y)/296+noise(128)*.19+noise(8)*.14)
 c*=1.-cover[:,:,None]*.32
 drip=sat(.53*noise(64,512)+.23*noise(8,256)+noise(4)*.13-.40)
 c*=1.-drip[:,:,None]*(.09+.14*sat(1-abs(Y-966)/210)[:,:,None])
 c+=sat(noise(256)*.35+noise(32)*.18-.24)[:,:,None]*rgb([9.,4.,-4.])
 ff=luma(form)
 h=.013*(ff-151)+noise(2)*.066+noise(8)*.084-cut*2.65-tie*3.9+keep*.62
 return c,h,.79-.0019*(ff-150)+noise(16)*.026,0.
def paving(index):
 if index==5 or index==6:
  c=quilt(['ash','pavement','pavement','ash'],[82,79,78],.76)
  s=quilt(['drift','drift','drift','drift'],[167,133,98],.82)
  w=sat(noise(128)*.27+noise(16)*.13+noise(3)*.12+noise(256)*.28+(.93 if index==5 else -.44))
  c=mix(c,s,w)
  grey=luma(c)
  return c,.016*(grey-75)-w*.81+noise(2)*.09+noise(32)*.11,.84+noise(16)*.032+w*.11,0
 c=quilt(['slab']*4,[149,143,132],.93)
 form=quilt(['form','cement','cement','form'],[150,144,131],1)
 c=mix(c,form,.2)
 lot=noise(256)*.36+noise(32)*.21+noise(6)*.12
 c+=sat(lot-.46)[:,:,None]*rgb([17.,5.,-8.])
 g=luma(c)
 ticks=noise(6)*.92+noise(2)*.47
 tile=np.minimum(period(X+ticks,1024),period(Y-ticks*.86,1024))
 joint=sat(1-(tile-1)/4.4)
 c*=(1-.54*joint-.17*sat(1-tile/18))[:,:,None]
 marks=sat((noise(256,128)+noise(64)*.56+noise(8)*.23-1.4)*.7)
 c-=marks[:,:,None]*rgb([33,33,35])
 trail=period(.71*X+.35*Y+1024,512)
 # Subtle rubber stains taper completely before the repeat boundary
 skid=sat(1.-abs(trail-82)/42)*sat(1-abs(X-1162)/881)*sat(1.-abs(Y-880)/675)
 c*=1.-(skid*sat(.25+noise(4)*.11+noise(16)*.19))[:,:,None]
 h=(g-141)*.011+noise(2)*.079-joint*2.75+noise(16)*.07
 return c,h,.72-(g-136)*.0023-marks*.22,0
def cliff():
 c=quilt(['bluff','strata','strata','bluff'],[161,89,57],1.)
 g=luma(c)
 h=(g-95)*.022+noise(16,4)*.26+noise(64,16)*.36+noise(128,32)*.58
 return c,h,.9+noise(16)*.04,0
def iron(index):
 # Material samples for rolled, painted and worn steel
 name,mid={3:('chrome',[112,123,120]),8:('steel',[64,84,96]),9:('amber',[214,143,38]),10:('green',[80,124,120])}[index]
 q=quilt([name]*4,mid)
 zinc=quilt(['chrome','steel','steel','chrome'],[125,126,118],.93)
 g=luma(q)
 rust=sat((q[:,:,0]-q[:,:,2]-(mid[0]-mid[2])*.65-24)*.028) if index!=9 else sat((125-g)*.024)
 rub=sat(noise(32)*.25+noise(2)*.32+noise(6)*.18-1.02+rust*.67)
 c=mix(q,zinc,rub*.66)
 c=mix(c,zinc*rgb([1.,.48,.26]),rust*.54)
 c*=1.-sat(noise(128,512)*.33+noise(32,512)*.14+noise(4)*.07-.32)[:,:,None]*.28
 if index==9:c+=rgb([-4.,5.,-2.])
 h=(g-float(np.mean(mid)))*.008+noise(2)*.032-.23*rust-.37*rub
 m=.09+rub*.67 if index!=3 else .73-.5*rust
 r=.56+rust*.25-.16*rub+noise(32)*.033-.0017*(g-float(np.mean(mid)))
 if index==3:
  seam=np.minimum(period(X,512),period(Y,1024))
  cut=sat(1-(seam-1.3)/3.5)
  p=dist(period(X,512)-19,period(Y,512)-19,1024,1024)
  pit=sat(1-(p-4)*.38)
  head=sat(1-(p-2)*.8)
  h+=-2.4*cut-1.4*pit+1.6*head
  c*=(1-.68*cut-.52*pit+.41*head-.16*sat(1-seam/22))[:,:,None]
 return c,h,r,m
def trim(secondary):
 # Each strip has a 24 pixel extrusion outside its sampled vertical limits.
 chrome=quilt(['chrome','steel','chrome','steel'],[120,122,118],.92)
 amber=quilt(['amber']*4,[217,147,33],1.)
 steel=quilt(['steel','green','steel','green'],[71,91,105],.92)
 g=luma(chrome);f=luma(steel)
 c=chrome.copy(); h=noise(3)*.037+(g-120)*.007
 r=.48+noise(16)*.04-.001*(g-120);m=np.full_like(g,.65)
 small=noise(4);dirty=noise(16)+.33*noise(64)
 for i in range(8):
  sl=slice(256*i,256*(i+1))
  x=X;y=Y[sl]-i*256-128
  a=amber[sl];b=steel[sl];z=chrome[sl];d=dirty[sl];s=small[sl]
  e=abs(y)
  chip=sat((d+s*.83+(e-95)*.056-1.)*.8)
  worn=z*rgb([.92,.71,.56])
  rusted=mix(worn,z*rgb([.73,.38,.2]),sat(d*.62))
  if secondary:
   palette=[[124,125,118],[219,163,44],[39,34,32],[156,57,32],[246,232,185],[26,33,36],[160,175,164],[63,71,73]]
   shade=rgb(palette[i])
   v=z-rgb([120,122,118])
   c[sl]=shade+v*(.32 if i in (2,4,5) else .95)
   if i in (1,3,6):
    c[sl]=mix(c[sl],rusted,chip)
    m[sl]=.08+chip*.44
   if i in (2,4,5):m[sl]=.035
   if i==5:
    groove=sat((period(x-y*.58,32)-11)/3)
    h[sl]-=groove*.94;c[sl]*=(1-.31*groove)[:,:,None]
   if i==2:r[sl]+=.28
   continue
  if i==0:
   stripe=sat((period(x+y*.92+s*.89,256)-62)*.55)
   c[sl]=mix(mix(a,b*.43,stripe),rusted,chip*.76)
   h[sl]+=stripe*.31-chip*.54;m[sl]=.05+.44*chip
  if i in (1,2,4,5):
   v={1:b,2:a,4:z*.5,5:b*rgb([1.06,1.30,1.13])}[i]
   edge=sat((e-91)/6)
   h[sl]+=edge*1.76
   wear=sat(.82*chip+edge*.35)
   c[sl]=mix(v,rusted,wear)
   c[sl]*=(1.-.3*sat(1-abs(e-89)/9)+.08*edge)[:,:,None]
   h[sl]-=.33*wear
   m[sl]=.08+.47*wear
   if i in (1,5):
    rr=dist(x-62,abs(y)-66,256,256)
    bolt=sat(1-(rr-9)/4)
    h[sl]+=bolt*3.4
    c[sl]*=(1-.44*sat(1-abs(rr-14)/6)+.16*bolt-.16*sat(1-rr/30))[:,:,None]
  if i==3:
   slot=sat((14-(period(x,51.2)**4+(np.maximum(0,abs(y)-63))**4)**.25)/3)
   h[sl]-=slot*7
   c[sl]=z*(.66-.55*slot)[:,:,None]
  if i==6:
   c[sl]=mix(rgb([211,201,170])+(z-120)*.8,b,sat((s+d-1.43)*.68))
   m[sl]=.02;r[sl]+=.26
  if i==7:
   c[sl]=b*.32
   m[sl]=.20
 return c,h,r,m
def wired():
 z=quilt(['green','chrome','chrome','green'],[106,154,156],.52)
 g=luma(z)
 # Cast rolled safety glass in the fixed upper lights
 wire=sat((1.38-np.minimum(period(X+Y,32),period(X-Y,32)))*1.1)
 grime=sat(noise(64,256)*.32+noise(16,128)*.21+noise(4)*.18+.06)
 c=mix(z,rgb([46,48,44]),wire*.87)
 c=mix(c,rgb([169,143,99]),grime*.40)
 return c,(g-130)*.0025+.145*wire+noise(4)*.057,.24+.22*grime+.16*wire,0.
def bake(i):
 global rng
 rng=np.random.default_rng(6792+i*196)
 if i==12:q=wired()
 elif i in (0,1):q=cement(i!=0)
 elif i in (2,5,6,11):q=paving(i)
 elif i==4:q=cliff()
 elif i in (7,13):q=trim(i==13)
 else:q=iron(i)
 normal_ao(art[i],*q)
if __name__=='__main__':
 for i in (map(int,sys.argv[1:]) if len(sys.argv)>1 else range(len(art))):bake(i)
