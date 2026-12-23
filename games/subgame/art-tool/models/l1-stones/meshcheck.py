from mathutils.bvhtree import BVHTree
import numpy as np
def run(mes):
 for name,ob in mes.items():
  m=ob.data
  p=np.array([v.co for v in m.vertices]);t=np.array([f.vertices[:] for f in m.polygons])
  b=BVHTree.FromPolygons(p.tolist(),t.tolist(),all_triangles=True)
  part=np.arange(len(p))
  for f in t:
   for i in f:
    if part[i]!=part[f[0]]:part[part==part[i]]=part[f[0]]
  pairs=[(i,j) for i,j in b.overlap(b) if i<j and set(t[i]).isdisjoint(t[j])]
  conflicts=[(i,j) for i,j in pairs if part[t[i][0]]==part[t[j][0]]]
  print('Mesh',name,len(pairs),'self',len(conflicts),conflicts[:6])
  if conflicts and len(conflicts)<22:
   print('  first',p[t[conflicts[0][0]]].round(3).tolist(),p[t[conflicts[0][1]]].round(3).tolist())
  groups=np.unique(part)
  if len(groups)>1:
   attached={part[t[i][0]] for pair in pairs for i in pair}
   print('  unattached',len(groups)-len(attached),[(len(p[part==a]),p[part==a].mean(0).round(2).tolist()) for a in groups if a not in attached][:5])
