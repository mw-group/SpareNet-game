from mathutils.bvhtree import BVHTree
from collections import Counter
import numpy as np
from motion import idle,walk,skinning
def diagnose(m,P,N,F,ix,frames):
    w,pose=skinning(m,ix)
    neighbors=[set([i]) for i in range(len(P))]
    for tri in F:
        for i in tri:neighbors[i].update(tri)
    def desc(i):return [','.join(str(j) for j in ix[F[i]]),m.tag[ix[F[i,1]]]]
    tf=F.tolist()
    t=BVHTree.FromPolygons(P.tolist(),tf,all_triangles=True)
    tight=[]
    for i,p in enumerate(P):
        for point,n,j,d in t.find_nearest_range(p,.006):
            if np.dot(n,N[i])<.65 or neighbors[i].intersection(tf[j]):continue
            tight.append((ix[i].item(),desc(j),round(d*1000,2)))
    print('tight',len(tight),tight[:10])
    for name,fs in frames.items():
        pairs=Counter();counts=[]
        for t,f in enumerate(fs):
            verts=pose(P,f)
            tree=BVHTree.FromPolygons(verts.tolist(),tf,all_triangles=True)
            hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(tf[i]).intersection(tf[j])]
            for i,j in hits:pairs[i,j]+=1
            counts.append(len(hits))
        print(name,'hits',min(counts),max(counts),'unique',len(pairs),'floor',verts[:,2].min())
        print([(desc(i),desc(j),cnt) for (i,j),cnt in pairs.most_common(14)])
