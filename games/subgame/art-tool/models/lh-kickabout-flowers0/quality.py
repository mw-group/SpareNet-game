import sculpt
from mathutils.bvhtree import BVHTree
def quality(mesh):
 p=[v.co*1000 for v in mesh.vertices]
 ts=mesh.loop_triangles;faces=[tuple(t.vertices) for t in ts]
 tree=BVHTree.FromPolygons(p,faces,all_triangles=True)
 ds=[]
 for i,v in enumerate(p):
  for hit,n,j,d in tree.find_nearest_range(v,4):
   if i in faces[j]:continue
   if d<4:
    dot=n.dot(mesh.vertices[i].normal)
    ds.append((round(d,2),tuple(map(round,v)),sculpt.F[ts[j].polygon_index][0],round(dot,2),[tuple(map(round,p[u])) for u in faces[j]]))
 print('Below 4mm',len(ds),sorted(ds)[:20])
 assert not ds
 print('area',min(t.area for t in ts)*1e6,'angle check',len([t for t in ts if all(mesh.vertices[i].normal.dot(t.normal)<0 for i in t.vertices)]))
 for t in ts:
  if all(mesh.vertices[i].normal.dot(t.normal)<0 for i in t.vertices):print('rev',sculpt.F[t.polygon_index][0],[tuple(map(round,p[i])) for i in t.vertices])
quality(mesh)
def near_edges(mesh):
 import numpy as np
 p=np.array([v.co*1000 for v in mesh.vertices])
 t=np.array([list(tri.vertices) for tri in mesh.loop_triangles])
 e=np.unique(np.sort(np.vstack([t[:,[i-1,i]] for i in range(3)]),axis=1),axis=0)
 origin=p[e[:,0]]
 end=p[e[:,1]]
 lo=np.minimum(origin,end)
 hi=np.maximum(origin,end)
 o=np.argsort(lo[:,2])
 lo,hi,e=lo[o],hi[o],e[o]
 pairs=[]
 for i,(q,r) in enumerate(e):
  j=np.searchsorted(lo[:,2],hi[i,2]+4.001)
  inds=np.arange(i+1,j)
  ids=inds[((hi[inds,:2]+4>=lo[i,:2])&(lo[inds,:2]-4<=hi[i,:2])).all(1)&((e[inds]!=q)&(e[inds]!=r)).all(1)]
  pairs.extend((i,int(k)) for k in ids)
 u,v=np.array(pairs).T
 a,b=p[e[u,0]],p[e[u,1]]
 c,d=p[e[v,0]],p[e[v,1]]
 R,S=b-a,d-c
 n=np.cross(R,S)
 dot=lambda a,b:np.einsum('ij,ij->i',a,b)
 k=np.maximum(1e-12,dot(n,n));aa=dot(np.cross(c-a,S),n)/k;bb=dot(np.cross(c-a,R),n)/k
 distance=np.abs(dot(c-a,n))/np.sqrt(k)
 valid=np.where((distance<4)&(aa>=0)&(aa<=1)&(bb>=0)&(bb<=1))[0]
 print('nearby edges',len(valid))
 assert not len(valid)
 lengths=np.linalg.norm(d-c,axis=1)
 print('Min edge',np.linalg.norm(end-origin,axis=1).min())
 assert np.linalg.norm(end-origin,axis=1).min()>=8
 for i in valid[:9]:print(round(distance[i],2),[tuple(map(round,x)) for x in (a[i],b[i],c[i],d[i])])
near_edges(mesh)
