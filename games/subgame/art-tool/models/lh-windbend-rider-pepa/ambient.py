import numpy as np
import math
from mathutils.bvhtree import BVHTree
from mathutils import Vector
def bake(data):
    P,T,N,n=data
    bvh=BVHTree.FromPolygons(P,T,all_triangles=True)
    def test(p,no):
        pt=Vector(p)+Vector(no)*2.7
        ao=0; wt=0
        for d in rays:
            w=no.dot(d) if type(no)==Vector else Vector(no).dot(d)
            if w<=0:continue
            w*=.84+.38*d.z
            wt+=w
            dist=bvh.ray_cast(pt,d,310)[3]
            if dist is not None:ao+=w*max(0,1-dist/310)**1.35
        return ao/max(wt,.01)
    rays=[Vector((math.sqrt(1-z*z)*math.cos(i*2.39996),math.sqrt(1-z*z)*math.sin(i*2.39996),z)) for i,z in enumerate(np.linspace(-.994,.994,68))]
    v=np.array([test(p,Vector(no)) for p,no in zip(P,N)])
    mids=[]
    for tri,no in zip(T,n):
        pts=P[tri]
        mids.append([test((a+b)*.5,Vector(no)) for a,b in zip(pts,np.roll(pts,-1,axis=0))]+[test(pts.mean(0),Vector(no))])
    return v,np.array(mids)
