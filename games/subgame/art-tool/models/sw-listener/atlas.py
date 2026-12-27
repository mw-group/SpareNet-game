import numpy as np
from review import orient,normals
import sculpture as s
from collections import defaultdict
# atlas bounds from bottom left. Negative sign in rotation column swaps axes.
rects=dict(front=(5,5,525,539),back=(537,5,775,301),ear=(787,5,1019,349),
 earback=(537,313,680,498),tragus=(537,510,680,539),
 skull=(5,551,390,754),arm=(402,551,883,716,1),
 leg=(5,766,471,935,1),cloth=(483,728,752,896,1),
 hand=(765,728,954,840),finger=(966,728,1019,840),
 neck=(692,362,891,442),felt=(692,454,892,539),
 rim0=(5,948,449,978),rim1=(5,990,449,1019),rim2=(463,948,907,978),rim3=(463,990,907,1019),
 crown=(904,361,1019,437),sole=(904,449,1019,539),hem=(895,551,1019,641),nail=(895,653,954,716),thumb=(766,853,865,932),pad=(919,948,1003,1019))
def area(t):
 a,b,c=t.transpose(1,0,2);u=b-a;v=c-a;return u[:,0]*v[:,1]-v[:,0]*u[:,1]
def build():
 F=np.array(s.F);P=np.array(s.V);U=np.array(s.UV);tags=np.array(s.tags)
 flip=orient(P,F)
 F[flip]=F[flip,::-1];U[flip]=U[flip,::-1]
 # Collapse interior edges only, scoring the change in dihedral angle, plane
 # distance and chart distortion. Keep high-curvature and moving landmarks.
 def decimate():
  nonlocal F,U,tags
  coords=defaultdict(set)
  for f,u,n in zip(F,U,tags):
   for i,q in zip(f,u):coords[i].add((n,tuple(q)))
  support={i for i,z in coords.items() if len(z)==1 and list(z)[0][0] in ('front','skull','arm','leg','felt','neck','cloth')}
  done=set()
  def costs():
   a,b,c=P[F].transpose(1,0,2)
   n=np.cross(b-a,c-a);n=n/np.maximum(1e-8,np.linalg.norm(n,axis=1))[:,None]
   Q=np.zeros((len(P),3,3))
   for col in F.T:np.add.at(Q,col,n[:,:,None]*n[:,None,:])
   A=F.flatten();B=np.roll(F,-1,axis=1).flatten();E=P[A]-P[B]
   cost=np.einsum('ij,ijk,ik->i',E,Q[A],E)+.001*(E**2).sum(1)
   return A,B,cost
  while len(F)>2598:
   A,B,cost=costs()
   mod=np.array([.14 if 'wall' in q else 12 if 'head' in q else 60 if 'sleeve' in q or 'drape' in q else 1 for q in s.names])
   order=np.argsort(cost*mod[A])
   touched=set();num=0
   for k in order:
    i,j=A[k],B[k]
    if i not in support or i in touched or j in touched:continue
    ids=np.where((F==i).any(1))[0];idx=ids[(F[ids]!=j).all(1)]
    if len(ids)-len(idx)!=2:continue
    uvj=U[k//3,(k%3+1)%3]
    ff=F[idx].copy();uv=U[idx].copy();uv[ff==i]=uvj;ff[ff==i]=j
    if np.any(area(uv)/area(U[idx])<.18):continue
    def nn(f):
     a,b,c=P[f].transpose(1,0,2)
     n=np.cross(b-a,c-a);return n/np.maximum(1e-8,np.linalg.norm(n,axis=1))[:,None]
    if np.min((nn(F[idx])*nn(ff)).sum(1))<.85:continue
    if len(set(F[ids].flat)&set(F[(F==j).any(1)].flat))>4:continue
    touched.update(F[ids].flat)
    F[idx]=ff;U[idx]=uv
    F[np.setdiff1d(ids,idx)]=-1;support.remove(i);num+=1
    if len(F)-2*num<=2598:break
   valid=F[:,0]!=-1
   F=F[valid];tags=tags[valid];U=U[valid]
   if not num:raise ValueError('budget')
 decimate()
 ids,inv=np.unique(F.flatten(),return_inverse=True)
 return P[ids],inv.reshape(-1,3),U,tags,[s.W[i] for i in ids],[s.names[i] for i in ids]
P,F,U,tags,W,names=build()
N=normals(P,F)
UV=np.empty_like(U)
for n,r in rects.items():
 a,b,c,d=r[:4]
 t=U[tags==n]
 if len(r)>4:t=t[:,:,::-1]
 UV[tags==n]=t*[c-a,d-b]+[a,b]
if __name__=='__main__':
 from review import issues
 print(len(P),len(F),sum(abs(area(UV)))/2/1024**2)
 issues(P,F,tags,names,True)
 print('extents',P.min(0),P.max(0))
