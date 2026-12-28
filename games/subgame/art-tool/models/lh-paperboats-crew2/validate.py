from mathutils.geometry import closest_point_on_tri,intersect_line_line
from collections import Counter
def auditmotion():
    alltimes=0
    for a in ref['animations']:
        n=a['name']
        times=sorted(set(float(f) for s in a['samplers'] for f in acc(s['input'])[:,0]))
        checks=sorted(set(times+list(np.arange(times[0],times[-1],1/48))))
        alltimes+=len(checks)
        bad=[]
        for t in checks:
            p=deformed(n,t)
            pairs=intersections(p)
            if pairs:bad.append((t,pairs[:3]))
        print(n,len(checks),'crossings',bad[:3])
        assert not bad
    return alltimes
def proximity():
    b=BVHTree.FromPolygons(P.tolist(),tri.tolist(),all_triangles=True,epsilon=4.01)
    violations=[]
    ns=np.cross(P[tri[:,1]]-P[tri[:,0]],P[tri[:,2]]-P[tri[:,0]])
    ns/=np.linalg.norm(ns,axis=1)[:,None]
    def gap(i,j):
        a,c=[list(map(Vector,P[tri[q]])) for q in (i,j)]
        res=min((closest_point_on_tri(p,*c)-p).length for p in a)
        res=min(res,min((closest_point_on_tri(p,*a)-p).length for p in c))
        for t in range(3):
            for l in range(3):
                v=intersect_line_line(a[t],a[t-1],c[l],c[l-1])
                if v is None:continue
                if (v[0]-a[t]).dot(v[0]-a[t-1])<0 and (v[1]-c[l]).dot(v[1]-c[l-1])<0:
                    res=min(res,(v[0]-v[1]).length)
        return res
    for i,j in b.overlap(b):
        if i>=j or (set(tri[i])&set(tri[j])) or ns[i]@ns[j]<0:continue
        d=gap(i,j)
        if d<4:violations.append((round(d,3),tri[i].tolist(),tri[j].tolist(),round(ns[i]@ns[j],2)))
    print('close surfaces',len(violations),violations[:15])
    assert not violations
def uvcheck():
    # Atlas components are separated at seams. Find minimum distance
    # between any two different boundary segments in texel units.
    graph={};outside={}
    for v,l in zip(tri,triloop):
        for k in range(3):
            u=tuple(uvpts[l[k]]);q=tuple(uvpts[l[k-1]])
            graph.setdefault(u,set()).add(q);graph.setdefault(q,set()).add(u)
            ed=tuple(sorted([u,q]))
            if ed not in outside:outside[ed]=1
            else:outside.pop(ed)
    groups={};idx=0
    for key in graph:
        if key in groups:continue
        stack=[key]
        while stack:
            p=stack.pop()
            if p in groups:continue
            groups[p]=idx;stack+=list(graph[p])
        idx+=1
    sides=np.array(list(outside.keys()))
    ids=np.array([groups[tuple(q)] for q in sides[:,0]])
    a,b=sides[:,0],sides[:,1]
    length=np.sum((a-b)**2,axis=1)
    best=1024
    for p,j in zip(a,ids):
        ab=b-a
        t=sat(np.sum((p-a)*ab,axis=1)/length)
        vals=np.linalg.norm((a-p)+ab*t[:,None],axis=1)
        gap=min(vals[ids!=j])
        if gap<best:best=gap;extreme=p,sides[np.argsort(vals+1e4*(ids==j))[0]]
    print('uv gap',best,'between',extreme,'islands',idx)
    return best
proximity()
minspace=uvcheck()
assert minspace>=8
nrchecks=auditmotion()
