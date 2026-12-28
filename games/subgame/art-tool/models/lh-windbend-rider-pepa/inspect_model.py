import collections
from mathutils.bvhtree import BVHTree
def check(B,data):
    P,T,N,n=data
    bvh=BVHTree.FromPolygons(P,T,all_triangles=True)
    hits=collections.defaultdict(list)
    def label(i):
        _,_,st,k=B.F[i]
        return B.patches[k]['name'],st.mean(0).round(1).tolist()
    for i,j in bvh.overlap(bvh):
        if i>=j or set(T[i])&set(T[j]):continue
        s,a=label(i);z,b=label(j)
        hits[(s,z)].append((a,b))
    for pair,arr in hits.items():
        print(pair,len(arr),arr[:3])
    for p in B.patches:
        uv=B.A([B.F[k][1] for k in p['f']]);d=uv[:,1]-uv[:,0];q=uv[:,2]-uv[:,0]
        area=d[:,0]*q[:,1]-d[:,1]*q[:,0]
        if min(area)*max(area)<=0:print('UV fold',p['name'],len(area),len(area[area<=0]),len(area[area>=0]),min(abs(area)))
    print('min edge',B.np.min(B.np.linalg.norm(B.np.roll(P[T],1,axis=1)-P[T],axis=-1)))
    # Test spatial clearance independent of triangle winding and UV seams
    from mathutils import Vector
    import numpy as np
    near=collections.Counter(); touch=collections.Counter()
    for i,ids in enumerate(T):
        direction=Vector(n[i])
        center=Vector(P[ids].mean(0))
        for p in [center]+[center.lerp(Vector(P[j]),.83) for j in ids]:
            hits=[]
            for sign in [1,-1]:
                k=p+direction*(sign*.025)
                _,no,j,d=bvh.ray_cast(k,direction*sign,4.0)
                if j is None or set(T[i])&set(T[j]):continue
                if direction.dot(no)>.75:
                    near[tuple(sorted((label(i)[0],label(j)[0])))]+=1
                elif direction.dot(no)<-.75:
                    touch[tuple(sorted((label(i)[0],label(j)[0])))]+=1
    print('same dir',near,'opp',touch)
    for i in np.unique(np.where(np.linalg.norm(np.roll(P[T],1,axis=1)-P[T],axis=-1)<8)[0])[:10]:
        print('short', label(i)[0],T[i],P[T[i]].round().tolist())
