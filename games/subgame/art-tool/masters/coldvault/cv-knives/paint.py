"""UV-space transfer and surface finishing. Work in small strips at native resolution."""
import numpy as np
from PIL import Image
import math
N=4096
def unit(a):return a/np.maximum(1.e-10,np.linalg.norm(a,axis=-1,keepdims=True))
def sat(a):return np.clip(a,0,1)
def mix(a,b,v):return a+(b-a)*v[:,None]
def smooth(x):
 t=sat(x);return t*t*(3-2*t)
def noise(x,y,k=0):
 a=np.floor(x);b=np.floor(y);s=smooth(x-a);t=smooth(y-b)
 def h(i,j):
  v=np.sin(i*25.117+j*57.713+k*7.723)*1361.56
  return v-np.floor(v)
 return (h(a,b)*(1-s)+h(a+1,b)*s)*(1-t)+(h(a,b+1)*(1-s)+h(a+1,b+1)*s)*t
def fold(x):
 return 1-np.abs(1-x%2)
def load(fn):
 return np.array(Image.open('art/'+fn+'.png').convert('RGB')).astype(np.float32)
A,B,C=map(load,['wear','patina','rubber'])
def sample(im,band,x,y):
 h,w=im.shape[:2]
 return im[((band+.038+.924*fold(y))*(h/4)).astype(int),(fold(x)*(w-1)).astype(int)]
