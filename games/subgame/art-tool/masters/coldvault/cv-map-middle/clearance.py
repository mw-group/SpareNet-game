"""Find intersections between fittings and bays. Used with make.py -- cache inspect."""
import fit,geo,numpy as np,master
from mathutils.bvhtree import BVHTree
from collections import Counter
def run():
 aa=fit.build()
 geo.build()
 pairs=[]
 for r,pieces in aa.items():
  L=[geo.arrays(geo.data[r])]+pieces
  l=np.array([v.min(0) for v,*_ in L]);h=np.array([v.max(0) for v,*_ in L]);c=(l+h)*.5
  def desc(i):
   if i==0:return 'shell'
   return '%d %s ('%(i-1,L[i][-1][0][-1])+' '.join('%.2f'%q for q in c[i])+')'
  trees=[BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True) for v,t,*_ in L]
  for j in range(len(L)):
   for k in np.where((np.minimum(h[j],h[:j])-np.maximum(l[j],l[:j])>.002).all(axis=1))[0]:
    hits=trees[j].overlap(trees[k])
    if hits:
     if k==0:
      v,t,u,m=L[k];tags=Counter(m[q][2] for _,q in hits)
      # Boundary returns on their mounting wall are deliberate
      spans=np.ptp(np.vstack([v[t[q]] for _,q in hits]),axis=0)
      if min(spans)<1e-4 and any(abs(e-l[j,k])<.002 or abs(e-h[j,k])<.002 for k,e in enumerate(v[t[hits[0][1],0]])):continue
      pairs.append((r,desc(j),str(tags)))
     else:pairs.append((r,desc(j),desc(k)))
 open('tmp/pairs','w').writelines(' '.join(i)+'\n' for i in pairs)
 print(len(pairs),'pairs',flush=True)
