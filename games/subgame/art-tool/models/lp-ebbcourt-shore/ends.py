import numpy as np
from survey import read,components
from mathutils.bvhtree import BVHTree
def check(name):
    g,v,f,ac=read('out/'+name+'.glb')
    cs=components(v,f);part=np.zeros(len(v),int)
    for i,pts in enumerate(cs):part[pts]=i
    groups=part[f[:,0]]
    vs,inv=np.unique(v.round(6),axis=0,return_inverse=True)
    f=inv.ravel()[f]
    n=0
    for i,pts in enumerate(cs):
        bs=f[groups==i]
        es=np.concatenate([bs[:,[0,1]],bs[:,[1,2]],bs[:,[2,0]]])
        uni,cnt=np.unique(np.sort(es),axis=0,return_counts=True)
        boundary=uni[cnt==1]
        if not len(boundary): continue
        tr=BVHTree.FromPolygons(vs.tolist(),f[groups!=i].tolist(),all_triangles=True)
        b=vs[boundary].mean(1)
        dst=np.array([tr.find_nearest(p)[3] for p in b])
        if dst.max()>.046:
            print(name,i,(dst>.046).sum(),round(dst.max(),3),b[dst.argmax()].round(3))
