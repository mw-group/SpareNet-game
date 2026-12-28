from mathutils.bvhtree import BVHTree
def check(points,verbose=True):
    bvh=BVHTree.FromPolygons(points,F)
    coll=[(i,j) for i,j in bvh.overlap(bvh) if j>i and not(set(F[i]) & set(F[j]))]
    print('crossings',len(coll),collections.Counter((regions[i],regions[j]) for i,j in coll))
    if verbose:
        for i,j in coll[:40]:
            print('intersection',regions[i],regions[j], i,j,*(tuple(round(x) for x in points[k]) for k in [F[i][0],F[j][0]]))
def test():
    count=collections.Counter(tuple(sorted((a,b))) for f in F for a,b in zip(f,f[1:]+[f[0]]))
    print('edge use',collections.Counter(count.values()),'isolated verts',len(set(range(len(V)))-set(sum(F,[]))))
    check(V)
test()
