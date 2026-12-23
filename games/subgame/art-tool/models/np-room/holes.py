from mathutils.geometry import delaunay_2d_cdt
def recess(p,boundary,holes,axes=(0,2)):
    # Cut real openings where hardware meets the panel. Work in the
    # local plane, interpolating the original face's painted coordinates.
    n=next(i for i,f in enumerate(p.faces) if set(f)==set(boundary))
    base=list(p.faces.pop(n))
    art=p.uvs.pop(n)
    loops=[base]+list(holes)
    ids=[];edges=[]
    for loop in loops:
        m=len(ids);ids.extend(loop)
        edges.extend((m+j,m+(j+1)%len(loop)) for j in range(len(loop)))
    points=[Vector([p.verts[i][ax] for ax in axes]) for i in ids]
    co,_,tris,orig,_,_=delaunay_2d_cdt(points,edges,[],1,1e-7)
    assert len(orig)==len(ids) and all(len(x)==1 for x in orig)
    xy=np.array([(x,y,1) for x,y in points])
    tex=xy@np.linalg.lstsq(xy[:len(base)],np.array(art),rcond=None)[0]
    tex[:len(base)]=art
    def contains(loop,x,y):
        inside=False
        for j,k in zip(loop,loop[1:]+loop[:1]):
            a,b=points[ids.index(j)];c,d=points[ids.index(k)]
            if (b>y)!=(d>y) and x<a+(c-a)*(y-b)/(d-b):inside=not inside
        return inside
    for tri in tris:
        indices=[orig[i][0] for i in tri]
        x,y,t=xy[indices].mean(axis=0)
        if contains(base,x,y) and not any(contains(l,x,y) for l in holes):
            p.faces.append(tuple(ids[i] for i in indices))
            p.uvs.append(tex[indices])
