from mathutils.bvhtree import BVHTree
import numpy as np
def review(m):
 pts=m.points
 v,t=np.unique(pts.reshape(-1,3),axis=0,return_inverse=True)
 t=t.reshape(-1,3)
 tree=BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True)
 pairs=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(t[i])&set(t[j])]
 if m.name=='gallery':
  # A spindle or bracket ends on a bearing face. Test for penetration through the seat.
  def seated(i,j):
   a,b=pts[i,:,1],pts[j,:,1]
   for y in (3.4,4.255,3.24):
    if abs(a.min()-y)<1.e-5 and abs(b.max()-y)<1.e-5:return True
   return False
  pairs=[(i,j) for i,j in pairs if not seated(i,j) and not seated(j,i)]
 print('check',m.name,len(pairs))
 for i,j in pairs[:10]:print(i,j,pts[i].mean(0).round(2),pts[j].mean(0).round(2))
