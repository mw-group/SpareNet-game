# Surface diagnostics on the completed Blender cage
def check_geo():
    from collections import Counter
    tri=P[np.array(T)]
    fn=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    ar=np.linalg.norm(fn,axis=1)
    fn/=ar[:,None]
    adj={}
    for i,f in enumerate(T):
        for l in range(3):adj.setdefault(tuple(sorted([f[l-1],f[l]])),[]).append(i)
    print('edges count',len(adj),Counter(len(a) for a in adj.values()))
    print('min face area mm^2',ar.min()/2,'min edge',min(np.linalg.norm(P[a]-P[b]) for a,b in adj))
    sharp=sorted([(float(fn[i].dot(fn[j])),i,j) for i,j in adj.values()])
    for n,i,j in sharp[:13]:print('angle',round(math.degrees(math.acos(n))),tri[i].astype(int).tolist(),tri[j].astype(int).tolist())
    # compare opposing folds, including distances to unrelated edges
    tree=BVHTree.FromPolygons(P,T,all_triangles=True)
    pairs=[]
    for i,p in enumerate(P):
        for loc,n,k,dist in tree.find_nearest_range(p,5):
            if i not in T[k] and n.dot(Vector(me.vertices[i].normal)*-1)>0:pairs.append((dist,i,k))
    print('near',len(pairs))
    for dist,i,k in sorted(pairs)[:10]:print(round(dist,2),P[i].astype(int).tolist(),tri[k].astype(int).tolist())
check_geo()
