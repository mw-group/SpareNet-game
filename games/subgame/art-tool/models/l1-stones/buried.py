"""Prune faces of attachments that lie entirely inside the solid core."""
from mathutils.bvhtree import BVHTree
import bmesh
def prune(bm,root):
 todo=list(root.link_faces);core=set()
 while todo:
  p=todo.pop()
  if p in core:continue
  core.add(p)
  for e in p.edges:todo.extend(e.link_faces)
 bm.verts.index_update()
 tree=BVHTree.FromPolygons([v.co for v in bm.verts],[[v.index for v in f.verts] for f in core],all_triangles=True)
 def inside(q):
  for d in ((0,1,0),(0,-1,0),(0,0,1)):
   p,n,idx,dist=tree.ray_cast(q,d)
   if p is None or n.dot(d)<=0 or dist<.006:return False
  return True
 cache={v:inside(v.co) for v in bm.verts if v.link_faces and v.link_faces[0] not in core}
 buried=[]
 for f in bm.faces:
  if f in core:continue
  if all(cache[v] for v in f.verts) and inside(f.calc_center_median()) and all(inside((e.verts[0].co+e.verts[1].co)*.5) for e in f.edges):
   buried.append(f)
 bmesh.ops.delete(bm,geom=buried,context='FACES')
