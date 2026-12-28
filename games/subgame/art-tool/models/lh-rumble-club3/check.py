from mathutils.bvhtree import BVHTree
def collisions(verts,verbose=False):
    tr=[tuple(t.vertices) for t in mesh.loop_triangles]
    tree=BVHTree.FromPolygons(verts,tr,all_triangles=True)
    bad=[]
    for i,j in tree.overlap(tree):
        if i<j and set(tr[i]).isdisjoint(tr[j]):
            x,y=[g.Regions[mesh.loop_triangles[n].polygon_index] for n in [i,j]]
            bad.append((x,y))
            if verbose:
                print(x,tr[i],y,tr[j],tuple(round(1000*c) for c in verts[tr[i][0]]))
    from collections import Counter
    return Counter(bad)
rest_crossings=collisions([v.co for v in mesh.vertices],True)
print('rest crossings',rest_crossings)
assert not rest_crossings
def disjoint_report():
    ts=[t.vertices[:] for t in mesh.loop_triangles]
    points=np.array(g.P)
    s=np.array(ts)
    A,B,C=points[s].transpose(1,0,2)
    L=np.linalg.norm(A-B,axis=1)
    area=np.linalg.norm(np.cross(B-A,C-A),axis=1)*.5
    print('minimum edge length', L.min(),'under 8mm',sum(L<7.99),'minimum area',area.min())
    for j in np.where(L<6)[0][:10]:
        print('edge',s[j],A[j].round(),B[j].round())
    from mathutils.geometry import closest_point_on_tri
    tree=BVHTree.FromPolygons(points.tolist(),ts,all_triangles=True,epsilon=4)
    close=[]
    for i,j in tree.overlap(tree):
        if i>=j or not set(ts[i]).isdisjoint(ts[j]):continue
        if mesh.loop_triangles[i].normal.dot(mesh.loop_triangles[j].normal)<=0:continue
        for u,v in [(i,j),(j,i)]:
            for k in ts[u]:
                x=Vector(points[k])
                d=(x-closest_point_on_tri(x,*[Vector(points[l]) for l in ts[v]])).length
                if d<4:
                    close.append((ts[u],ts[v],round(d,2)))
    print('close',len(close),close[:6])
    assert not close and L.min()>=8 and area.min()>0
disjoint_report()
