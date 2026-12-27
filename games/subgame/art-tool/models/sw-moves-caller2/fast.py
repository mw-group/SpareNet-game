"""Batch oriented triangle checks, including self-intersections."""
import numpy as np
def pairs(p,f):
    tri=p[f]
    lo=tri.min(1);hi=tri.max(1)
    order=lo[:,2].argsort()
    lengths=np.searchsorted(lo[order,2],hi[order,2],side='right')-np.arange(len(f))-1
    starts=lengths.cumsum()-lengths
    i=np.repeat(np.arange(len(f)),lengths)
    j=order[i+1+np.arange(len(i))-starts[i]]
    i=order[i]
    ok=(hi[i,0]>=lo[j,0])&(hi[j,0]>=lo[i,0])&(hi[i,1]>=lo[j,1])&(hi[j,1]>=lo[i,1])
    i=i[ok];j=j[ok]
    ok=~(f[i,:,None]==f[j,None,:]).any((1,2));i=i[ok];j=j[ok]
    a,b=tri[i],tri[j]
    d=np.roll(a,1,axis=1)-a;e=np.roll(b,1,axis=1)-b
    n=np.cross(d[:,0],d[:,1]);m=np.cross(e[:,0],e[:,1])
    axes=np.concatenate([n[:,None],m[:,None],np.cross(d[:,:,None,:],e[:,None,:,:]).reshape(len(i),9,3),np.cross(n[:,None],d),np.cross(m[:,None],e)],1)
    sa=a@axes.transpose(0,2,1);sb=b@axes.transpose(0,2,1)
    ok=((sa.min(1)<=sb.max(1)+1e-8)&(sb.min(1)<=sa.max(1)+1e-8)).all(1)
    return list(zip(i[ok],j[ok]))
def check(data,detail=False):
    P,N,F,UV,tags=data[0]
    p,n,f,uv,t=data[1]
    return pairs(np.vstack([P,p]),np.vstack([F,f+len(P)]))
