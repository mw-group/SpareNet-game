"""Match views of the actual near silhouette with the available far vertices."""
import numpy as np
from math import tau,pi
from layout import rects,pad
from canopy import tint

def match(s,n):
 import sculpt
 ref=sculpt.build(n)
 mat={'birch':'birch','old':'gold','oak':'oak','pine':'fir'}[n]
 near=np.asarray(ref.p)[np.unique(np.asarray(ref.f)[np.array(ref.tags)==mat])]
 limit={'birch':2.85,'oak':2.56,'old':6.86,'pine':1.29}[n]
 near=near[near[:,2]>limit-.02]
 idx=np.nonzero(np.array(s.tags)=='l'+mat)[0]
 pts,F=np.unique(np.array(s.f)[idx],return_inverse=True)
 F=F.reshape(-1,3)
 P=np.array(s.p)[pts]
 sel=(P[:,2]>limit)&(np.linalg.norm(P[:,:2],axis=1)>{'birch':.36,'oak':1.42,'old':3.55,'pine':.52}[n])
 sel[np.argmax(P[:,2])]=True
 if n=='pine':sel[pts<6]=False
 # Equal view weights in 32 azimuths, sampled along both limbs of every
 # profile. The anchoring term retains the concavities of the original.
 a,b=np.meshgrid(np.arange(32)*tau/32,np.linspace(-1.53,1.53,23))
 a=a.ravel();b=b.ravel()
 U=np.stack([np.cos(a)*np.cos(b),np.sin(a)*np.cos(b),np.sin(b)],1)
 R=P[sel]
 init=R.copy()
 goal=(near@U.T).max(0)
 for i in range(50):
  supports=R@U.T
  ids=np.argmax(supports,axis=0)
  delta=goal-supports.max(0)
  off=np.zeros_like(R)
  np.add.at(off,ids,delta[:,None]*U)
  R+=.74*(off/(np.bincount(ids,minlength=len(R))[:,None]+6)+.045*(init-R))
 a,b=near.min(0),near.max(0)
 R=a+(R-R.min(0))/np.ptp(R,axis=0)*(b-a)
 # Do not force an entire ring through a single low leaf tip.
 if n=='oak':
  R[:6]=[[.09,-2.24,3.35],[2.283,-1.21,3.09],[2.52,.53,3.72],[.437,2.34,3.55],[-2.12,1.213,3.033],[-2.54,-.24,3.414]]
  R[6:]=[[.691,-1.863,4.873],[2.028,-.12,4.56],[.563,1.26,5.32],[-1.646,1.16,4.964],[-1.488,-.858,5.174],[-.343,-.234,5.80]]
 if n=='birch':
  R[:5,2]+=[.12,.206,.19,.176,.139]
  R[5:11,2]+=[-.129,-.17,.194,.175,-.232,-.16]
  R[5:11,:2]*=.994
 if n=='pine':
  R[6:10,:2]*=1.13
  R[10:13,:2]+=[.155,0.]
  R[10:13,2]-=[.303,.544,.35]
  R[6:10,2]+=[-.184,.32,-.17,.19]
  R[1:6,2]+=[.038,.18,.035,.017,-.095]
 if n=='old':
  R=init*.831+.169*R
  R[:,:2]=a[:2]+(R[:,:2]-R[:,:2].min(0))/np.ptp(R[:,:2],axis=0)*(b-a)[:2]
 P[sel]=R
 for i,r in zip(pts,P):s.p[i]=r
 from profile_fit import fit
 s.p=list(fit(ref,s,n))
 P=np.array(s.p)[pts]
 # Cylindrical height and azimuth on a tiny wrap of painted tonal masses.
 x,y,w,h=rects['l'+mat]
 v=1.-(P[:,2]-a[2])/(b[2]-a[2])
 if n!='pine':
  lit=tint(P,F,n)
  v=.88*np.clip(v,0,1)+.12*lit
 v=np.clip(v,.015,.983)
 if n=='oak':
  v[0]=.826;v[3]=.791
  v[6:12]=.956+.015*np.sin(np.arange(6))
 if n=='pine':
  v=np.clip(v,.005,.986)
  v[:3]=.998
 u=(np.arctan2(P[:,1],P[:,0])/tau+.265)%1
 for i,f in zip(idx,F):
  q=u[f].copy()
  pole=np.flatnonzero(f==np.argmax(P[:,2]))
  if len(pole):q[pole[0]]=q[(pole[0]+1)%3]
  if np.ptp(q)>.5:
   q[q<.5]+=1
   if q.mean()>1:q-=1
  if len(pole):q[pole[0]]=.5*(q[(pole[0]+1)%3]+q[(pole[0]+2)%3])
  q=np.clip(.5+(q-.5)*.615,0.,1.)
  uv=np.stack([q,v[f]],1)
  if abs(np.linalg.det(uv[1:]-uv[:1]))<.0006:
   # Only move the most effective coordinate on the rare pole triangles.
   delta=uv-np.roll(uv,1,axis=0)
   i0=int(np.argmax(np.linalg.norm(delta,axis=1)))
   direction=delta[i0,::-1]*np.array([1,-1])
   step=direction*.001/(direction@direction+1e-8)
   options=np.clip(uv[(i0+1)%3]+np.stack([step,-step]),.004,.996)
   uv[(i0+1)%3]=max(options,key=lambda p:abs((p-uv[i0])@direction))
  uv=([x+pad+.5,y+pad+.5]+uv*[w-11,h-11])/1024
  uv[:,1]=1-uv[:,1]
  s.uv[i]=uv.tolist()
