import numpy as np
from gl import *
from collections import Counter
g,b=read(target)
p=g['meshes'][0]['primitives'][0]
a=lambda n:accessor(g,b,p['attributes'][n])
pos=a('POSITION');uv=a('TEXCOORD_0')*1024;f=accessor(g,b,p['indices']).ravel().reshape(-1,3)
typ=np.load('tmp/types.npy')
tri=pos[f]*1000
N=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
N=N/np.linalg.norm(N,axis=1)[:,None]
lo=tri.min(1);hi=tri.max(1)
def dpoints(p,t):
    nn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    nn/=np.linalg.norm(nn,axis=1)[:,None]
    e=np.roll(t,-1,axis=1)-t
    J=(np.cross(e,p[:,None]-t)*nn[:,None]).sum(-1).min(1)>=0
    pp=t+e*np.clip(((p[:,None]-t)*e).sum(2,keepdims=True)/(e*e).sum(2,keepdims=True),0,1)
    return np.where(J,abs(((p-t[:,0])*nn).sum(1)),np.linalg.norm(p[:,None]-pp,axis=2).min(1))
_,inv=np.unique(pos,axis=0,return_inverse=True)
q=inv[f]
def pairs():
 for i in range(len(tri)):
    mask=(N@N[i]>.6)&(hi[:,0]+4>=lo[i,0])&(hi[:,1]+4>=lo[i,1])&(hi[:,2]+4>=lo[i,2])&(lo[:,0]-4<=hi[i,0])&(lo[:,1]-4<=hi[i,1])&(lo[:,2]-4<=hi[i,2])
    js=np.where(mask & (np.arange(len(tri))>i))[0]
    for j in js:
        if not set(q[i])&set(q[j]):yield i,j
a,b=map(np.array,zip(*pairs()))
mind=np.min([dpoints(tri[i,k],tri[j]) for i,j in [(a,b),(b,a)] for k in range(3)],axis=0)
for left in range(3):
 for right in range(3):
    p=tri[a,left]
    r=tri[b,right]
    e=tri[a,(left+1)%3]-p
    h=tri[b,(right+1)%3]-r
    n=np.cross(e,h)
    den=np.maximum(1e-12,(n*n).sum(-1))
    u=(np.cross(r-p,h)*n).sum(-1)/den
    v=(np.cross(r-p,e)*n).sum(-1)/den
    dist=np.abs(((r-p)*n).sum(-1))/np.sqrt(den)
    mind=np.minimum(mind,np.where((u>0)&(u<1)&(v>0)&(v<1),dist,1e5))
k=np.where(mind<4)[0]
print("Below 4 mm",len(k),"Closest",mind.min(),Counter((str(typ[i]),str(typ[j])) for i,j in zip(a[k],b[k])))
