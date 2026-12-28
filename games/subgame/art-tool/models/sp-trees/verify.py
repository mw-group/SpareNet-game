from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import Counter
from math import dist

def scan(s,detail=3):
    f=s.faces
    p=s.verts
    e=Counter((v[i-1],v[i]) for v in f for i in range(3))
    edge=[(a,b) for a,b in e if (b,a) not in e]
    assert max(e.values())==1
    assert all(abs(p[i].z+.1)<.00001 for e0 in edge for i in e0)
    forest=list(range(len(p)))
    def get(i):
        while forest[i]!=i:i=forest[i]
        return i
    for a,b in e:forest[get(a)]=get(b)
    islands=len({get(i) for i in range(len(p))})
    bvh=BVHTree.FromPolygons(p,f,all_triangles=True)
    crosses=[(i,j) for i,j in bvh.overlap(bvh) if i<j and not set(f[i]).intersection(f[j]) and not any((p[a]-p[b]).length<.000001 for a in f[i] for b in f[j])]
    shortest=min((dist(p[i],p[j]),i,j) for i,j in e)
    assert shortest[0]>=.03 and len({get(i) for i,j in edge})==1
    assert len(edge)==len(set(i for i,j in edge))
    print(s.name,len(f),islands,'shells',len(crosses),'crossings, shortest',shortest)
    for i,j in crosses[:detail]:print('   ',i,f[i],j,f[j])
    if crosses:print('indices',sorted(set(i//16 for i,j in crosses)),sorted(set(j//16 for i,j in crosses)))
    return islands, crosses
def folds(s):
    p=s.verts
    ff=s.faces
    # Inset to exclude boundary contacts but test the whole one-ring.
    coords=[v.lerp(sum((p[k] for k in f),Vector())/3,.00035) for f in ff for v in [p[k] for k in f]]
    bvh=BVHTree.FromPolygons(coords,[(3*i,3*i+1,3*i+2) for i in range(len(ff))],all_triangles=True)
    cross=[(i,j) for i,j in bvh.overlap(bvh) if i<j]
    adj={(f[k-1],f[k]):j for j,f in enumerate(ff) for k in range(3)}
    norms=[(p[b]-p[a]).cross(p[c]-p[a]).normalized() for a,b,c in ff]
    worst=sorted((round(norms[j].dot(norms[adj[b,a]]),3),a,b) for (a,b),j in adj.items() if b<a and (b,a) in adj)
    if cross:print('Overlap',cross[:20])
    print('Worst folds',worst[:4])
    return cross

def proximity(s,threshold=.01):
    from mathutils.geometry import closest_point_on_tri
    p=s.verts
    f=s.faces
    bvh=BVHTree.FromPolygons(p,f,all_triangles=True,epsilon=threshold)
    normals=[(p[b]-p[a]).cross(p[c]-p[a]).normalized() for a,b,c in f]
    pairs=[]
    for i,j in bvh.overlap(bvh):
        if i>=j or normals[i].dot(normals[j])<.72:continue
        if any((p[a]-p[b]).length<1.e-6 for a in f[i] for b in f[j]):continue
        for u,v in [(i,j),(j,i)]:
            d=min((p[k]-closest_point_on_tri(p[k],*(p[x] for x in f[v]))).length for k in f[u])
            if d<threshold:pairs.append((round(d,4),i,j))
    if pairs:print(s.name,'proximity',len(pairs),sorted(pairs)[:8])
    return pairs
