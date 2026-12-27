# Reserve light on the upper contour and on the outside of each spool.
import numpy as np
from ink import *
def reserve(P,N,m,b):
 x,y,z=P.T;nx,ny,nz=N.T
 # sample outline at 1cm intervals
 out=np.zeros(len(P),'f')
 for i,(a,h,n,up) in enumerate([(z,x,nx,0),(x,z,nz,1),(y,z,nz,1)]):
  step=((a+5)*100).astype('i').clip(2,1297)
  for sign in ([1] if up else [-1,1]):
   span=np.full(1300,-20,'f')
   np.maximum.at(span,step,sign*h)
   span=np.maximum(span,np.maximum(np.roll(span,1),np.roll(span,-1)))
   d=span[step]-h*sign
   width=.017 if up else .008
   t=smooth(width+.004,width-.007,d)*smooth(.47,.9,n*sign)
   if not up:t*=smooth(.03,.63,nz+.12)*smooth(1.39,1.6,z)*smooth(.1,.9,abs(nx))
   if i==2:t*=.62
   out=np.maximum(out,t)
 dry=noise(4*x-3*z,7*z+y*5,6)+.52*noise(23*z-x*12,13*x+7*y)+.17*noise(56*x,52*y+41*z,4)
 return out*smooth(-.25,.18,dry)*smooth(.17,.34,z)

def upper(P,N,Id):
 x,y,z=P.T;nx,ny,nz=N.T
 k=np.isin(Id,['winding','mantle','crown','palm','thumb','finger'])
 def silhouette(a,h):
  bins=np.clip(((a+5)*64).astype('i'),2,850)
  extent=np.full(864,-10.,'f')
  np.maximum.at(extent,bins[k],h[k])
  return extent[bins]-h
 edge=silhouette(x,z)
 rim=smooth(.024,.009,edge)*smooth(.267,.684,nz)
 lateral=silhouette(z,abs(x))
 rim=np.maximum(rim,smooth(.012,.003,lateral)*smooth(.28,.81,abs(nx))*smooth(-.235,.41,nz))
 # Wide breaks with much shorter, unloaded brush ends.
 wipe=noise(6*x+y*4,z*5,8)+.42*noise(13*z-13*x,y*27+21*z,10)
 return k*rim*smooth(-.393,.038,wipe)*smooth(.30,.73,z)
