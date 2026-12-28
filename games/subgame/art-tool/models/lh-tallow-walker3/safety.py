import numpy as np
def components(t):
    groups={}
    for face in t:
        s=set.union(*(groups.get(v,{v}) for v in face))
        for v in s:groups[v]=s
    return {k:min(s) for k,s in groups.items()}
def uvtest(uv,mode=True):
    uv=uv*1024
    p,t=np.unique(uv.reshape(-1,2),axis=0,return_inverse=True)
    t=t.reshape((-1,3))
    g=components(t)
    ids=np.array([g[i] for i in range(len(p))])
    edges,count=np.unique(np.sort(t[:,[[0,1],[1,2],[2,0]]].reshape(-1,2),axis=1),axis=0,return_counts=True)
    e=edges[count==1];U=p[e[:,0]];D=p[e[:,1]]-U
    best=1e4
    for i in range(0,len(p),150):
        diff=p[i:i+150,None,:]-U
        w=np.clip((diff*D).sum(-1)/(D*D).sum(-1),0,1)
        dis=(np.square(diff-w[:,:,None]*D)).sum(-1)
        dis[ids[i:i+150,None]==ids[e[:,0]]]=1e6
        best=min(best,dis.min())
    area=np.abs(np.linalg.det(uv[:,1:]-uv[:,0:1,:])).sum()*.5/1024**2
    if mode:print('islands',len(set(ids)),'min spacing',best**.5,'area',area)
    return len(set(ids)),float(best**.5),float(area)
def look():
    import geom as g
    g.layout()
    q=np.load('tmp/geo.npz')
    uvtest(q['uv'])
    t=q['index'][q['tri']]
    p=np.array(g.V)
    import math
    print('shells',len(set(components(t).values())))
    print('short',np.min(np.linalg.norm(p[t]-p[np.roll(t,1,axis=1)],axis=2)))
    from mathutils.bvhtree import BVHTree
    tree=BVHTree.FromPolygons(p.tolist(),t.tolist(),all_triangles=True)
    hazards=[]
    for i,vi in enumerate(q['index']):
        for co,n,ti,r in tree.find_nearest_range(p[vi],.004):
            if vi not in t[ti] and n.dot(q['norms'][i])>0:
                hazards.append((vi,t[ti].tolist(),round(r,5)))
    print('close',len(hazards),hazards[:30])
