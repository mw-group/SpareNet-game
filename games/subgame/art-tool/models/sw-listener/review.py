import numpy as np
from collections import Counter,defaultdict
def orient(P,F):
 d=defaultdict(list)
 for f,(a,b,c) in enumerate(F):
  for i,j in [(a,b),(b,c),(c,a)]:d[tuple(sorted([i,j]))].append((f,i<j))
 if any(len(q)!=2 for q in d.values()):print("boundary",[e for e,q in d.items() if len(q)!=2][:15])
 adj=defaultdict(list)
 for q in d.values():
  if len(q)==2:
   (f,a),(g,b)=q
   adj[f].append((g,a==b));adj[g].append((f,a==b))
 flip=np.zeros(len(F),bool);visited=set()
 for f in range(len(F)):
  if f not in visited:
   S=[f];visited.add(f)
   for f in S:
    for g,h in adj[f]:
     if g not in visited:flip[g]=flip[f]^h;visited.add(g);S.append(g)
     elif flip[g]!=flip[f]^h:raise ValueError("bad winding")
   a,b,c=P[np.array(F)[S]].transpose(1,0,2)
   if (np.cross(b-a,c-a)*a*(1-2*flip[S,None])).sum()<0:flip[S]=~flip[S]
 return flip
def issues(P,F,tags,names,details=False):
 tri=P[F]
 # Sweep in height
 lo=tri.min(axis=1);hi=tri.max(axis=1)
 ids=np.argsort(lo[:,2])
 I=[];J=[]
 for k,i in enumerate(ids):
  j=ids[k+1:np.searchsorted(lo[ids,2],hi[i,2],side='right')]
  j=j[((hi[i,:2]>=lo[j,:2])&(hi[j,:2]>=lo[i,:2])).all(axis=1)]
  if len(j):
   j=j[~(F[i,:,None]==F[j,None,:]).any((1,2))]
   I.extend([i]*len(j));J.extend(j)
 if not I:return
 def hits(I,J):
  A,B,C=tri[I].transpose(1,0,2)
  u=B-A;v=C-A;n=np.cross(u,v);p=tri[J]-A[:,None,:];d=(n[:,None,:]*p).sum(2)
  q=np.roll(p,-1,axis=1);e=np.roll(d,-1,axis=1)
  t=d/(d-e+1e-16);x=p+(q-p)*t[:,:,None];a=(np.cross(x,v[:,None,:])*n[:,None,:]).sum(2);b=(np.cross(u[:,None,:],x)*n[:,None,:]).sum(2)
  return ((d*e<0)&(a>=0)&(b>=0)&(a+b<=(n*n).sum(1)[:,None])).any(1)
 overlaps=np.where(hits(I,J)|hits(J,I))[0]
 print('hits',len(overlaps),Counter(tuple(sorted([tags[I[k]],tags[J[k]]])) for k in overlaps))
 if details:
  for k in overlaps[:100]:
   print(' | '.join(' '.join(names[i] for i in F[f]) for f in (I[k],J[k])))
def normals(P,F):
 a,b,c=P[F].transpose(1,0,2);n=np.cross(b-a,c-a);n/=np.maximum(1e-9,np.linalg.norm(n,axis=1))[:,None]
 out=np.zeros_like(P)
 for j in range(3):
  p=P[F[:,j]];l=P[F[:,(j+1)%3]]-p;r=P[F[:,j-1]]-p
  a=np.arctan2(np.linalg.norm(np.cross(l,r),axis=1),(l*r).sum(1))
  np.add.at(out,F[:,j],n*a[:,None])
 return out/np.maximum(1e-9,np.linalg.norm(out,axis=1))[:,None]
if __name__=='__main__':
 import sculpture as s
 P=np.array(s.V);F=np.array(s.F)
 print(len(P),len(F),len(set(range(len(P)))-set(F.flat)),Counter(s.tags))
 flip=orient(P,F);F[flip]=F[flip,::-1]
 print('short',[(s.names[i],s.names[j],round(np.linalg.norm(P[i]-P[j]),2)) for i,j in set((a,b) for x in F for a,b in zip(x,np.roll(x,1))) if i<j and np.linalg.norm(P[i]-P[j])<12][:20])
 issues(P,F,s.tags,s.names,True)
 uv=np.array(s.UV);uv[flip]=uv[flip,::-1]
 a,b,c=uv.transpose(1,0,2);u=b-a;v=c-a;area=u[:,0]*v[:,1]-u[:,1]*v[:,0]
 for name in sorted(set(s.tags)):
  ids=np.where(np.array(s.tags)==name)[0]
  k=ids[area[ids]*np.sign(np.median(area[ids]))<=0]
  if len(k):print('uv fold',name,len(k),[[s.names[i] for i in F[j]] for j in k[:5]])
