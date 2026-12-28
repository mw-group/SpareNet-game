from mathutils.bvhtree import BVHTree
def inspect_skin(p):
    tree=BVHTree.FromPolygons(p,F,all_triangles=True,epsilon=0)
    return [(i,j) for i,j in tree.overlap(tree) if i<j and not set(F[i]).intersection(F[j])]
def stats(p):
    pairs=inspect_skin(p)
    return collections.Counter(tuple(sorted((str(C[i]),str(C[j])))) for i,j in pairs)

intersections=stats(P)
print('Rest intersections',intersections)
print('Longest edge in mm',np.linalg.norm(P[F[:,0]]-P[F[:,1]],axis=1).max())
for n in sizes:
    det=np.linalg.det((T[:,1:]-T[:,:1])[C==n])
    assert np.all(det>0) or np.all(det<0)
    for n2 in sizes:
        if n2==n:continue
        lo,wh,_=location[n];lo2,wh2,_=location[n2]
        assert max(max(lo2-lo-wh),max(lo-lo2-wh2))>=10
