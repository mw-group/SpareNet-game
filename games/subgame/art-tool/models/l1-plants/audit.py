from mathutils.bvhtree import BVHTree
from collections import defaultdict
from mathutils import Vector

def check(m):
    v=m.vert
    part=list(range(len(v)))
    def get(i):
        while i!=part[i]:i=part[i]
        return i
    edge=defaultdict(list)
    for j,t in enumerate(m.tri):
        for a,b in zip(t,t[1:]+t[:1]):
            part[get(b)]=get(a)
            edge[tuple(sorted((a,b)))].append(a)
    groups={}
    for i in range(len(v)):
        groups.setdefault(get(i),len(groups))
    shells=[groups[get(t[0])] for t in m.tri]
    print('shells',len(groups),'same winding',sum(len(e)==2 and e[0]==e[1] for e in edge.values()),'non-manifold edges',sum(len(e)>2 for e in edge.values()),'boundary edges',sum(len(e)==1 for e in edge.values()))
    tree=BVHTree.FromPolygons(v,m.tri,all_triangles=True)
    crosses=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(m.tri[a])&set(m.tri[b])]
    print('crossings',len(crosses),'in',sorted(set((shells[a],shells[b]) for a,b in crosses)))
    if crosses:print('tri pairs',sorted(crosses)[:80])
    if m.name=='bloom':
        print('Main body self-crossings',[(a,b) for a,b in crosses if a<712 and b<712])
    normals=[(v[b]-v[a]).cross(v[c]-v[a]).normalized() for a,b,c in m.tri]
    print('negative Z',sum(n.z<0 for n in normals),'of',len(normals))
    from mathutils.geometry import closest_point_on_tri,intersect_line_line
    def close(a,b):
        for p in a:
            if (p-closest_point_on_tri(p,*b)).length<.01:return True
        for p in b:
            if (p-closest_point_on_tri(p,*a)).length<.01:return True
        for p,q in zip(a,a[1:]+a[:1]):
            for r,s in zip(b,b[1:]+b[:1]):
                hit=intersect_line_line(p,q,r,s)
                if hit and (hit[0]-hit[1]).length<.01:
                    if (p-hit[0]).dot(q-hit[0])<=0 and (r-hit[1]).dot(s-hit[1])<=0:return True
        return False
    near=BVHTree.FromPolygons(v,m.tri,all_triangles=True,epsilon=.011)
    def points(j):return [v[i] for i in m.tri[j]]
    pairs=[(a,b,round(normals[a].dot(normals[b]),3)) for a,b in near.overlap(near) if a<b and normals[a].dot(normals[b])>.9 and
        not set(m.tri[a])&set(m.tri[b]) and close(points(a),points(b))]
    if pairs:print('parallel and within 10 mm',len(pairs),pairs[:40])
    assert all(len(e)==1 or (len(e)==2 and e[0]!=e[1]) for e in edge.values())
    assert not crosses and not pairs
    return len(groups)
