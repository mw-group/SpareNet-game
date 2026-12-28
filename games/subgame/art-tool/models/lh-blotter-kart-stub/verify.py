from deliver import target,read
import numpy as np
from collections import defaultdict, Counter
def verify():
    g,b,a=read(target)
    p=g['meshes'][0]['primitives'][0]
    idx=a(p['indices']).reshape(-1,3)
    sites=a(p['attributes']['POSITION'])
    uv=a(p['attributes']['TEXCOORD_0'])*1024
    n=a(p['attributes']['NORMAL'])
    assert np.abs(np.linalg.norm(n,axis=-1)-1).max()<1e-5
    def comp(coords):
        q,remap=np.unique(coords,axis=0,return_inverse=True)
        faces=remap.reshape(-1)[idx]
        tab=defaultdict(list)
        par=np.arange(len(faces))
        def root(i):
            while par[i]!=i:i=par[i]
            return i
        for i,f in enumerate(faces):
            for j,k in zip(f,[f[1],f[2],f[0]]):
                ek=tuple(sorted([j,k]))
                for old in tab[ek]:par[root(old)]=root(i)
                tab[ek].append(i)
        edges=[k for k,v in tab.items() if len(v)==1]
        G=np.array([root(i) for i in range(len(faces))])
        print('boundary',len(edges),'nonmanifold',sum(len(v)>2 for v in tab.values()),'islands',len(set(G)))
        return q,faces,G,np.array(edges),np.array([G[tab[k][0]] for k in edges])
    v,f,c,e,gid=comp(sites)
    assert len(e)==0
    poly=v[f]
    cr=np.cross(poly[:,1]-poly[:,0],poly[:,2]-poly[:,0])
    print('minimum edge length',float(np.linalg.norm(poly-poly[:,[1,2,0]],axis=2).min()))
    N=cr/np.linalg.norm(cr,axis=-1,keepdims=True)
    assert np.linalg.norm(poly-poly[:,[1,2,0]],axis=2).min()>.008
    for k in set(c):
        m=c==k
        print('shell',int(m.sum()),'volume',round(float((cr[m]*poly[m,0]).sum()/6),6),'normals',float(np.percentile((N[m]*n[idx[m]].mean(axis=1)).sum(-1),0)))
    from form import parts
    U,F,C,E,G=comp(uv)
    # exact minimum distance between UV chart boundaries
    starts=U[E[:,0]];ends=U[E[:,1]]
    radius=np.linalg.norm(ends-starts,axis=1)
    d=ends-starts
    rmin=1e3
    for i,u in enumerate(starts):
        mask=(G!=G[i])
        t=np.clip(np.sum((u-starts)*d,axis=1)/(radius**2),0,1)
        distance=np.linalg.norm(u-(starts+d*t[:,None]),axis=1)
        j=np.argmin(np.where(mask,distance,1.e5))
        if distance[j]<rmin:rmin=distance[j];which=G[i],G[j],starts[i],starts[j]
    print('Minimum UV gutter',rmin,'px')
    assert rmin>=8
    # simple geometric contact audit with closest point test on non-neighbouring faces
    ctr=poly.mean(axis=1)
    rad=np.linalg.norm(poly-ctr[:,None,:],axis=2).max(axis=1)
    near=[]
    for i,x in enumerate(v):
        m=np.where((np.sum((ctr-x)**2,axis=-1)<(rad+.004)**2)&(f!=i).all(axis=1))[0]
        if not len(m):continue
        X=poly[m];Y=X[:,[1,2,0]]-X
        Z=x-X
        dy=(Y*Y).sum(-1)
        dist=np.linalg.norm(Z-Y*np.clip((Y*Z).sum(-1)/dy,0,1)[:,:,None],axis=-1).min(axis=1)
        within=(np.cross(Y,Z)*N[m,None,:]).sum(-1).min(axis=1)>=0
        dist[within]=np.abs(((x-ctr[m])*N[m]).sum(-1))[within]
        near+=[(float(d),i,j) for d,j in zip(dist,m) if d<.003999]
    print('Near',len(near))
    same=[]
    for d,i,j in near:
        m=np.where((f==i).any(axis=1))[0]
        if N[m].mean(0)@N[j]>.4:
            same.append([parts[m[0]],parts[j],round(d,5),v[i].round(3),j])
    print('Nearby similarly oriented faces',len(same),same[:12])
    assert not same
if __name__=='__main__':verify()
