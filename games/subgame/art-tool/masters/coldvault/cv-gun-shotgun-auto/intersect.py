import numpy as np
from mathutils.bvhtree import BVHTree
def report():
 for name in ["view","world","master"]:
  data=np.load('tmp/'+name+'.npz')
  objs=[];print(name)
  for key in data.files:
   coords,idx=np.unique(data[key][:,:3],axis=0,return_inverse=True)
   t=BVHTree.FromPolygons(coords.tolist(),idx.reshape(-1,3).tolist(),all_triangles=True)
   selftest=t.overlap(t)
   if len(selftest):print(key,"self crossing",len(selftest))
   for n,o in objs:
    test=o.overlap(t)
    if len(test):print(n,key,len(test))
   objs.append((key,t))
