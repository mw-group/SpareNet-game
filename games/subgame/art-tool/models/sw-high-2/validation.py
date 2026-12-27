def intersects(m,verbose=False):
    from mathutils.bvhtree import BVHTree
    coords=[v.co.copy() for v in m.vertices]
    tr=[list(p.vertices) for p in m.polygons]
    tree=BVHTree.FromPolygons(coords,tr,all_triangles=True)
    clashes=[(a,b) for a,b in tree.overlap(tree) if a<b and not(set(tr[a]) & set(tr[b]))]
    if clashes:
        print('intersections',len(clashes))
        if verbose:
            for a,b in clashes:
                print(tr[a],tr[b])
        if not verbose:raise ValueError('Mesh self-intersects')
