from mathutils.geometry import delaunay_2d_cdt
def pierce(patch,holes):
    """Replace a planar face with a constrained triangulation around pipe sockets."""
    key={M.pts[point(v)] for v in patch}
    i=next(i for i,p in enumerate(M.polys) if set(p)==key)
    face=M.polys.pop(i)
    tc=M.tc.pop(i)
    coords=list(M.pts)
    a,b,c=[V(coords[j]) for j in face[:3]]
    N=(b-a).cross(c-a).normalized()
    A=(b-a).normalized();B=N.cross(A)
    pts=[coords[j] for j in face]+[point(p) for h in holes for p in h]
    assert max(abs((V(p)-a).dot(N)) for p in pts)<.00002
    P=[V(((V(p)-a).dot(A),(V(p)-a).dot(B))) for p in pts]
    bounds=[list(range(len(face)))]
    for h in holes:
        j=bounds[-1][-1]+1
        bounds.append(list(range(j,j+len(h))))
    nodes,edges,tri,ids,*_=delaunay_2d_cdt(P,[],bounds,1,1e-7)
    assert len(nodes)==len(pts)
    tx=np.linalg.lstsq(np.column_stack((np.array(P[:len(face)]),np.ones(len(face)))),np.array(tc),rcond=None)[0]
    tex=np.column_stack((np.array(P),np.ones(len(pts))))@tx
    for t in tri:
        j=[ids[v][0] for v in t]
        if any(set(j)<=set(h) for h in bounds[1:]):continue
        M.polys.append([M.pts.setdefault(pts[k],len(M.pts)) for k in j])
        M.tc.append([tex[k] for k in j])
