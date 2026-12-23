# Fast deterministic flat-texture z-buffer for turntable and game-scale checks.
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from math import *
import sys,sculpt
tex=Image.open('tmp/set.jpg')
def draw(s,ang,W,tilt=6,ss=2,scale=None,pivot=None,hits=None):
 a,b=radians(ang),radians(tilt)
 R=np.array([[cos(a),-sin(a),0],[-sin(a)*sin(b),-cos(a)*sin(b),-cos(b)],[-sin(a)*cos(b),-cos(a)*cos(b),-sin(b)]])
 R[2]=np.cross(R[1],R[0])
 p=np.asarray(s.p);f=np.array(s.f)
 uv=np.array(s.uv)*1024-.5
 uv[:,:,1]=1023-uv[:,:,1]
 q=p@R.T
 ground=p.copy()
 ground[:,2]=np.maximum(0,ground[:,2])
 upper=ground@R.T
 lo,hi=upper.min(0),upper.max(0)
 d=W*ss
 scl=d*.91/max((hi-lo)[:2]) if scale==None else scale*ss
 q=(q-((lo+hi)*.5 if pivot is None else np.asarray(pivot)))*scl+d*.5
 cache={}
 buf=np.full((d,d),-np.inf)
 out=np.zeros((d,d,4),np.uint8)
 for idx,(tri,st) in enumerate(zip(f,uv)):
  A,B,C=q[tri]
  u,v=B-A,C-A
  det=u[0]*v[1]-u[1]*v[0]
  if det>=-1.e-6:continue
  x0,y0=np.maximum(0,np.ceil(np.minimum(np.minimum(A,B),C)[:2]).astype(int))
  x1,y1=np.minimum(d,np.floor(np.maximum(np.maximum(A,B),C)[:2]).astype(int)+1)
  if x0>=x1 or y0>=y1:continue
  x=np.arange(x0,x1)[None]-A[0];y=np.arange(y0,y1)[:,None]-A[1]
  l=(x*v[1]-y*v[0])/det;m=(y*u[0]-x*u[1])/det
  z=A[2]+l*u[2]+m*v[2]
  old=buf[y0:y1,x0:x1]
  b0,b1,b2=p[tri,2]
  inside=(l>=-1.e-7)&(m>=-1.e-7)&(l+m<=1.0000001)&(old<z)&(b0+(b1-b0)*l+(b2-b0)*m>=-.0001)
  if not inside.any():continue
  old[inside]=z[inside]
  if hits is not None: hits[y0:y1,x0:x1][inside]=np.stack([np.full(inside.sum(),idx),l[inside],m[inside]],1)
  e,h=st[1]-st[0],st[2]-st[0]
  mip=max(0,min(5,round(log2(max(1.,sqrt(abs((e[0]*h[1]-e[1]*h[0])/det)))))))
  if mip not in cache:cache[mip]=np.asarray(tex.resize((1024>>mip,)*2,Image.Resampling.BILINEAR))
  img=cache[mip]
  coords=(st[0]+l[inside,None]*e+m[inside,None]*h+.5)/(1<<mip)-.5
  coords=coords.clip(0,len(img)-1.001);i,j=np.floor(coords).astype(int).T
  dx,dy=(coords-np.floor(coords)).T[:,:,None]
  col=((1-dx)*img[j,i]+dx*img[j,i+1])*(1-dy)+((1-dx)*img[j+1,i]+dx*img[j+1,i+1])*dy
  view=out[y0:y1,x0:x1];view[inside,:3]=col;view[inside,3]=255
 return Image.fromarray(out).resize((W,W),Image.Resampling.LANCZOS)
if __name__=='__main__':
 ns=sys.argv[1:]
 W=340
 A=[0,90,180,-90,36]
 dst=Image.new('RGB',(W*len(A),len(ns)*W),(255,245,223))
 for i,n in enumerate(ns):
  s=sculpt.build(n)
  print(n,len(s.f),s.bounds())
  for j,a in enumerate(A):
   pic=draw(s,a,W)
   dst.paste(pic,(W*j,W*i),pic)
 dst.save('tmp/test.png')
