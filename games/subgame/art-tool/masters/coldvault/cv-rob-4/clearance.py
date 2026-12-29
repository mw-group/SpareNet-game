from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np
from collections import defaultdict
def ease(obj):
 # Relax the underside of close parallel layers inward and the top outward.
 # Retain shared boundaries and diffuse displacements to adjacent vertices.
 mesh=obj.data
 points=[p.co.copy() for p in mesh.vertices]
 start=np.array(points)
 faces=[tuple(f.vertices) for f in mesh.polygons]
 neigh=defaultdict(set)
 for tri in faces:
  for v in tri:neigh[v].update(tri)
 for step in range(24):
  tree=BVHTree.FromPolygons(points,faces,all_triangles=True)
  corrections=defaultdict(list)
  hits=0
  for fi,t in enumerate(faces):
   a,b,c=(points[i] for i in t);N=(b-a).cross(c-a).normalized()
   center=(a+b+c)/3
   for sign in (1,-1):
    n=N*sign
    hit,m,idx,d=tree.ray_cast(center+n*.00001,n,.00424)
    if idx is None or idx==fi or m.dot(N)<.925:continue
    q=faces[idx]
    if not set(t).isdisjoint(q):continue
    hits+=1
    push=n*min(.00135,(.00450-d)*.51)
    for v in t:corrections[v].append(-push)
    for v in q:corrections[v].append(push)
  if not hits:
   print('No centre ray hits after',step,'passes')
   break
  disp={}
  for i,group in corrections.items():disp[i]=sum(group,Vector())/len(group)
  active={j for v in disp for j in neigh[v]}
  for i in active:
   local=[disp[j] for j in neigh[i] if j in disp]
   smooth=sum(local,Vector())/len(local)
   offset=(disp[i]*.64+smooth*.36 if i in disp else smooth*.18)
   limit=points[i]+offset-Vector(start[i])
   points[i]=Vector(start[i])+limit.normalized()*min(limit.length,.0049)
  print('layer relaxation',step,hits,len(active))
 print('max adjustment mm',np.max(np.linalg.norm(start-np.array(points),axis=1))*1000)
 for v,p in zip(mesh.vertices,points):v.co=p
 mesh.update()
