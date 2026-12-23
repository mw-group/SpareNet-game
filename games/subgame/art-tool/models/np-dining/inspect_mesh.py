from mathutils.bvhtree import BVHTree
def inspect(key,objects):
    points=[];tex=[];tri=[];ns=[];boundary=[]
    for ob in objects:
        data=ob.data
        base=len(points)
        points+=[ob.location+v.co for v in data.vertices]
        for t in data.loop_triangles:
            f=[base+i for i in t.vertices]
            tri.append(f)
            ns.append(t.normal.copy())
            a,b,c=[data.uv_layers.active.data[k].uv*1024 for k in t.loops]
            if abs((b-a).cross(c-a))<.0001:tex.append(len(tri)-1)
    tree=BVHTree.FromPolygons(points,tri,all_triangles=True)
    hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(tri[i]).intersection(tri[j])]
    def coords(idx):return [tuple(round(v,4) for v in points[n]) for n in tri[idx]]
    def area(idx):
        a,b,c=[points[n] for n in tri[idx]]
        return .5*(b-a).cross(c-a).length
    zero=[i for i in range(len(tri)) if area(i)<.00000001]
    print(key,'intersections',len(hits),'zero',len(zero),'flat UV',len(tex))
    for i,j in hits[:6]:print('cross',i,j,coords(i),coords(j))
    for i in zero[:3]:print('zero',i,coords(i))
    for i in tex[:3]:print('UV',i,coords(i))
    assert not hits and not zero and not tex,key
for key,objects in models.items():inspect(key,objects)
def clearance(key,objects):
    points=[];tri=[]
    for o in objects:
        base=len(points)
        points.extend([o.location+v.co for v in o.data.vertices])
        tri.extend([[base+n for n in t.vertices] for t in o.data.loop_triangles])
    tree=BVHTree.FromPolygons(points,tri,all_triangles=True,epsilon=.006)
    pts=np.array(points)[tri]
    rel=pts[:,1:]-pts[:,0:1]
    norms=np.cross(rel[:,0],rel[:,1])
    norms/=np.linalg.norm(norms,axis=1)[:,None]
    vol=np.sum(np.einsum('ij,ij->i',np.cross(pts[:,0],pts[:,1]),pts[:,2]))/6
    assert vol>0
    match=[]
    for i,j in tree.overlap(tree):
        if i>=j or norms[i]@norms[j]<.985 or set(tri[i])&set(tri[j]):continue
        h=(pts[j]-pts[i][0])@norms[i]
        if np.min(abs(h))>.005999:continue
        n=norms[i]+norms[j]
        axes=np.cross(np.vstack([np.roll(q,-1,axis=0)-q for q in pts[[i,j]]]),n)
        axes/=np.linalg.norm(axes,axis=1)[:,None]
        a=axes@pts[i].T;b=axes@pts[j].T
        overlap=np.minimum(a.max(1),b.max(1))-np.maximum(a.min(1),b.min(1))
        if overlap.min()>.0001:match.append((i,j))
    print('Clearance',key,len(match))
    for i,j in match[:3]:print(i,j,pts[i].round(4),pts[j].round(4))
    assert not match,key
for key,objects in models.items():clearance(key,objects)
