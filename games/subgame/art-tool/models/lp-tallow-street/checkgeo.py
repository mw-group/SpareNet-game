import mathutils,bpy
from mathutils.bvhtree import BVHTree
from collections import Counter,defaultdict
import numpy as np
def geo(nm):
 for ob in bpy.context.scene.objects:
  me=ob.data
  me.calc_loop_triangles()
  v=[tuple(x.co) for x in me.vertices]
  F=[list(f.vertices) for f in me.loop_triangles]
  vf=np.array(v)[F]
  bs=BVHTree.FromPolygons(v,F,all_triangles=True)
  edges=Counter()
  for face in F:
   for x,y in zip(face,face[1:]+face[:1]):edges[x,y]+=1
  bad={e for e,c in edges.items() if c!=1 or edges[e[::-1]]!=1}
  lam=[e for e in bad if edges[e]>1]
  overlap=[(i,j) for i,j in bs.overlap(bs) if i<j and set(F[i]).isdisjoint(F[j])]
  deg=sum(f.area<1e-8 for f in me.loop_triangles)
  pp=defaultdict(set)
  for i,j in overlap:
   pp[tuple(vf[i].mean(0).round(1).tolist())].add(i)
  print(nm,ob.name,'edges',len(bad),len(lam),'intersections',len(overlap),'zero',deg,'bad normals',sum(v.normal.length<.98 for v in me.vertices))
  if overlap:print(sorted([(len(val),k) for k,val in pp.items()],reverse=True)[:20])
  if overlap:
   for i,j in overlap[:3]:print(i,j,vf[i].round(4),vf[j].round(4))
  if lam:print('BAD winding',[(np.array(v[i]).round(3).tolist(),np.array(v[j]).round(3).tolist()) for i,j in lam[:3]])
  assert not (deg or lam or overlap),nm
def cross():
 from itertools import combinations
 def surf(ob):
  # Test separate materials together, ignoring stitched boundary vertices.
  mesh=ob.data
  mesh.calc_loop_triangles()
  pts=[tuple(v.co) for v in mesh.vertices]
  fl=[list(f.vertices) for f in mesh.loop_triangles]
  return BVHTree.FromPolygons(pts,fl,all_triangles=True),[set(pts[i] for i in t) for t in fl]
 for a,b in combinations(bpy.context.scene.objects,2):
  x,u=surf(a);y,v=surf(b)
  crosses=[(i,j) for i,j in x.overlap(y) if u[i].isdisjoint(v[j])]
  assert not crosses,(a.name,b.name,len(crosses))
def clearance(nm):
 # Sample both directions on disconnected surfaces. Ignore adjacent triangle fans.
 from mathutils import Vector
 v=[];f=[];n=[]
 for ob in bpy.context.scene.objects:
  mesh=ob.data
  start=len(v)
  v.extend(tuple(x.co) for x in mesh.vertices)
  f.extend([[start+j for j in t.vertices] for t in mesh.loop_triangles])
  n.extend(t.normal.copy() for t in mesh.loop_triangles)
 bs=BVHTree.FromPolygons(v,f,all_triangles=True)
 bad=[]
 for i,tri in enumerate(f):
  a,b,c=[Vector(v[q]) for q in tri]
  for pt in [(a+b+c)/3, .8*a+.1*(b+c),.8*b+.1*(a+c),.8*c+.1*(a+b)]:
   for d in [n[i],-n[i]]:
    hit,nor,j,dist=bs.ray_cast(pt+d*.00001,d,.00499)
    if hit is not None and j!=i and n[i].dot(n[j])>.85 and set(f[i]).isdisjoint(f[j]):
     bad.append((i,j,dist*1000,tuple(round(x,4) for x in pt)))
 print(nm,'clearance samples <5mm',len(bad),bad[:4])
 assert not bad, nm
