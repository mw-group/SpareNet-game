from anim import *
import sculpt as m
from collections import Counter,defaultdict
J=np.zeros((len(m.P),len(names)))
for i,w in enumerate(m.W):
 for k,v in w.items():J[i,names.index(k)]=v
ii,jj=np.where(J)
def pose(T):
 D=np.zeros_like(m.P)
 np.add.at(D,ii,((T[jj]@np.column_stack([m.P[ii]*.001,np.ones(len(ii))])[...,None])[:,:3,0]*1000)*J[ii,jj,None])
 return D
def inters(p):
 from mathutils.bvhtree import BVHTree
 tree=BVHTree.FromPolygons(p.tolist(),m.tris.tolist(),all_triangles=True)
 return [(i,j) for i,j in tree.overlap(tree) if i<j and not (set(m.F[i][1])&set(m.F[j][1]))]
def report():
 c=Counter();c1=Counter()
 def kind(i,j):
  return ' '.join(sorted([m.F[i][0],m.F[j][0]]))
 s=inters(m.P)
 print('rest',len(s),Counter(kind(i,j) for i,j in s))
 for i,j in s[::max(1,len(s)//35)]:print(i,j,kind(i,j),m.P[m.tris[[i,j]]].mean(axis=1).round().astype(int).tolist())
 for a,ts in A.items():
  ca=Counter()
  for fi,t in enumerate(ts):
   p=pose(t)
   vals=Counter(kind(i,j) for i,j in inters(p))
   ca.update(vals);c1.update(vals.keys())
  print(a,ca.most_common(9))
  c.update(ca)
 print('frames',c1)
 features={'face','lips','teeth','tongue'}
 internal={k:v for k,v in c1.items() if set(k.split())<=features}
 print('Internal face contacts across',sum(map(len,A.values())),'samples',internal)
 assert not s and not internal
 head_contact_example()
def diagnose(a,fi):
 p=pose(A[a][fi])
 for ka,kb in [('leg.L','leg.L'),('arm.L','arm.L'),('coat','leg.L'),('coat','scarf'),('arm.L','tab'),('arm.L','coat'),('lips','tongue')]:
  pairs=[(i,j) for i,j in inters(p) if (m.F[i][0],m.F[j][0])==(ka,kb)]
  if not pairs:continue
  vals=m.tris[np.array(pairs)].reshape(-1)
  print(ka,kb,len(pairs),*[np.round(ar).astype(int).tolist() for ar in [m.P[vals].min(0),m.P[vals].max(0),p[vals].min(0),p[vals].max(0)]])
def clearance():
 from mathutils.bvhtree import BVHTree
 from mathutils import Vector
 tree=BVHTree.FromPolygons(m.P.tolist(),m.tris.tolist(),all_triangles=True)
 fail=[]
 for j,p in enumerate(m.P):
  for pt,no,ix,di in tree.find_nearest_range(Vector(p),6):
   if j in m.tris[ix]:continue
   q=m.tris[ix];n=m.N[j]
   if any(tuple(sorted([j,l])) in m.edges for l in q):continue
   if n@np.array(no)>.5:fail.append((j,m.F[ix][0],round(di,1),p.round().astype(int).tolist()))
 print('close rest',len(fail),fail[:28])
 assert not fail


def head_contact_example():
 # Recheck the deepest observed arm/head contact against both surfaces.
 # For this point all six axis rays leave the head through outward faces.
 from mathutils.bvhtree import BVHTree
 from mathutils import Vector
 keys={'face','lips','teeth','tongue','back','sail','lop','pom','knot'}
 ids=[i for i,(k,q,u) in enumerate(m.F) if k in keys]
 T=A['glad'][5]
 current=pose(T)
 old=np.empty_like(current)
 for i,(xyz,weights) in enumerate(zip(m.original_surface,m.original_weights)):
  old[i]=sum(w*(T[names.index(k)]@[*xyz,1000])[:3] for k,w in weights.items())/sum(weights.values())
 for title,p in [('original',old),('revised',current)]:
  tree=BVHTree.FromPolygons(p.tolist(),m.tris[ids].tolist(),all_triangles=True)
  point=Vector(p[2187])
  assert 2187 in m.data['arm.L']
  for d in np.vstack((np.eye(3),-np.eye(3))):
   _,normal,idx,_=tree.ray_cast(point,Vector(d))
   assert idx is not None and normal.dot(Vector(d))>0
  q,n,i,dist=tree.find_nearest(point)
  print(title,'glad 05, left upper arm to',m.F[ids[i]][0],round(dist,1),'mm inside')
