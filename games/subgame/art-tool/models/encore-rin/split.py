# Exact 2D separating axis test on the freshly cut triangles. When one
# tip rolls under itself in UV, give its return a separate patch.
def split_turns(idxset):
    tris=sorted(q for q in idxset if len(F[q])==3)
    if len(tris)<2:return set()
    pts=np.asarray([UV[j] for j in tris],float)
    lo=pts.min(1);hi=pts.max(1)
    n=len(tris)
    a,b=np.where(np.triu(np.all(hi[:,None]>lo[None]+1e-7,axis=2)&np.all(lo[:,None]<hi[None]-1e-7,axis=2),1))
    if not len(a):return set()
    p=pts[a];q=pts[b]
    ds=np.concatenate((p-np.roll(p,-1,axis=1),q-np.roll(q,-1,axis=1)),axis=1)
    normals=ds[:,:,[1,0]]*[1,-1]
    normals/=np.maximum(1e-9,np.linalg.norm(normals,axis=-1,keepdims=True))
    u=p@normals.transpose(0,2,1);v=q@normals.transpose(0,2,1)
    hit=(np.minimum(u.max(1),v.max(1))-np.maximum(u.min(1),v.min(1))>1e-6).all(1)
    conflict=defaultdict(set)
    for i,j in zip(a[hit],b[hit]):
        conflict[tris[i]].add(tris[j]);conflict[tris[j]].add(tris[i])
    out=set()
    while conflict:
        i=max(conflict,key=lambda f:len(conflict[f]))
        if not conflict[i]:break
        out.add(i)
        for j in conflict[i]:conflict[j].discard(i)
        del conflict[i]
    return out
