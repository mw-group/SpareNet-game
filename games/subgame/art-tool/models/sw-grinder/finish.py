import numpy as np
from movement import *
from publish import stacked
from mathutils.bvhtree import BVHTree
from collections import defaultdict,Counter
def polish(m,verbose=False):
 # Fair the inside of bent joints in several poses, with shared control points.
 neighbours=defaultdict(set)
 for f in m.F:
  for j in f:neighbours[j].update(set(f)-{j})
 weights=np.array([[w.get(n,0) for n in names] for w in m.W])
 def mat(p):return (weights@stacked(p).reshape(len(names),16)).reshape(-1,4,4)
 rest=np.linalg.inv(mat(base))
 def basis(n,t):return (mat(motion(n,t)[0])@rest if n else rest)[:,:3]
 contexts=[('talk',0),(None,0),('stay',151),('gives',16),('gives',36),('talk2',66),('flinch',10),('flinch',2),('flinch',3),('stay2',0),('stay2',22),('stay',145),('stay',144),('gives',21),('gives',20),('gives',23)]
 U=[basis(n,t) for n,t in contexts]
 F=np.array(m.F)
 v=np.array(m.V)
 initial=v.copy()
 for it in range(18):
  adj=np.zeros_like(v);wt=np.zeros(len(v))
  for B,(n,t) in zip(U,contexts):
   points=np.einsum('ijk,ik->ij',B[:,:,:3],v)+B[:,:,3]
   b=BVHTree.FromPolygons(points.tolist(),m.F,all_triangles=True)
   hits=[(i,j) for i,j in b.overlap(b) if i<j and not set(m.F[i])&set(m.F[j])]
   if it in (0,17) and verbose:print('relax',it,n,t,len(hits),Counter((m.tags[i],m.tags[j]) for i,j in hits).most_common(6))
   if not hits:continue
   zone=set()
   for i,j in hits:
    for h in [i,j]:
     tag=m.tags[h]
     if tag.startswith(('digit','hand','thumb','end','face','knot','tie','lock','rag','skirt','seat')):continue
     if tag in ['neck','throat']:continue
     zone.update(m.F[h])
   for i in zone:
    if max(weights[i,names.index(k)] for k in ['head','handL','handR'])>.85:continue
    d=points[list(neighbours[i])].mean(axis=0)-points[i]
    adj[i]+=np.linalg.solve(B[i,:,:3],d)
    wt[i]+=1
  if not wt.any():break
  v+=.32*adj/np.maximum(1,wt[:,None])
  step=v-initial
  v=initial+step/np.maximum(1,np.linalg.norm(step,axis=1)[:,None]/42)
 m.V=list(v)