def finish(p,ao,c,region,police):
 x,y,z=p.T
 xx=x+26.8*(y<0)
 U=(x+16)/96+.16*(y<0);V=.48-z/26+y*.009
 n=noise(x*.22,y*.29+z*.25)
 g=noise(x*2.42,z*3.23+y*1.79,3)
 micro=noise(x*9.7+y*2,z*8.1-y*7.1,8)
 f=np.abs(c)
 ar=np.arctan2(z*.8,y)
 edge=sat((c-.04)*1.6)*(.4+.6*g)
 cavity=sat(-c*1.65)
 ao=sat(ao-.18*cavity)
 if region in ('check','rubber'):
  u=ar*15
  rub=sample(C,0,x/90,u/22); rub2=sample(C,2,x/74,u/22)
  rgb=.42*rub+.38*rub2+5
  rough=.626+.115*(.6-n)+.075*(.5-g);metal=0*x
  height=.07*(rub[:,0]/50-.6)
  if region=='check':
   # Two crossing helical tool paths with a compressed crest
   k=15
   D=np.abs(np.sin(ar*k+x*1.58));E=np.abs(np.sin(ar*k-x*1.58))
   diamond=smooth((np.minimum(D,E)-.035)*1.03)
   rgb=rgb*(.64+.49*diamond)[:,None]+(5*edge+1.8*micro)[:,None]
   height+=diamond*.46
   rough+=.09*(1-diamond)
   ao*=.76+.24*diamond
  else:
   rgb=rgb*.87+8;rough-=.06
  rgb+=edge[:,None]*13
 elif region=='horn':
  t=(x+99)/86
  v=.49-z/26+.09*np.sin(t*5-1)
  a=sample(A,3,1-.97*t,v);b=sample(B,3,t,v)
  rgb=np.where((y>0)[:,None],a*.89+b*.11,b*.92+a*.08)
  rgb=rgb*[1.03,1.01,.965]+[2,1,0]
  rgb+=edge[:,None]*[26,21,15]
  rough=.305+.098*(.6-n)+.046*g
  metal=x*0
  height=.018*g+.014*micro+.025*(rgb[:,0]/130)
  ao*=1-.33*np.exp(-np.minimum(abs(x+13),abs(x+99))**2/.68)
 elif region=='ochre':
  rgb=sample(C,3,z/24,y/10)*[.88,.78,.73]
  rgb=mix(rgb,np.array([117,105,80]),edge*g)
  rough=.48+.08*g;metal=.27+.3*edge
  height=.08*(rgb[:,0]/215-.7)
 else:
  brass=region in ('pin','brass')
  steel=region in ('steel','grind','hone','nick')
  band=2 if brass else 1 if steel else 0
  v=V if abs(z).mean()<38 else ar
  if brass:
   U=U*2+.18*y/30;v=v*1.7
  a=sample(A,band,U,v);b=sample(B,band,U*1.36+.19,v*1.16+.21)
  if brass:
   rgb=a*.56+b*.44
   rgb=rgb*[1.16,1.10,1.05]+[7,8,9]
   if region=='pin':rgb+=24
   rough=.372+.12*(.5-n)+.14*(1-a[:,1]/150)
   metal=.86+.06*g
   edgecol=np.array([255,218,144])
  elif steel:
   rgb=.68*a+.32*b
   rgb=rgb*[1.04,1.014,.974]
   rough=.345+.105*(.6-n)+.055*g
   metal=.86+.07*g
   if region=='grind':rgb=rgb*.95+17;rough-=.024
   if region=='hone':
    rgb=.6*rgb+112+(g*23-12)[:,None]
    rough-=.13;metal-=.09
   if region=='nick':
    rgb*=.49
    rough+=.05
   edgecol=np.array([249,244,233])
  else:
   rgb=(a*.57+b*.43)*[.88,.917,.99]
   rough=.415+.076*(.5-n)+.064*(.5-g)
   metal=.69+.067*g
   if region=='slope':rgb=rgb*.96+10;rough-=.063
   if region=='swedge':rgb+=26;rough-=.085
   if region=='guard':rgb+=19;metal+=.09
   if region=='cap':rgb+=14
   if region=='fuller':rgb*=.66;rough+=.052
   if region in ('dark','well'):rgb*=.58;rough+=.14
   edgecol=np.array([199,191,179])
  height=(a[:,0]+b[:,0]-195)*.00078+.032*(micro-.5)
  # Unidirectional grinding and sparse nicks
  grit=noise(x*11.9+y*1.3,z*.43+y*.9)
  if region in ('hone','slope','grind'):
   height+=.047*(grit-.5)
   rgb+=((grit-.5)*(39 if region=='hone' else 13))[:,None]
  speck=sat((micro*.32+n*.2+g*.48-.746)*11)
  wear=sat(edge*(.45+g+n*.39)+speck*.26)
  if region in ('slope','oxide','swedge','fuller','guard','cap','steel','grind','nick','brass'):
   if police:
    line=np.minimum(abs(z-17),abs(z-13.93)+sat((x-100)*.1)*10+sat((20-x)*.1)*10)
    if region=='guard':
     line=np.minimum(abs(x+1.1-7.7*(abs(z)/31)**4),abs(x+4.65-7.7*(abs(z)/31)**4))
     line=np.where(x<-50,abs(np.hypot(x+123,z+5)-5.2),line)
    if region=='cap':
     line=np.minimum(abs(x+115),abs(np.hypot(x+123,z+5)-5.4))
    if region=='fuller':line=abs(abs(z-6.75)-3.46)
   else:
    line=np.minimum(abs(x+13),abs(x+99)) if brass else abs(z-11)
   wear=sat(wear+np.exp(-(line/.29)**2)*(.35+g*.38))
  rgb=mix(rgb,edgecol,wear*(.61 if brass or steel else .83))
  rough-=wear*.107
  rgb+=((micro-.54)*9)[:,None]
  if police and region in ('oxide','slope','fuller'):
   ao*=1-.32*np.exp(-np.maximum(0,x)/2.4)
  if not police and region in ('steel','grind'):ao*=1-.32*np.exp(-(np.maximum(0,x-9))/2)
  if region in ('dark','well'):ao*=.73
 # contact depth in both ambient occlusion and albedo
 rgb*=np.clip(.38+.62*ao-.075*cavity,.36,1)[:,None]
 return np.clip(rgb,0,255),np.stack([sat(ao),np.clip(rough,.16,.89),sat(metal)],1),height

