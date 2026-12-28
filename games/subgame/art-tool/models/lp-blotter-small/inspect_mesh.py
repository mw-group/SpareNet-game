import numpy as np
from check import read
from mathutils.bvhtree import BVHTree
def examine(n):
 j,items,_=read('out/'+n+'.glb')
 v=np.concatenate([a['v'] for a in items])
 f=[];o=0
 for a in items:
  f.extend(a['f'].astype(int)+o);o+=len(a['v'])
 v,ix=np.unique(v,axis=0,return_inverse=True)
 f=ix.ravel()[np.array(f)]
 A,B,C=v[f].transpose((1,0,2))
 norm=np.cross(B-A,C-A)
 area=np.linalg.norm(norm,axis=1)
 V=np.sum(A*norm)/6
 bvh=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
 pairs=[(i,j) for i,j in bvh.overlap(bvh) if i<j and not set(f[i])&set(f[j])]
 print(n,len(v),'vertices',len(f),'faces, volume',round(V,3),'min area',round(area.min()*.5,6),'intersections',len(pairs))
 for i,j in pairs[:5]:
  print(i,j, np.round(v[f[i]].mean(0),3),np.round(v[f[j]].mean(0),3))
 assert not pairs and area.min()>1e-6 and V>0,n
 edges=[(int(a),int(b)) for a,b,c in f for a,b in ((a,b),(b,c),(c,a))]
 e=set(edges)
 if len(e)!=len(edges) or any((y,x) not in e for x,y in edges):print('bad edges',[(x,y) for x,y in e if (y,x) not in e][:16])
 assert len(e)==len(edges) and all((y,x) in e for x,y in e),n
 # Test distances between non-adjacent elements in the exported geometry.
 from mathutils import Vector as vec,geometry
 vv=list(map(vec,v))
 xyz=v[f]
 lo=xyz.min(1)-.04;hi=xyz.max(1)+.04
 pairs=[]
 for i,p in enumerate(v):
  for j in np.flatnonzero(((lo<p)&(hi>p)).all(1)):
   if i in f[j]:continue
   q=geometry.closest_point_on_tri(vv[i],*[vv[k] for k in f[j]])
   if (q-vv[i]).length<.04:pairs.append((i,j,(q-vv[i]).length))
 if pairs:print('NEAR',len(pairs),sorted(pairs,key=lambda k:k[-1])[:3])

 assert not pairs,n
 unique=np.array([(i,j) for i,j in edges if i<j])
 segments=v[unique]
 lo=segments.min(1)-.04
 hi=segments.max(1)+.04
 for i,(p,q) in enumerate(unique):
  js=np.flatnonzero(((lo[:i]<hi[i]-.04)&(hi[:i]>lo[i]+.04)).all(axis=1))
  if js.size==0:continue
  js=js[~((unique[js]==p)|(unique[js]==q)).any(axis=1)]
  for j in js:
   s,t=unique[j]
   points=geometry.intersect_line_line(vv[p],vv[q],vv[s],vv[t])
   if not points or (points[0]-points[1]).length>=.04:continue
   if all((a-u).dot(a-w)<0 for a,u,w in [(points[0],vv[p],vv[q]),(points[1],vv[s],vv[t])]):
    pairs.append((i,j,(points[0]-points[1]).length))
 assert not pairs,(n,'close edges',pairs[:3])
