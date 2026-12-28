import numpy as np
from collections import Counter
def audit(V,F,T,P,U):
    # geometric tests
    between=V[F]-np.roll(V[F],-1,axis=1)
    length=np.linalg.norm(between,axis=2)
    area=np.linalg.norm(np.cross(between[:,0],between[:,1]),axis=1)*.5
    bad=np.flatnonzero(length.min(1)<8)
    print('min length',length.min(),area.min(),'short',len(bad),Counter(T[bad]))
    for k in bad[:12]:
        print(k,T[k],np.round(P[k],1).tolist(),np.round(length[k],2).tolist())
    # UV charts and boundary distances
    seen={}
    sets=np.arange(len(F))
    def parent(k):
        while k!=sets[k]:k=sets[k]
        return k
    for k,(f,uv) in enumerate(zip(F,U)):
        for i in range(3):
            edge=tuple(sorted([tuple(uv[i].round(4)),tuple(uv[i-1].round(4))]))
            if edge in seen:
                h=seen.pop(edge)
                sets[parent(k)]=parent(h)
            else:seen[edge]=k
    s=[];ids=[]
    for edge,k in seen.items():
        s.append(edge);ids.append(parent(k))
    print('islands',len(set(ids)))
    s=np.asarray(s)
    x=s[:,0]
    a=s[:,0]-s[:,1];l=(a*a).sum(1)+1e-10
    gaps={}
    for i,(e,idx) in enumerate(zip(s,ids)):
        d=np.vstack([np.linalg.norm(p-x+a*np.clip(((x-p)*a).sum(1)/l,0,1)[:,None],axis=1) for p in e]).min(0)
        for j in np.flatnonzero(d<10):
            if ids[j]!=idx:
                key=tuple(sorted([str(T[ids[j]]),str(T[idx])]))
                gaps[key]=min(gaps.get(key,10),d[j])
    print('gaps',gaps)
def separation(V,F,T,P,tree):
    # samples along and near the perimeter, excluding immediate topological neighbours
    bucket={}
    for i,tri in enumerate(F):
        vs=V[tri]
        N=np.cross(vs[1]-vs[0],vs[2]-vs[0])
        N/=np.linalg.norm(N)
        for pt in [vs.mean(0), *vs, *((vs+np.roll(vs,-1,axis=0))*.5)]:
            for q,n,j,d in tree.find_nearest_range(pt,4):
                if i>=j or set(tri)&set(F[j]):continue
                if N@np.array(n)>.3:
                    key=tuple(sorted((str(T[i]),str(T[j]))))
                    if d<bucket.get(key,(5,))[0]:
                        bucket[key]=d,i,j,pt
    print('Same-direction proximity',bucket)
    for t in bucket.values():
        for k in t[1:3]:print(k,F[k],P[k],V[F[k]])
