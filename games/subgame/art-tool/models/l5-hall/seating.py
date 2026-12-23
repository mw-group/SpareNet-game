"""Seat a folded letter or leaf on the bramble by a linear sweep in street depth."""
import numpy as np
def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def enter(p,q):
 # p and q are corresponding candidate triangles in x, height, depth
 a=q[:,0,None];b=q[:,1,None]-a;c=q[:,2,None]-a
 den=cross(b,c)
 u=cross(p-a,c)/np.where(abs(den)>1e-10,den,1.)
 v=cross(b,p-a)/np.where(abs(den)>1e-10,den,1.)
 good=(abs(den)>1e-10)&(u>=-1e-7)&(v>=-1e-7)&(u+v<=1.0000001)
 return (a[...,2]+u*b[...,2]+v*c[...,2]-p[...,2])[good]
def sweep(p,q):
 a=p[:,:,None];b=np.roll(a,-1,axis=1)-a
 c=q[:,None];d=np.roll(c,-1,axis=2)-c
 den=cross(b,d);valid=abs(den)>1e-10
 u=cross(c-a,d)/np.where(valid,den,1.)
 v=cross(c-a,b)/np.where(valid,den,1.)
 good=valid&(u>=-1e-7)&(u<=1.0000001)&(v>=-1e-7)&(v<=1.0000001)
 return (c[...,2]+v*d[...,2]-a[...,2]-u*b[...,2])[good]
def place(m,me,ind):
 v=np.array(m.v)[:,[0,2,1]]
 if m.name=='front':
  # each of the four rear socket loops sits on a curved voussoir
  for i,(x,h,y) in enumerate(v):
   if abs(y-2.30)<1e-5 and 5.209<h<5.337:
    support=v[ind[(ind<i-4).all(1)]]
    depths=enter(np.broadcast_to(v[i],(len(support),1,3)),support)
    gap=depths[(depths>-.001)&(depths<.08)]
    if len(gap):v[i,2]+=gap.max()+.0003
    else:v[i,2]+=.0003
 for start,end in m.attachments:
  target=np.where((ind>=start).all(1)&(ind<end).all(1))[0]
  support=np.where((ind<start).all(1))[0]
  p=v[ind[target]];q=v[ind[support]]
  close=(p[:,None,:,:2].max(2)>=q[None,:,:,:2].min(2))&(p[:,None,:,:2].min(2)<=q[None,:,:,:2].max(2))
  i,j=np.where(close.all(2));p=p[i];q=q[j]
  delta=np.concatenate([enter(p,q),-enter(q,p),sweep(p,q)])
  if len(delta):
   shift=delta.max()+.0003
   v[start:end,2]+=shift
 m.v=v[:,[0,2,1]].tolist()
 me.vertices.foreach_set('co',np.array(v[:,[0,2,1]]*[1,-1,1],dtype='f').ravel())
 me.update()
