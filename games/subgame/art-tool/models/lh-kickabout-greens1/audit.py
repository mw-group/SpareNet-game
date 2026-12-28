from collections import Counter,defaultdict
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from tailor import *
def audit(me):
    b=BVHTree.FromPolygons(P,F,all_triangles=True)
    near=[]
    for i,p in enumerate(P):
        for loc,n,j,dist in b.find_nearest_range(Vector(p),4):
            if i not in F[j]:near.append((i,j,round(dist,3),C[j]))
    print("proximity pairs",len(near),near[-4:])
    counts=defaultdict(Counter)
    dirs=[]
    for k,f in enumerate(me.polygons):
        uv=[me.uv_layers[0].data[i].uv*1024 for i in f.loop_indices]
        s=(uv[1]-uv[0]).cross(uv[2]-uv[0])
        counts[C[k]][np.sign(s)]+=1
        dirs.append(np.sign(s))
    print('UV reversal',[(k,c)for k,c in counts.items() if len(c)>1])
    bad=[i for i,k in enumerate(C) if counts[k].most_common(1)[0][0]!=dirs[i]]
    for i in bad[:10]:print('UV',C[i],F[i],UV[i])
    print('max weights',max(map(len,W)), 'err',max(abs(sum(w.values())-1)for w in W))

def playback(body,actions,pose):
    # The importer can split the UV borders. Use a welded index for adjacency
    # while testing the exact exported positions of each sampled step.
    me=body.data
    remap=np.unique(np.array([v.co for v in me.vertices]),axis=0,return_inverse=True)[1].ravel()
    faces=[tuple(p.vertices) for p in me.polygons]
    adj=[set(remap[list(f)]) for f in faces]
    count=0
    for action in actions:
        for k in range(1,int(action.frame_range.y)+1,2):
            posed=pose(action.name,k)
            b=BVHTree.FromPolygons([v.co for v in posed.vertices],faces,all_triangles=True)
            issues=[(i,j)for i,j in b.overlap(b)if i<j and adj[i].isdisjoint(adj[j])]
            assert not issues,(action.name,k,issues[:4])
            count+=1
    print('Reimported and tested',count,'samples')
