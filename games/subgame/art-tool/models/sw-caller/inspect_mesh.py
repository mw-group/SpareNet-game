"""Exact SAT test on disjoint triangles with a sweep along Z."""
import numpy as np
from collections import Counter
def pairs(P,F,tags,detail=False):
    tri=P[F]
    lo=tri.min(1);hi=tri.max(1)
    order=np.argsort(lo[:,2])
    ends=np.searchsorted(lo[order,2],hi[order,2],side='right')
    ii,jj=np.where((np.arange(len(F))[:,None]<np.arange(len(F)))&(np.arange(len(F))<ends[:,None]))
    i=order[ii];j=order[jj]
    ok=(hi[i,0]>=lo[j,0])&(hi[j,0]>=lo[i,0])&(hi[i,1]>=lo[j,1])&(hi[j,1]>=lo[i,1])
    i=i[ok];j=j[ok]
    ok=~(F[i,:,None]==F[j,None,:]).any((1,2));i=i[ok];j=j[ok]
    a=tri[i];b=tri[j]
    d=np.roll(a,1,axis=1)-a;e=np.roll(b,1,axis=1)-b
    n=np.cross(d[:,0],d[:,1]);m=np.cross(e[:,0],e[:,1])
    allaxes=np.concatenate([n[:,None],m[:,None],np.cross(d[:,:,None,:],e[:,None,:,:]).reshape(len(i),9,3),np.cross(n[:,None],d),np.cross(m[:,None],e)],1)
    sa=a@allaxes.transpose(0,2,1);sb=b@allaxes.transpose(0,2,1)
    ok=((sa.min(1)<=sb.max(1)+1e-8)&(sb.min(1)<=sa.max(1)+1e-8)).all(1)
    i=i[ok];j=j[ok]
    if detail:
        print('crossings',len(i),Counter(tuple(sorted((str(tags[a]),str(tags[b])))) for a,b in zip(i,j)))
        for a,b in list(zip(i,j))[:8]:print(tags[a],F[a].tolist(),tags[b],F[b].tolist(),P[F[a]].mean(0).round(1))
    return list(zip(i,j))
def check(data,detail=True):
    P,N,F,UV,tags=data[0]
    p,n,f,uv,t=data[1]
    return pairs(np.vstack([P,p]),np.vstack([F,f+len(P)]),np.r_[tags,t],detail)
if __name__=='__main__':
    import proof,form
    data=[proof.triangulate(m) for m in [form.body(),form.stool()]]
    check(data)
