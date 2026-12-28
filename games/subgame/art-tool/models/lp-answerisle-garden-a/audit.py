from mathutils.bvhtree import BVHTree
def detail(a,key):
    pos,ix=np.unique(a['pos'],axis=0,return_inverse=True)
    tri=ix.ravel()[a['faces']]
    uv=a['TEXCOORD_0'][a['faces']]
    tex=np.abs(np.linalg.det(uv[:,1:]-uv[:,:1]))*1024**2/2
    tri_pos=pos[tri]
    areas=np.linalg.norm(np.cross(tri_pos[:,1]-tri_pos[:,0],tri_pos[:,2]-tri_pos[:,0]),axis=1)/2
    edge=np.linalg.norm(tri_pos-np.roll(tri_pos,-1,axis=1),axis=2)
    edges=collections.defaultdict(list)
    for i,f in enumerate(tri):
        for x,y in zip(f,np.roll(f,-1)):
            edges[min(x,y),max(x,y)].append((i,x>y))
    orient=[e for e in edges.values() if len(e)>1 and e[0][1]==e[1][1]]
    border=[k for k,v in edges.items() if len(v)==1]
    print(key,'min triangle',round(areas.min()*1e6,2),'mm2; edges <10mm',np.sum(edge<.00999),'min',edge.min().round(5),'bad UVs',np.where(tex<1e-5)[0][:24], 'uv range',uv.min(),uv.max())
    print('winding',len(orient),orient[:4],'border',len(border),'non-manifold',len([1 for v in edges.values() if len(v)>2]))
    label=np.arange(len(pos))
    for x,y in edges:label[label==label[y]]=label[x]
    comps=collections.Counter(label[tri[:,0]])
    ids={i:k for k,i in enumerate(comps)}
    colors=np.array([ids[label[f[0]]] for f in tri])
    print('shells',len(comps),collections.Counter(comps.values()))
    bv=BVHTree.FromPolygons(pos,tri,all_triangles=True)
    bad=[(i,j) for i,j in bv.overlap(bv) if i<j and not set(tri[i]).intersection(tri[j])]
    print('intersections',len(bad),collections.Counter((colors[i].item(),colors[j].item()) for i,j in bad).most_common(30))
    if bad: print('triangles',bad[:30])
    return label,tri
if 'audit' in args:
    for k in targets:
        for a in unpack('out/x-'+k+'.glb')[0].values():detail(a,k)
def nearby(key):
    from mathutils.geometry import closest_point_on_tri
    from mathutils import Vector
    vals=unpack('out/x-'+key+'.glb')[0].values()
    P=np.concatenate([a['pos'][a['faces']] for a in vals])
    points,tri=np.unique(np.round(P.reshape(-1,3),6),return_inverse=True,axis=0)
    tri=tri.reshape(-1,3)
    v=BVHTree.FromPolygons(points,tri,all_triangles=True,epsilon=.003)
    N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])
    N/=np.linalg.norm(N,axis=1)[:,None]
    close=[]
    from mathutils.geometry import intersect_line_line
    for i,j in v.overlap(v):
        if i>=j or not set(tri[i]).isdisjoint(tri[j]):continue
        dot=np.dot(N[i],N[j])
        if dot<.66:continue
        a,b=[list(map(Vector,P[k])) for k in (i,j)]
        d=min((closest_point_on_tri(p,*q)-p).length for l,q in [(a,b),(b,a)] for p in l)
        for l in range(3):
            for m in range(3):
                p,q=a[l-1],a[l]
                r,s=b[m-1],b[m]
                hit=intersect_line_line(p,q,r,s)
                if hit:
                    c,h=hit
                    if (c-p).dot(c-q)<=0 and (h-r).dot(h-s)<=0:
                        d=min(d,(c-h).length)
        if d<.005:close.append((i,j,round(dot.item(),3),round(d*1000,3)))
    print(key,len(close),sorted(close,key=lambda c:-c[2])[:25])
if 'close' in args:
    for k in targets:nearby(k)