def indices(uv):
 out=np.full((N,N),-1,np.int32)
 dup=0
 for j,((a,b),(c,d),(e,f)) in enumerate(uv):
  i=max(0,int(min(a,c,e)));k=int(max(a,c,e))+1
  l=max(0,int(min(b,d,f)));m=int(max(b,d,f))+1
  x=np.arange(i,k)[None,:]+.5;y=np.arange(l,m)[:,None]+.5
  det=(a-e)*(d-f)-(b-f)*(c-e)
  u=((x-e)*(d-f)-(y-f)*(c-e))/det
  v=((a-e)*(y-f)-(b-f)*(x-e))/det
  hit=(u>=0)&(v>=0)&(u+v<=1)
  dup+=np.count_nonzero((out[l:m,i:k]>=0)&hit&(u>1e-5)&(v>1e-5)&(u+v<.99999))
  out[l:m,i:k][hit]=j
 print('Overlap pixels',dup,'occupied',np.sum(out>=0),flush=True)
 return out

def raster(name):
 d=dict(np.load('tmp/'+name+'.npz'));f=d['tri'];uv=d['uv'][f].astype(float)*N;I=indices(uv)
 keys=d['keys'];field=d['field']
 for row in range(0,N,80):
  Y,X=np.where(I[row:row+80]>=0);Y+=row
  if not len(Y):continue
  ids=I[Y,X];tri=f[ids]
  (a,b),(c,e),(g,h)=uv[ids].transpose(1,2,0)
  x=X+.5;y=Y+.5
  det=(a-g)*(e-h)-(b-h)*(c-g)
  u=sat(((x-g)*(e-h)-(y-h)*(c-g))/det)
  v=sat(((a-g)*(y-h)-(b-h)*(x-g))/det)
  w=sat(1-u-v)
  bary=np.stack([u,v,w],1).astype(np.float32)
  def get(k):return np.einsum('ijk,ij->ik',d[k][tri],bary)
  p=get('pts');n=unit(get('n'));ta=get('t')
  t=unit(ta[:,:3]);bit=np.cross(n,t)*np.sign(ta[:,3:])
  # interpolate the four-division triangular transfer lattice
  i=np.floor(v*4).astype(int);j=np.floor(w*4).astype(int)
  s=v*4-i;r=w*4-j
  def fetch(a,b):
   return field[ids,np.minimum(14,a*(11-a)//2+b)]
  a0=fetch(i,j);a1=fetch(i+1,j);a2=fetch(i,j+1);a3=fetch(i+1,j+1)
  sample=a0+(a1-a0)*s[:,None]+(a2-a0)*r[:,None]+(a0+a3-a1-a2)*np.maximum(0,s+r-1)[:,None]
  high=unit(sample[:,:3])
  normal[Y,X]=np.stack([(high*t).sum(1),(high*bit).sum(1),(high*n).sum(1)],1)
  key=d['mat'][ids]
  for k in np.unique(key):
   l=key==k;iy=Y[l];ix=X[l]
   rgb,orm,depth=finish(p[l],sample[l,3],sample[l,4],keys[k],name=='P')
   data[iy,ix,:3]=rgb;data[iy,ix,3:6]=orm*255
   bump[iy,ix]=depth;mask[iy,ix]=1

data=np.zeros((N,N,9),np.uint8)
mask=np.zeros((N,N),bool)
normal=np.zeros((N,N,3),np.float32);normal[:,:,2]=1
bump=np.zeros((N,N),np.float32)
for name in ['P','R']:raster(name)
dy,dx=np.gradient(bump)
normal[:,:,0]-=dx;normal[:,:,1]-=dy
for row in range(0,N,128):
 s=slice(row,row+128);data[s,:,6:]=np.clip(unit(normal[s])*127.5+127.5,0,255).round()
for _ in range(13):
 for a in (0,1):
  prev=mask.copy()
  for direction in (-1,1):
   y,x=np.where(np.roll(prev,direction,a)&~mask)
   data[y,x]=data[y-direction*(a==0),x-direction*(a==1)];mask[y,x]=True
for i,name in enumerate(('Color','ORM','Normal')):
 Image.fromarray(data[::-1,:,i*3:i*3+3]).save('tmp/'+name+'.jpg',quality=95,subsampling=0)
