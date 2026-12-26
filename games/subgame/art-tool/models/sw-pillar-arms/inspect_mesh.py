from mathutils.bvhtree import BVHTree
from mathutils import Vector
import numpy as np
import bpy
def check(o):
    m=o.data;m.calc_loop_triangles()
    p=[v.co.copy()*1000 for v in m.vertices]
    tris=[list(t.vertices) for t in m.loop_triangles]
    tree=BVHTree.FromPolygons(p,tris,all_triangles=True)
    pairs=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(tris[a]) & set(tris[b])]
    print(o.name,'intersections',len(pairs), 'of',len(tris))
    def fmt(i):return str(tuple(round(x,1) for x in [p[i].x,p[i].z,-p[i].y]))
    for a,b in pairs[:10]: print(a,b,' '.join(fmt(i) for i in tris[a]),' | ',' '.join(fmt(i) for i in tris[b]))
    # Any flipped triangles on a continuous sheet?
    edges={};flips=[]
    for i,t in enumerate(tris):
        for k,j in zip(t,t[1:]+t[:1]):
            if (j,k) in edges:
                old=edges[j,k]
                if m.loop_triangles[i].normal.dot(m.loop_triangles[old].normal)<-.78:flips.append((old,i))
            edges[k,j]=i
    print('opposing',len(flips),'tiny',len([t for t in m.loop_triangles if t.area<1e-8]))
    for a,b in flips[:4]: print(a,b,' '.join(fmt(i) for i in tris[a]),' | ',' '.join(fmt(i) for i in tris[b]))
    print('bounds',np.min(np.array(p),axis=0),np.max(np.array(p),axis=0))
    return len(pairs)
