from mathutils.bvhtree import BVHTree
import numpy as np
from core import pt
def inspect(m):
 f=m.faces
 vert={};idx=[[vert.setdefault(pt(v),len(vert)) for v in p] for _,p,uv in f]
 tree=BVHTree.FromPolygons(list(vert),idx,all_triangles=True)
 over=[(i,j) for i,j in tree.overlap(tree) if i<j and set(idx[i]).isdisjoint(idx[j])]
 vs=np.array([p for k,p,uv in f])
 uv=np.array([t for k,p,t in f])
 v=vs[:,1]-vs[:,0];w=vs[:,2]-vs[:,0]
 ar=np.linalg.norm(np.cross(v,w),axis=1)*.5
 u=uv[:,1]-uv[:,0];t=uv[:,2]-uv[:,0]
 texelarea=abs(u[:,0]*t[:,1]-t[:,0]*u[:,1])*524288
 print(m.name,'overlaps',len(over),'min area',round(ar.min(),9),'zero uv',sum(texelarea<.00001),'low density',sum(texelarea<ar*100))
 print('detail',[(i,j,vs[i].mean(0).round(4).tolist(),vs[j].mean(0).round(4).tolist()) for i,j in over[:8]])
 if over:
  with open('tmp/'+m.name+'-collision','w') as file:
   for i,j in over:print(i,j,vs[i].round(5).tolist(),vs[j].round(5).tolist(),file=file)
 assert not over and ar.min()>1e-9 and texelarea.min()>1e-6
def proximity(m):
 faces=m.faces
 pts={};idx=[[pts.setdefault(pt(v),len(pts)) for v in p] for _,p,uv in faces]
 tree=BVHTree.FromPolygons(list(pts),idx,all_triangles=True)
 from mathutils import Vector
 v=np.array([p for k,p,uv in faces])
 n=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
 n/=np.linalg.norm(n,axis=1)[:,None]
 pairs=set()
 for i,(p,a) in enumerate(zip(v,n)):
  for c in [p.mean(0),*(.9*p+.1*p.mean(0))]:
   for r in (-1,1):
    hit,h,j,dist=tree.ray_cast(Vector(c+a*r*.00001),Vector(a*r),.005)
    if j not in (None,i) and h.dot(Vector(a))>.5 and not set(idx[i]).intersection(idx[j]):pairs.add((i,j,round(dist,4)))
 print(m.name,'close',len(pairs),sorted(pairs)[:6])
 if pairs:
  with open('tmp/'+m.name+'-close','w') as fp:
   for i,j,d in sorted(pairs):print(i,j,d,v[i].round(5).tolist(),v[j].round(5).tolist(),file=fp)
 assert not pairs
