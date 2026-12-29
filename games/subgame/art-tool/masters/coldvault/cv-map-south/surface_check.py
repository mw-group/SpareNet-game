"""Geometry tests after splitting by glTF material, UV and normal."""
from collections import defaultdict,Counter
import math
import numpy as np
def surface_check(positions,polys,groups):
 v=np.asarray(positions,dtype=np.float64)
 f=v[np.asarray(polys)]
 results={}
 for label in sorted(set(groups)):
  p=f[np.array(groups)==label]
  pts,idx=np.unique(p.reshape(-1,3),axis=0,return_inverse=True)
  idx=idx.reshape(-1,3)
  assert np.min(np.linalg.norm(p-np.roll(p,1,axis=1),axis=2))>.02995
  edges=Counter((i,j) for tri in idx for i,j in zip(tri,np.roll(tri,-1)))
  assert max(edges.values())==1,label
  seen=set();adj=defaultdict(set)
  for i,j in edges:adj[i].add(j);adj[j].add(i)
  q=[0]
  while q:
   i=q.pop()
   if i not in seen:seen.add(i);q.extend(adj[i])
  assert len(seen)==len(pts),label
  results[label]=len(p)
 # Broad phase tile grid with plane equality and convex polygon separating axes.
 norms=np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0])
 norms/=np.linalg.norm(norms,axis=1)[:,None]
 mi=f.min(1);ma=f.max(1)
 buckets=defaultdict(list)
 for i,tri in enumerate(f):
  most=int(np.argmax(abs(norms[i])))
  n=norms[i]*np.sign(norms[i,most])
  buckets[(*np.round(n,5),round(float(tri[0]@n),5))].append(i)
 def overlap(a,b):
  for tri in [a,b]:
   for i in range(3):
    x,y=tri[i]-tri[i-1];sep=(y,-x)
    p=a@sep;q=b@sep
    if p.min()>=q.max()-2.e-7 or q.min()>=p.max()-2.e-7:return False
  return True
 for ids in buckets.values():
  if len(ids)<2:continue
  plane=int(np.argmax(abs(norms[ids[0]])))
  a=np.delete(mi[ids],plane,1);b=np.delete(ma[ids],plane,1)
  flat=np.delete(f[ids],plane,2)
  for offset in range(0,len(ids),256):
   sl=slice(offset,offset+256)
   c=(a[sl,None,0]<b[None,:,0]-1e-6)&(b[sl,None,0]>a[None,:,0]+1e-6)&(a[sl,None,1]<b[None,:,1]-1e-6)&(b[sl,None,1]>a[None,:,1]+1e-6)
   for i,j in zip(*np.nonzero(c)):
    i+=offset
    if i>j:assert not overlap(flat[i],flat[j]),(groups[ids[i]],groups[ids[j]],f[ids[i]],f[ids[j]])
 return results
if __name__=='__main__':
 from studio import generate,build
 pos=[];tr=[];gr=[]
 for name,g in generate().items():
  vert,t=build(g);tr.extend([[a+len(pos) for a in f] for f,*_ in t]);pos+=vert;gr+=[name]*len(t)
 print(surface_check(pos,tr,gr))
