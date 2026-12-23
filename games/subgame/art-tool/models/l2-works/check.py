from geom import *
from mathutils.bvhtree import BVHTree
def audit(m):
 p=m.xyz;t=m.tris
 bvh=BVHTree.FromPolygons(p,t,all_triangles=True)
 overlaps=bvh.overlap(bvh)
 a=t.copy()
 parent=list(range(len(p)))
 def find(i):
  while i!=parent[i]:i=parent[i]
  return i
 for i,j,k in t:
  parent[find(i)]=parent[find(j)]=find(k)
 flat=[find(v) for v in range(len(p))]
 intra=[(i,j) for i,j in overlaps if i<j and not set(t[i])&set(t[j]) and flat[t[i,0]]==flat[t[j,0]]]
 if intra: print('self',m.name,len(intra),[(m.keys[i],m.keys[j],p[t[i]].mean(0).round(2).tolist()) for i,j in intra[:14]])
 for i,j in intra[:3]:print(i,j,p[t[i]],p[t[j]])
def parallel(m):
 # Test near-coplanar positive-area overlaps on same-facing triangle pairs.
 tris=m.xyz[m.tris]
 n=np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0])
 n/=np.linalg.norm(n,axis=1,keepdims=True)
 near=np.triu(n@n.T>.984,1)
 lo=tris.min(1);hi=tris.max(1)
 for u,v in zip(lo.T,hi.T):
  w=(u[:,None]-v[None,:])<.01;near&=w&w.T
 found=[]
 for i,j in zip(*np.nonzero(near)):
  p,q=tris[i],tris[j]
  if max(abs((q-p[0])@n[i]))>.01 or max(abs((p-q[0])@n[j]))>.01:continue
  axes=np.cross(n[i],np.r_[np.roll(p,1,0)-p,np.roll(q,1,0)-q])
  axes/=np.linalg.norm(axes,axis=1,keepdims=True)
  sa=p@axes.T;sb=q@axes.T
  if min(np.minimum(sa.max(0),sb.max(0))-np.maximum(sa.min(0),sb.min(0)))>.00005:found.append((int(i),int(j),m.keys[i],m.keys[j],p.mean(0).round(2).tolist()))
 if found:print('parallel',m.name,len(found),found[:9])
def visibility(m):
 t=m.tris;p=m.xyz;points=p[t]
 bvh=BVHTree.FromPolygons(p,t,all_triangles=True)
 rot=np.arange(242)*2.399963
 z=np.linspace(-.9999,.9999,242)
 directions=np.column_stack((np.cos(rot)*np.sqrt(1-z*z),np.sin(rot)*np.sqrt(1-z*z),z))
 hidden=[]
 for i,tri in enumerate(points):
  normal=unit(np.cross(tri[1]-tri[0],tri[2]-tri[0]))
  visible=False
  for seed in [tri.mean(0),*(tri*.996+tri.mean(0)*.004),*((tri+np.roll(tri,1,axis=0))*.499+.002*tri.mean(0))]:
   origin=seed+normal*.00004
   for d in [normal,*directions[directions@normal>.008]]:
    if bvh.ray_cast(origin,d)[0] is None:
     visible=True;break
   if visible:break
  if not visible:hidden.append((i,m.keys[i],tri.mean(0).round(2).tolist()))
 if hidden:print('Buried triangles',m.name,len(hidden))
 return [i for i,k,x in hidden]
