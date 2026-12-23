def check(ob):
    m=ob.data
    coords=[v.co for v in m.vertices]
    tris=[list(f.vertices) for f in m.polygons]
    tree=mathutils.bvhtree.BVHTree.FromPolygons(coords,tris,all_triangles=True)
    collisions=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(tris[i]).intersection(tris[j])]
    def points(i):return [[round(e,3) for e in coords[j]] for j in tris[i]]
    log('intersections',len(collisions),[(points(i),points(j)) for i,j in collisions[:3]])
    xy=np.array([l.uv[:] for l in m.uv_layers.active.data]).reshape(-1,3,2)
    xy[:,:,1]=1-xy[:,:,1]
    xy*=sz
    x,y=(xy[:,1]-xy[:,0]).T
    u,v=(xy[:,2]-xy[:,0]).T
    area=(x*v-y*u)/2
    log('UV area',abs(area).sum()/sz**2,'degenerate',sum(abs(area)<.001))
    # Within each joined chart check that the winding stays consistent
    edges={}
    flips=[]
    for i,t in enumerate(tris):
        for j in range(3):
            a,b=t[j-1],t[j]
            if (b,a) in edges:
                k,l=edges[b,a]
                if np.linalg.norm(xy[k,[l,l-1]]-xy[i,[j-1,j]])<.02 and area[i]*area[k]<=0:flips.append(i)
            edges[a,b]=i,j
    log('UV folds',len(flips),[xy[i].round(1).tolist() for i in flips[:8]])
    log('zero UV',[(points(i),xy[i].round(1).tolist()) for i in np.where(abs(area)<.001)[0][:3]])
    assert not flips and not collisions and (abs(area)>.001).all()
    # Strict overlap test on the flat atlas, including distant parts of one chart.
    # The separating axes for two convex triangles are the normals of their edges.
    lo,hi=xy.min(1),xy.max(1)
    i,j=np.where((lo[:,None,0]<hi[None,:,0]) & (lo[:,None,1]<hi[None,:,1]))
    ok=(j>i)&(lo[j,0]<hi[i,0])&(lo[j,1]<hi[i,1])
    a,b=xy[i[ok]],xy[j[ok]]
    polys=np.concatenate([a,b],1)
    norm=(np.concatenate([np.roll(a,1,1),np.roll(b,1,1)],1)-polys)[:,:,[1,0]]
    norm[:,:,0]*=-1
    norm/=np.linalg.norm(norm,axis=2,keepdims=True)
    pa=a@norm.transpose(0,2,1);pb=b@norm.transpose(0,2,1)
    overlap=np.minimum(pa.max(1)-pb.min(1),pb.max(1)-pa.min(1)).min(1)>.0003
    log("Overlapping UV pairs",overlap.sum())
    assert not overlap.any()
check(near)
def charts(ob,sz):
    m=ob.data
    xy=np.array([l.uv[:] for l in m.uv_layers.active.data]).reshape(-1,3,2)
    xy[:,:,1]=1-xy[:,:,1]
    xy*=sz
    parents=list(range(len(xy)))
    def root(i):
        while i!=parents[i]:
            parents[i]=parents[parents[i]]
            i=parents[i]
        return i
    edges={}
    for i,f in enumerate(xy):
        for k in range(3):
            key=tuple(sorted((tuple(f[k-1].round(3)),tuple(f[k].round(3)))))
            if key in edges:
                o,_=edges.pop(key)
                parents[root(i)]=root(o)
            else:edges[key]=(i,k)
    group=np.array([root(i) for i in range(len(xy))])
    ids=np.unique(group)
    log(len(ids),'islands')
    ranges={}
    for i in ids:
        a=xy[group==i].reshape(-1,2)
        ranges[i]=(a.min(0),a.max(0))
    boundary=np.array([k for k in edges])
    labels=np.array([group[i] for i,k in edges.values()])
    p=boundary[:,0]; d=boundary[:,1]-p
    def dist(A,P,D):
        R=A[:,None]-P[None,:]
        h=sat((R*D).sum(2)/(D*D).sum(1)[None,:])
        return np.linalg.norm(R-h[:,:,None]*D,axis=2).min()
    min_gap=1e6
    for i in ids:
        for j in ids:
            if i>=j:continue
            a,b=ranges[i];c,d1=ranges[j]
            if max(np.max(c-b),np.max(a-d1))>min_gap:continue
            near=labels==i;other=labels==j
            gap=min(dist(boundary[near].reshape(-1,2),p[other],d[other]),dist(boundary[other].reshape(-1,2),p[near],d[near]))
            min_gap=min(gap,min_gap)
            if gap<7.999:log('GAP',round(gap,2),a.round(1),b.round(1),c.round(1),d1.round(1))
    log('Minimum gap',min_gap)
    assert min_gap>=8
def proximity(ob):
    P=[v.co for v in ob.data.vertices]
    triangles=[p.vertices[:] for p in ob.data.polygons]
    tree=mathutils.bvhtree.BVHTree.FromPolygons(P,triangles,all_triangles=True)
    close=[]
    for i,p in enumerate(P):
        for hit,n,j,d in tree.find_nearest_range(p,.02):
            if i not in triangles[j]: close.append((i,j,round(d,5),[round(v,3) for v in p]))
    log('Within .02 m',len(close),close[:8])
    assert not close
proximity(near)
