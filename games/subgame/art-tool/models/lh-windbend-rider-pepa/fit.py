"""Trim open tube ends to the parts they meet."""
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import numpy as np
def fit(B):
    V,F=B.V,B.F
    def surface(tags):
        return BVHTree.FromPolygons(V,[ids for ids,_,_,i in F if B.patches[i]['name'] in tags],all_triangles=True)
    for name,row,target,direction,eps,span in [
      ('glass',0,['nose'],(0,.33,-1),2.7,85),
      ('fork',0,['nose','dash'],(0,.433,1),1.2,105),
      ('stalk',0,['bar'],(-.52,.12,-1),4.16,57),
      ('stalk',2,['mirror'],(.62,0,1),1.9,57),
      ('rack',0,['core'],(0,-.63,1),.7,90),
      ('peg',0,['swing'],(-1,0,0),.3,56),
      ('swing',0,['core'],(-.49,-1,0),4.55,100),
      ('exhaust',0,['core'],(0,0,1),1,80)]:
        bvh=surface(target)
        for p in B.patches:
            if p['name']!=name:continue
            ids=set(k for f in p['f'] for k,st in zip(F[f][0],F[f][2]) if st[1]==row)
            for k in ids:
                d=Vector(direction).normalized()
                if V[k][0]<0:d.x*=-1
                if name=='stalk' and row==2:d=Vector((0,0,1))
                start=Vector(V[k])-span*d
                co,no,j,dist=bvh.ray_cast(start,d,2*span)
                if co is None:print('miss',name,k,V[k]);continue
                V[k]=np.array(co-eps*d)