def average_paint(mat,atlas,U,V):
 """Low-frequency cylindrical bake of the actual near surface, in sRGB.
 Splat a small uniform quadrature rule on each face, then convolve with
 a broad gaussian to remove individual leaves and retain lobe shading."""
 import sculpt
 n={'gold':'old','fir':'pine'}.get(mat,mat)
 s=sculpt.build(n)
 select=np.array(s.tags)==mat
 F=np.asarray(s.f)[select]
 T=np.asarray(s.p)[F]
 uv=np.asarray(s.uv)[select]
 area=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)
 uv[:,:,1]=1-uv[:,:,1]
 angles=[];Z=[];C=[];A=[]
 z0={'oak':2.56,'birch':2.835,'old':6.858,'pine':1.33}[n]
 z1=T[:,:,2].max()
 image=np.array(atlas)
 for i in range(10):
  for j in range(10-i):
   coeff=(np.array([i,j,9-i-j])+.42)/10.26
   q=coeff@T
   tx,ty=(coeff@uv*1024).astype(int).T
   angles.append((np.arctan2(q[:,1],q[:,0])/tau+.265)%1)
   Z.append((z1-q[:,2])/(z1-z0))
   C.append(image[ty,tx])
   A.append(area*np.linalg.norm(q[:,:2],axis=1)**1.54)
 u=np.concatenate(angles);v=np.concatenate(Z);c=np.concatenate(C);w=np.concatenate(A)
 # Two matrix products rather than a pixel-by-pixel bake.
 x=((U-.5)/.615+.5)%1.
 ang=np.exp(-(((x.T-u+.5)%1.-.5)/(.021 if n!='old' else .014))**2)
 z=np.exp(-((V-v)/(.034 if n!='pine' else .020))**2)*w
 weights=z@ang.T
 result=np.stack([(z*a)@ang.T for a in c.T],-1)/np.maximum(weights[...,None],1.e-12)
 # Avoid azimuth pinching or empty samples at the two poles.
 if n=='pine':
  dist=np.clip((V-.025)*8,0.,1.)[:,:,None]
  result=result*dist+[103,176,119]*(1-dist)
 t=np.minimum(1,10*np.minimum(V,1-V))[:,:,None]
 band=result.mean(axis=1,keepdims=True)
 combined=band+t*(result-band)*1.18
 return (combined-[45.,113.,96.])*1.19+[44.,112.,95.] if n=='pine' else combined
