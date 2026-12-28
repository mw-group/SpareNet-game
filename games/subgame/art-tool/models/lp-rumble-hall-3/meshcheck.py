import numpy as np
from collections import Counter
def check(P,F,U):
 v=np.asarray(P)
 t=v[np.asarray(F)]
 n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
 A=np.linalg.norm(n,axis=1)
 n/=A[:,None]
 # Spatial bins form candidate pairs, including strictly coplanar triangles
 from collections import defaultdict
 from itertools import product,combinations
 buckets=defaultdict(list)
 lower,upper=t.min(1)-.00251,t.max(1)+.00251
 for ix,(lo,hi) in enumerate(zip(np.floor(lower*5).astype(int),np.floor(upper*5).astype(int))):
  for key in product(*(range(a,b+1) for a,b in zip(lo,hi))):buckets[key].append(ix)
 pairs=np.array(list(set(pair for group in buckets.values() for pair in combinations(group,2))))
 i,j=pairs.T
 pairs=pairs[((lower[i]<upper[j])&(lower[j]<upper[i])).all(axis=1)]
 i,j=pairs.T
 dots=np.sum(n[i]*n[j],axis=1)
 i,j=pairs[abs(dots)>.99995].T
 def checkside(i,j):
  tr=t[i]
  perp=np.cross(n[i,None],np.roll(tr,-1,axis=1)-tr)
  perp/=np.linalg.norm(perp,axis=2)[:,:,None]
  dist=((t[j,None,:,:]-tr[:,:,None,:])*perp[:,:,None,:]).sum(axis=-1)
  return dist.max(axis=2).min(axis=1)>1e-6
 h=np.abs(((t[i]-t[j,0,None])*n[j,None]).sum(-1)).max(-1)
 bad=checkside(i,j)&checkside(j,i)&(h<.004999)
 print('CHECK close',bad.sum(),'coplanar',np.sum(h[bad]<.000001))
 for x,y,d in list(zip(i[bad],j[bad],h[bad]))[:10]:print('close',x,y,d,t[x].mean(0),t[y].mean(0))
 u=np.asarray(U).reshape((-1,3,2))
 a,b,c=u.transpose(1,0,2)
 a-=b;c-=b
 d=abs(a[:,0]*c[:,1]-a[:,1]*c[:,0])
 print('zero uv areas',sum(d<1e-12),[int(i) for i in np.where(d<1e-12)[0][:25]])
 print('short edges',np.sum(np.linalg.norm(np.roll(t,1,axis=1)-t,axis=-1)<.00999))
 print('duplicates',len(F)-len(set(tuple(sorted(f)) for f in F)))
 print('nonmanifold',Counter(Counter(tuple(sorted([v,f[k-1]])) for f in F for k,v in enumerate(f)).values()))

 assert len(F)<=30070 and bad.sum()==0
 assert not (d<1e-12).any()
 assert len(F)==len(set(tuple(sorted(f)) for f in F))
 assert (np.linalg.norm(np.roll(t,1,axis=1)-t,axis=-1)>.00999).all()
