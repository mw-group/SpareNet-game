from topology import *
from mathutils.bvhtree import BVHTree
def checks(points):
    t=BVHTree.FromPolygons(points.tolist(),faces.tolist(),all_triangles=True)
    found=[(i,j) for i,j in t.overlap(t) if i<j and not set(F[i])&set(F[j])]
    assert not found, found[:16]
checks(verts)
exec(open('near.py').read())
from verify_uv import uvcheck
uvcheck()
exec(open('finish.py').read())
