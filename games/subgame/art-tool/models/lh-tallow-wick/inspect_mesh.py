from sculpt import *
from collections import Counter
from mathutils.bvhtree import BVHTree
def check(positions,detail=False):
 pts=np.array(positions)
 edges=Counter(tuple(sorted((vs[i-1],vs[i]))) for vs in F for i in range(3))
 if detail:
  print("open",[(e,n) for e,n in edges.items() if n!=2][:6])
  small=sorted((np.linalg.norm(pts[i]-pts[j]),(i,j)) for i,j in edges)
  print('shortest',float(small[0][0]),'under 8',sum(1 for d,ij in small if d<8))
  print('height',pts[:,2].min(),pts[:,2].max())
 b=BVHTree.FromPolygons(pts,F,all_triangles=True)
 ov=[(i,j) for i,j in b.overlap(b) if i<j and set(F[i]).isdisjoint(F[j])]
 if ov:
  print('intersections',len(ov),Counter((PART[i],PART[j]) for i,j in ov))
  if detail:
   for i,j in ov[:24]:print(i,j,F[i],F[j],pts[F[i]].mean(0).round(1),pts[F[j]].mean(0).round(1))
 return ov
def clearance(me):
 from mathutils import Vector
 from mathutils.geometry import closest_point_on_tri
 fs=[list(f.vertices) for f in me.polygons]
 tr=np.array(fs)
 pp=np.array(V)[tr]
 normals=np.array([p.normal for p in me.polygons])
 lo=pp.min(1);hi=pp.max(1)+6.0
 m=np.triu(np.ones((len(fs),len(fs)),bool),1)
 for k in range(3):
  test=lo[:,None,k]<hi[None,:,k];m&=test&test.T
 pairs=np.array([(i,j) for i,j in zip(*np.nonzero(m)) if set(fs[i]).isdisjoint(fs[j])])
 A,B=pp[pairs.T]
 near=np.maximum(A.min(1)-B.max(1),B.min(1)-A.max(1)).max(1)<6.0
 pairs=pairs[near]
 A,B=pp[pairs.T]
 def batchdot(x,y):return np.sum(x*y,axis=-1)
 # Closest points between edges whose projections lie on both segments
 u=(np.roll(A,1,axis=1)-A)[:,:,None,:]
 v=(np.roll(B,1,axis=1)-B)[:,None,:,:]
 sep=A[:,:,None,:]-B[:,None,:,:]
 a=batchdot(u,u);b=batchdot(u,v);c=batchdot(v,v)
 d=batchdot(u,sep);e=batchdot(v,sep)
 denom=np.maximum(a*c-b*b,1.e-12)
 s=(b*e-c*d)/denom;t=(a*e-b*d)/denom
 diff=sep+s[...,None]*u-t[...,None]*v
 ds=np.where((s>0)&(s<1)&(t>0)&(t<1),np.linalg.norm(diff,axis=-1),np.inf).min((1,2))
 coords=[Vector(v) for v in V]
 for ix,(i,j) in enumerate(pairs):
  for n,m in [(i,j),(j,i)]:
   x,y,z=[coords[a] for a in fs[m]]
   for vi in fs[n]:
    p=coords[vi]
    ds[ix]=min(ds[ix],(p-closest_point_on_tri(p,x,y,z)).length)
 dots=batchdot(*normals[pairs.T])
 ids=np.flatnonzero((ds<4))
 print('close pairs',len(ids),'min',ds.min())
 for k in ids[:15]:
  i,j=pairs[k];print(PART[i],PART[j],round(float(ds[k]),2),round(float(dots[k]),2),fs[i],fs[j])
 return float(ds.min()) if len(ds) else 4.01
def margins(uv):
 # Connected charts in the unsplit atlas, including inlays
 uv=np.round(uv,3)
 adj={};edges=Counter()
 for t in uv:
  pts=[tuple(v) for v in t]
  for i in range(3):
   adj.setdefault(pts[i],set()).update(pts)
   edges[tuple(sorted([pts[i],pts[i-1]]))]+=1
 chart={};n=0
 while adj:
  n+=1;q={next(iter(adj))}
  while q:
   k=q.pop();chart[k]=n;q.update(adj.pop(k,set()))
 edge=[e for e,m in edges.items() if m==1]
 g=np.array([chart[a] for a,b in edge])
 a,b=np.array(edge,dtype=float).transpose(1,0,2)
 ab=b-a;step=(a[:,None,:]-a[None,:,:])
 t=np.clip(np.sum(step*ab,axis=-1)/np.sum(ab*ab,axis=-1),0,1)
 ds=np.linalg.norm(step-t[...,None]*ab,axis=-1)
 ds[g[:,None]==g[None,:]]=1.e6
 print(n,'charts min distance',ds.min())
 return ds.min()
