from motion import *
from mathutils.bvhtree import BVHTree
def bvh(P,F):return BVHTree.FromPolygons(P.tolist(),F.tolist(),all_triangles=True)
weld=np.unique(body.P,axis=0,return_inverse=True)[1].reshape(-1)[body.F]
def collisions(p):
    P,Q=[deform(m,p) for m in ms]
    a=bvh(P,body.F);b=bvh(Q,hammer.F)
    for i,j in a.overlap(a):
       if j<=i or set(weld[i]) & set(weld[j]):continue
       u,w=sorted((body.reg[i],body.reg[j]))
       if u==w:continue
       yield u+' '+w,i,j
    for i,j in a.overlap(b):yield 'tool '+body.reg[i],i,j
