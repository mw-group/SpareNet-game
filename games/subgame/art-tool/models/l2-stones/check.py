import numpy as np
from collections import Counter
def test(g):
    from mathutils.bvhtree import BVHTree
    v=g.v;f=g.f;uv=g.t
    b=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
    hits=[(i,j) for i,j in b.overlap(b) if i<j and len(set(f[i])&set(f[j]))==0]
    p=v[f];N=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);a=np.linalg.norm(N,axis=1)/2
    edges=np.linalg.norm(p-np.roll(p,1,axis=1),axis=2)
    print('CHECK',g.name,'intersections',hits[:10],'vol',round(np.sum((p[:,0]*N).sum(1))/6,2),'shortest',round(float(edges.min()),3),'bad angles',sum(a/edges.max(1)<.005))
    assert not hits and edges.min()>=.06
    if g.name.endswith('-far'):return
    q=uv[:,1:]-uv[:,:1]
    ar=np.abs(np.linalg.det(q))*.5
    rate=np.sqrt(ar/a)
    print('density',round(float(rate.min()),1),round(float((ar.sum()/a.sum())**.5),2),'under',Counter([k for k,r in zip(g.keys,rate) if r<70]),'of',len(f))
    assert rate.min()>=70
    ids=np.where(rate<70)[0][:10]
    for i in ids[:3]:print(i,f[i],g.keys[i],p[i].round(3).tolist(),uv[i].round(2).tolist())
