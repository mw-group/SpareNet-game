"""Detect fully buried triangles on the joined parts of the construction."""
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
import math,bmesh

def rays():
    for x in [(1,0,0),(0,1,0),(0,0,1)]:
        yield V(x);yield -V(x)
    for i in range(106):
        z=(i+.5)/53-1
        a=2.39996323*i
        r=math.sqrt(1-z*z)
        yield V((r*math.cos(a),r*math.sin(a),z))
directions=list(rays())

def prune(bm):
    bm.normal_update()
    bm.faces.index_update()
    tree=BVHTree.FromBMesh(bm)
    remove=[]
    def visible(pt,n):
        for d in [n,-n]+directions:
            if not tree.ray_cast(pt+d*.00012,d)[0]:return True
        return False
    for f in bm.faces:
        n=f.normal.copy();p=f.calc_center_median()
        if visible(p,n):continue
        # corners, midpoints, and positions just inside each edge
        a,b,c=[v.co.copy() for v in f.verts]
        if any(visible(p.lerp(q,.996),n) for q in (a,b,c,(a+b)/2,(a+c)/2,(b+c)/2)):continue
        if any(visible(p.lerp(q,.97),n) for q in (a,b,c)):continue
        remove.append(f)
    print('buried',len(remove))
    bmesh.ops.delete(bm,geom=remove,context='FACES')
