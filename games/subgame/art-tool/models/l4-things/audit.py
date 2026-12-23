from mathutils.bvhtree import BVHTree
from mathutils import Vector
import math
def audit(ob,item):
 m=ob.data
 tree=BVHTree.FromPolygons([v.co for v in m.vertices],[tuple(f.vertices) for f in m.polygons],all_triangles=True)
 n=40
 rays=[]
 for i in range(n):
  z=1-(2*i+1)/n
  angle=i*2.399963;r=math.sqrt(1-z*z)
  rays.append(Vector((r*math.cos(angle),r*math.sin(angle),z)))
 hidden=[]
 for f in m.polygons:
  dirs=[f.normal]+[r for r in rays if r.dot(f.normal)>.06]
  def seen(p):
   for d in dirs:
    if tree.ray_cast(p+f.normal*.0001,d)[0] is None:return True
   return False
  if not seen(f.center) and all(not seen(f.center.lerp(m.vertices[i].co,.965)) for i in f.vertices):
   hidden.append((f.index,tuple(round(a,3) for a in f.center)))
 print(item,'occluded',len(hidden),hidden[:30])
