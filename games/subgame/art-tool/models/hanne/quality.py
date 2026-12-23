import rig,bpy,numpy as np
from mathutils.bvhtree import BVHTree
from collections import Counter
import sculpt
def quality(obj,arm,full=False):
 m=obj.data
 deps=bpy.context.evaluated_depsgraph_get()
 faces=[tuple(p.vertices) for p in m.polygons]
 tags=[list(sculpt.boxes)[int(t.value)] for t in m.attributes['cloth'].data]
 v0=np.array([v.co[:] for v in m.vertices])
 for a in [None,*bpy.data.actions]:
  groups=Counter();hits=set();samples={}
  for i in range(round(a.frame_range[0]) if a else 1,round(a.frame_range[1])+1 if a else 2,1 if full else 10):
   rig.action(arm,a.name if a else None,i)
   pts=[v.co.copy() for v in obj.evaluated_get(deps).data.vertices]
   tree=BVHTree.FromPolygons(pts,faces,all_triangles=True)
   for p,q in tree.overlap(tree):
    if p>=q or set(faces[p])&set(faces[q]):continue
    if (p,q) in hits:continue
    hits.add((p,q));pair=tuple(sorted((tags[p],tags[q])))
    groups[pair]+=1
    samples.setdefault(pair,[]).append([i,*[tuple(map(int,np.round(v0[list(faces[j])].mean(0)*1000))) for j in [p,q]]])
  print('intersections',a.name if a else 'REST',groups)
  for k,v in samples.items():print(k,v[:3])
  assert not hits
 rig.action(arm,None,1)
