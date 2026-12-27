from mathutils.bvhtree import BVHTree
from collections import Counter,defaultdict
def bvh(V,F):
    return BVHTree.FromPolygons(V.tolist(),F.tolist(),all_triangles=True)
def diagnostics():
    V=body['P']
    _,idx=np.unique(np.round(V,6),axis=0,return_inverse=True)
    F=body['F']
    fm=idx[F]
    tags=np.array(list(bones))[body['W'][F].mean(axis=1).argmax(1)]
    groups=defaultdict(list)
    def levels(P,K):
        q=P[K].copy()
        if not len(q):return []
        return q[q[:,2].argmin()]
    for n in ('sit-table','wash'):
        for t in ([0,60] if n=='sit-table' else range(151)):
            f=pose(n,t) if current is None else current.pose(n,t)
            p=points(body,f)
            tree=bvh(p,F)
            hits=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(fm[a])&set(fm[b])]
            what=Counter(tuple(sorted([tags[a],tags[b]])) for a,b in hits)
            for pair,val in what.items():groups[(n,*map(str,pair))].append((t,val))
            if t in (0,26,81,95,108,118,123):
                print(n,t,'intersections spatial bounds (mm)')
                for pair in what:
                    area=np.unique([a for a,b in hits if tuple(sorted([tags[a],tags[b]]))==pair])
                    points_hit=p[F[area]].mean(1)
                    print(' '.join(pair),len(area),np.round(points_hit.min(0)*1000).astype(int),np.round(points_hit.max(0)*1000).astype(int))
    for pair,found in groups.items():
        print(*pair,len(found),'between',found[0],found[-1],'peak',max(found,key=lambda t:t[1]))
diagnostics()
