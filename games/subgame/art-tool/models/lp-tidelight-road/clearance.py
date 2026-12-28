from mathutils.geometry import closest_point_on_tri,intersect_line_line
from mathutils.bvhtree import BVHTree
def near(verts,inds):
    # Two unrelated, similarly facing triangles within 5 mm. Check all six vertex
    # distances and the nine pairs of interior edge projections.
    tree=BVHTree.FromPolygons(verts,inds,all_triangles=True,epsilon=.0051)
    adj=[set() for _ in verts]
    for f in inds:
        for v in f:adj[v].update(f)
    normal=[]
    for tri in inds:
        a,b,c=[verts[v] for v in tri]
        normal.append((b-a).cross(c-a).normalized())
    def dist(u,v):
        d=min((p-closest_point_on_tri(p,*q)).length for x,q in [(u,v),(v,u)] for p in x)
        for a,b in zip(u,u[1:]+u[:1]):
            for c,e in zip(v,v[1:]+v[:1]):
                pts=intersect_line_line(a,b,c,e)
                if pts is None:continue
                p,q=pts
                if (p-a).dot(p-b)<0 and (q-c).dot(q-e)<0:
                    d=min(d,(p-q).length)
        return d
    hits=[]
    for i,j in tree.overlap(tree):
        if i>=j or set(inds[i])&set(inds[j]) or normal[i].dot(normal[j])<.5:continue
        x,y=([verts[p] for p in inds[k]] for k in [i,j])
        d=dist(x,y)
        if d<.005:
            hits.append((round(d,6),i,j,x,y))
    return hits
