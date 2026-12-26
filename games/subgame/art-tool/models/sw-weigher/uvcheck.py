from inspect_asset import File
import numpy as np
a=File()
uv=np.asarray(a.uv,dtype=float)*1024
A=uv.min(1);B=uv.max(1)
t=np.ones((len(uv),len(uv)),bool)
for x,y in zip(A.T,B.T): t&=x[:,None]<y
i,j=np.where(np.triu(t&t.T,1))
def overlap(p,q):
 e=np.roll(p,1,axis=1)-p
 N=np.stack([e[:,:,1],-e[:,:,0]],axis=2)
 L=np.einsum('ijk,ilk->ijl',p,N);R=np.einsum('ijk,ilk->ijl',q,N)
 return ((L.max(1)-R.min(1)>.000001)&(R.max(1)-L.min(1)>.000001)).all(1)
hits=overlap(uv[i],uv[j])&overlap(uv[j],uv[i])
print('overlap pairs', hits.sum())
if hits.any():print(i[hits][:10],j[hits][:10],uv[i[hits][0]],uv[j[hits][0]])
f={};parent=np.arange(len(uv))
def root(i):
 while parent[i]!=i:i=parent[i]
 return i
for i,k in enumerate(uv):
 for p in k:
  pt=tuple(p)
  if pt in f:parent[root(i)]=root(f[pt])
  else:f[pt]=i
p=np.array([root(i) for i in range(len(uv))]);r=np.unique(p)
print(len(r),'islands')
bounds=np.array([np.stack([A[p==n].min(0),B[p==n].max(0)]) for n in r])
L,R=bounds.transpose(1,0,2);delta=L[:,None]-R
dist=np.linalg.norm(np.maximum(0,np.maximum(delta,delta.transpose(1,0,2))),axis=2)
print('min padding',np.min(dist+np.eye(len(r))*10000))
