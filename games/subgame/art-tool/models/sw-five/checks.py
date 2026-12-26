"""Check the welded surface itself, independently of UV and normal splits."""
import numpy as np
from collections import Counter

def inspect(v,f,uv,scale=512):
    assert np.isfinite(v).all() and np.isfinite(uv).all()
    assert uv.min()>=0 and uv.max()<=scale
    v,inv=np.unique(v.round(5),axis=0,return_inverse=True)
    f=inv.reshape(-1)[f]
    edges=Counter((a,b) for p in f for a,b in zip(p,np.roll(p,1)))
    assert all(n==1 and edges[b,a]==1 for (a,b),n in edges.items())
    tri=v[f]
    mn=tri.min(1);mx=tri.max(1)
    a,b,c=tri.transpose(1,0,2)
    n=np.cross(b-a,c-a)
    assert np.all(np.linalg.norm(n,axis=1)>1e-5)
    assert (np.cross(a,b)*c).sum()>0
    # Non-adjacent edge vs triangle. Check both directions.
    E=np.array([[i,j] for i,j in edges if i<j])
    hits=[]
    for e in E:
        A,B=v[e];d=B-A
        ids=np.where(((mn<=np.maximum(A,B))&(mx>=np.minimum(A,B))).all(axis=1) &
            ~((f==e[0])|(f==e[1])).any(1))[0]
        denom=n[ids]@d
        good=np.abs(denom)>1.e-6
        if not np.any(good):continue
        ii=ids[good]
        t=((a[ii]-A)*n[ii]).sum(axis=1)/denom[good]
        inside=(t>=-1.e-7)&(t<=1+1.e-7)
        if not np.any(inside):continue
        pos=A+t[inside,None]*d
        i=ii[inside];ps=tri[i]
        bary=(np.cross(ps-pos[:,None,:],np.roll(ps,-1,axis=1)-pos[:,None,:])*n[i,None,:]).sum(2)
        for k in i[(bary>=-1.e-6).all(1)]:hits.append((e,k))
    if hits:
        print(len(hits),'hits')
        for e,k in hits[:3]:print('edge',v[e],'pierces',k,tri[k])
    else:print('No intersections. Euler characteristic',len(v)-len(E)+len(f))
    return len(hits)
if __name__=='__main__':
    import forms
    for m in forms.build():
        print(m.key);inspect(m.v,m.f,m.uv)
