# Narrow-phase check for overlapping near-parallel faces on the exported triangles.
# Bin faces spatially and by normal, then apply separating axes in tangent plane.
from collections import defaultdict
def clearance(P,F,name):
    tri=P[F]
    normals=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    normals/=np.linalg.norm(normals,axis=1)[:,None]
    boxes=defaultdict(list)
    lo=np.floor((tri.min(1)-.00251)*8).astype(int)
    hi=np.floor((tri.max(1)+.00251)*8).astype(int)
    for i,((x,y,z),(X,Y,Z)) in enumerate(zip(lo,hi)):
        a,b,c=tuple(np.rint(normals[i]*3))
        for j in range(x,X+1):
            for k in range(y,Y+1):
                for l in range(z,Z+1):boxes[j,k,l,a,b,c].append(i)
    pairs=set()
    for ids in boxes.values():
        for k,i in enumerate(ids):
            for j in ids[:k]:pairs.add((i,j))
    if not pairs:return
    ix=np.array(list(pairs),'i')
    a,b=ix.T
    valid=(np.sum(normals[a]*normals[b],1)>.999)&(np.abs(np.sum((tri[a,0]-tri[b,0])*normals[a],axis=1))<.004995)
    a=a[valid];b=b[valid]
    A=tri[a];B=tri[b];N=normals[a]
    ok=np.ones(len(A),bool)
    for p in [A,B]:
        for k in range(3):
            d=np.cross(p[:,k]-p[:,k-1],N)
            tol=.00001*np.linalg.norm(d,axis=1)
            f=(A*d[:,None]).sum(2);g=(B*d[:,None]).sum(2)
            ok&=(f.max(1)>g.min(1)+tol)&(g.max(1)>f.min(1)+tol)
    print(name,'overlapping close parallel pairs',int(ok.sum()))
    assert not ok.any(),(name,A[ok][0],B[ok][0])
