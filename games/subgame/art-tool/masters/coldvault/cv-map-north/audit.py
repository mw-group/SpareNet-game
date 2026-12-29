from collections import Counter
from mathutils.bvhtree import BVHTree
import numpy as np
def audit(tris):
    T=np.array([[v for v,_ in p] for _,p,_,_ in tris],'f')
    bvh=BVHTree.FromPolygons(T.reshape(-1,3).tolist(),np.arange(T.size//3).reshape(-1,3).tolist(),all_triangles=True)
    bad=[]
    for i,j in bvh.overlap(bvh):
        if i<j and not set(map(tuple,T[i])).intersection(map(tuple,T[j])):
            bad.append((i,j))
    print('intersections',len(bad),Counter((tris[i][2],tris[j][2]) for i,j in bad))
    for i,j in bad[:10]:print('cross',tris[i][2],tris[j][2],T[i],T[j])
    edges=Counter();db={}
    for i,(_,p,st,_) in enumerate(tris):
        for j,(q,_) in enumerate(p):
            v=p[j-1][0]
            edges[(v,q)]+=1;db[(v,q)]=st
    print('duplicate edges',Counter(db[e] for e,c in edges.items() if c>1))
    gap=[(e,db[e]) for e in edges if e[::-1] not in edges]
    print('open edges',len(gap),Counter(st for e,st in gap))
    for st in sorted(set(st for e,st in gap)):
        print(st,[t for t,k in gap if k==st][:3])
