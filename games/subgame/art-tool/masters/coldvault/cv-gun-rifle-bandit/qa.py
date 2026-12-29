import numpy as np
from mathutils.bvhtree import BVHTree
def check(objs):
 trees=[]
 for i,o in enumerate(objs):
  verts=[v.co.copy()*1000 for v in o.data.vertices]
  faces=[list(f.vertices) for f in o.data.polygons]
  t=BVHTree.FromPolygons(verts,faces,all_triangles=True)
  trees.append((t,faces,verts))
  for j,(b,F,V) in enumerate(trees):
   hits=[(a,d) for a,d in t.overlap(b) if i!=j or (a<d and not set(faces[a])&set(F[d]))]
   if hits:
    points=np.array([verts[n] for a,d in hits for n in faces[a]])
    print('contact',o.name,objs[j].name,len(hits),'bounds',points.min(0).round(2),points.max(0).round(2))
def moving(objs,takes):
 from rig import G,ib
 from release import B
 def tree(ob,m=None):
  v=[v.co.copy() for v in ob.data.vertices]
  if m is not None:v=np.asarray(v)@m[:3,:3].T+m[:3,3]
  return BVHTree.FromPolygons(v,[list(f.vertices) for f in ob.data.polygons],all_triangles=True)
 fixed=[(ob,tree(ob)) for ob in objs]
 for name in ['fire','reload-empty']:
  pairs={}
  for f,m in enumerate(takes[name]):
   c=m@ib
   P=B@G@np.linalg.inv(c[38])
   t=[tree(ob,P@c[ob['bone']]@np.linalg.inv(G)@B) if ob['bone']!=38 else static for ob,static in fixed]
   for i,obj in enumerate(objs):
    if obj['bone']==38:continue
    for k,other in enumerate(objs):
     if i==k or (other['bone']!=38 and k<i):continue
     if t[i].overlap(t[k]):pairs.setdefault((obj.name,other.name),[]).append(f)
  print('moving contacts',name,pairs)
