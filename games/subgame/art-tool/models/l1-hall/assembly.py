"""Check the moving components against their seats on actual exported GLBs."""
import numpy as np
from sizes import read
def inspect_mesh(name):
    v=[v[i] for n,v,i in read('out/'+name+'.glb')]
    return np.vstack(v)
def inter(A,B):
    # Broad phase with per-triangle bounds then exact segment / triangle tests
    low=B.min(1)-1e-5
    high=B.max(1)+1e-5
    pairs=[]
    for q,p in enumerate(A):
        match=((low<=p.max(0))&(high>=p.min(0))).all(axis=1)
        for i in np.flatnonzero(match):
            pairs.append((q,i))
    if not pairs:return []
    a,b=np.array(pairs).T
    def test(P,Q):
        u=Q[:,1]-Q[:,0];v=Q[:,2]-Q[:,0];n=np.cross(u,v)
        dot=lambda a,b:(a*b).sum(1)
        hits=np.zeros(len(P),bool)
        for i in range(3):
            d=P[:,i]-P[:,i-1];r=P[:,i-1]-Q[:,0]
            denom=dot(d,n)
            g=np.where(abs(denom)>1e-7,denom,1.)
            t=-dot(r,n)/g
            a=dot(np.cross(r,v),d)/g;b=dot(np.cross(u,r),d)/g
            hits|=(abs(denom)>1e-7)&(t>1.e-4)&(t<.9999)&(a>=0)&(b>=0)&(a+b<=1.)
        return hits
    s=test(A[a],B[b])|test(B[b],A[a])
    return [(A[i].mean(0).round(3),B[j].mean(0).round(3)) for i,j in np.array(pairs)[s]]
for suffix in ('','-far'):
    for body,part,d in [('hall','door-hall',[0,5,0]),('hall','hall-roof',[0,0,0]),('mill','sails'+suffix,[0,-3.55,8.6])]:
        hits=inter(inspect_mesh(body+suffix),inspect_mesh(part)+d+([0,0,.0001] if part=="hall-roof" else [0,-.0001,0]))
        print(body+suffix,part,len(hits),hits[:3])
