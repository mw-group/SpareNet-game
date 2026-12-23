"""Constrained UV relaxation, in pixels. Maintain the painting's framing and
shared seams, redistribute texel area at the ground and in tight folds."""
import numpy as np
from layout import rects,pad
def adjust(s):
 if s.name.endswith('-far'):return
 uv=np.array(s.uv)*1024
 uv[...,1]=1024-uv[...,1]
 T=np.asarray(s.p)[s.f]
 area=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)
 goal=area*100.25**2
 # The giant roses are always far overhead and use the entire rose swatch.
 if s.name=='briar':
  goal[(T[:,:,2].min(1)>5.8)&np.isin(s.tags,['rose','leaf'])]=0.
 for tag in dict.fromkeys(s.tags):
  take=np.array(s.tags)==tag
  target=goal[take]
  U=uv[take]
  if np.all(abs(np.linalg.det(U[:,1:]-U[:,:1]))>=target):continue
  x,y,w,h=rects[tag]
  a=np.array([x,y])+pad+.5
  b=np.array([x+w,y+h])-pad-.5
  if tag=='shade':
   D=abs(np.linalg.det(U[:,1:]-U[:,:1]))
   for i in np.flatnonzero(D<target):
    # The reverse of the mail counter and the sign.
    U[i]=a+(b-a)*np.array([[0,1],[1,1],[.5,0]])
   uv[take]=U
   continue
  keys,inv=np.unique(np.dstack((np.array(s.f)[take],U)).reshape(-1,3),axis=0,return_inverse=True)
  V=keys[:,1:].copy();F=inv.reshape(-1,3)
  sign=np.where(np.linalg.det(U[:,1:]-U[:,:1])<0,-1,1)
  for j in range(90):
   V0=V[F]
   det=np.linalg.det(V0[:,1:]-V0[:,:1])
   slack=target-sign*det
   bad=slack>.01
   if not bad.any():break
   q=V0[bad]
   direction=(np.roll(q,-1,1)-np.roll(q,1,1))[:,:,[1,0]]*[1,-1]
   direction*=sign[bad,None,None]
   # Do not push corners out into the UV gutter.
   direction[((q>=b-.01)&(direction>0))|((q<=a+.01)&(direction<0))]=0
   r=slack[bad]/np.maximum(.00001,(direction**2).sum((1,2)))
   force=direction*r[:,None,None]
   dv=np.zeros_like(V)
   np.add.at(dv,F[bad].ravel(),force.reshape(-1,2))
   V=np.clip(V+.89*np.clip(dv,-3.,3.)/np.maximum(1,np.bincount(F[bad].ravel(),minlength=len(V)))[:,None],a,b)
  U=V[F]
  D=np.linalg.det(U[:,1:]-U[:,:1])
  for i in np.flatnonzero((D*sign)<target*.997):
   # Highly pinned rectangles at a texture border. Keep both ends of
   # the shared diagonal and move just the cheaper corner where possible.
   pts=U[i].copy();det=D[i];cost=1e12
   for k in range(3):
    p=pts[k-1];q=pts[k-2];e=q-p
    cross=np.array([e[1],-e[0]])*sign[i]
    X=pts[k]
    for dest in [X+cross*(target[i]-sign[i]*det)/(cross@cross+1.e-9),np.where(cross>=0,b,a)]:
     dest=np.clip(dest,a,b)
     gain=cross@(dest-X)
     if gain<target[i]-sign[i]*det-.001:continue
     new=pts.copy()
     new[k]=X+(dest-X)*min(1.,(target[i]-sign[i]*det)/max(.001,gain))
     d=np.linalg.norm(new-pts)
     if d<cost:cost=d;U[i]=new
  if tag=='thorn':
   for i in np.flatnonzero(abs(np.linalg.det(U[:,1:]-U[:,:1]))<target*.998):
    corner=U[i,:,1].argmin()
    frac=target[i]/np.prod(b-a)
    U[i]=np.roll(a+(b-a)*np.array([[.5,.999-frac],[.0,1.],[1.,1.]]),corner,axis=0)
  uv[take]=U
 uv[...,1]=1024-uv[...,1]
 s.uv=(uv/1024).tolist()
