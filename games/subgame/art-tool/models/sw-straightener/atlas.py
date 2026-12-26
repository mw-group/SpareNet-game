"""Distance checks on the borders of UV charts."""
import numpy as np
from collections import defaultdict
def islands(uv):
 edges=defaultdict(list);links=defaultdict(set)
 for j,tri in enumerate(uv):
  for a,b in zip(tri,np.roll(tri,1,axis=0)):
   edges[tuple(sorted((tuple(a),tuple(b))))].append(j)
 for e,p in edges.items():
  if len(p)==2:
   a,b=p;links[a].add(b);links[b].add(a)
 stack=set(range(len(uv)));g={}
 while stack:
  k=stack.pop();comp=[k]
  for f in comp:
   g[f]=k
   for j in links[f]&stack:
    stack.remove(j);comp.append(j)
 b=defaultdict(list)
 for e,p in edges.items():
  if len(p)==1:b[g[p[0]]].append(e)
 return list(map(np.array,b.values()))
def test(uv):
 sets=islands(np.round(uv,4))
 print('charts',len(sets))
 def dist(a,b):
  x=a[:,0,None,:]-b[None,:,0,:];d=b[None,:,1,:]-b[None,:,0,:]
  q=np.clip(np.sum(x*d,-1)/np.maximum(1e-9,(d*d).sum(-1)),0,1)
  return np.min(np.linalg.norm(x-d*q[:,:,None],axis=2))
 best=1000
 for i,A in enumerate(sets):
  for B in sets[i+1:]:
   m=A.min((0,1));M=A.max((0,1));n=B.min((0,1));N=B.max((0,1))
   if np.any((M+best<n)|(N+best<m)):continue
   d=min(dist(A,B),dist(B,A))
   if d<7.999:print('gap',d,'between',m,M,n,N)
   best=min(best,d)
 print('nearest',best)
if __name__=='__main__':
 from verify import File
 test(np.vstack([u for p,j,w,f,u in File().meshes()]).astype(float))
