import pickle
from mathutils.bvhtree import BVHTree
for key in ['uv','world']:
 ds=pickle.load(open('tmp/'+key+'.pkl','rb'));trees=[BVHTree.FromPolygons(d['v'],d['f'],all_triangles=True) for d in ds]
 for i,tree in enumerate(trees):
  for j in range(i):
   overlaps=tree.overlap(trees[j])
   if overlaps:
    raise ValueError((key,ds[i]['name'],ds[j]['name'],len(overlaps)))
