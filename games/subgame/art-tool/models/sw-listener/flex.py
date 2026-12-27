from atlas import *
from gesture import *
from review import issues
import sys
def overlap(P,F):
 tri=P[F]
 lo=tri.min(1);hi=tri.max(1)
 ids=lo[:,2].argsort()
 j=np.arange(len(F))+1
 counts=np.searchsorted(lo[ids,2],hi[ids,2],side='right')-j
 i=np.repeat(ids,counts);j=ids[np.repeat(j-counts.cumsum()+counts,counts)+np.arange(counts.sum())]
 for k in range(2):
  q=(hi[i,k]>lo[j,k])&(hi[j,k]>lo[i,k])
  i,j=i[q],j[q]
 q=~(F[i,:,None]==F[j,None,:]).any((1,2))
 i,j=i[q],j[q]
 def hit(i,j):
  a,b,c=tri[i].transpose(1,0,2)
  l=b-a;r=c-a;y=tri[j]-a[:,None]
  n=np.cross(l,r)
  d=np.einsum('ij,ikj->ik',n,y);e=np.roll(d,-1,1)
  x=y+(np.roll(y,-1,1)-y)*(d/(d-e+1e-15))[:,:,None]
  s=np.einsum('ijk,ik->ij',x,np.cross(r,n))
  t=np.einsum('ijk,ik->ij',x,np.cross(n,l))
  return ((e*d<0)&(s>=0)&(t>=0)&(s+t<=(n*n).sum(1)[:,None])).any(1)
 ok=hit(i,j)|hit(j,i)
 return list(zip(i[ok],j[ok]))
def report(p,detail=False):
 pairs=overlap(p,F);groups=defaultdict(list)
 for a,b in pairs:
  key=tuple(sorted([names[F[a,0]].split('/')[0],names[F[b,0]].split('/')[0]]))
  groups[key].append((a,b))
 if detail:
  print(len(pairs),' '.join('%s/%s=%s'%(a,b,len(c)) for (a,b),c in groups.items()))
  if detail==2:
   for a,b in pairs[:18]: print([names[k] for k in F[a]],[names[k] for k in F[b]])
 else:print(len(pairs))
 return len(pairs)
if __name__=='__main__':
 for n,t in keyposes()+[('uneasy',u) for u in range(18,33,2)]:
  tr=pose(n,t);p=skin(P,W,tr)
  print(n,t,'elbow',(tr['foreR'][0]@elbow+tr['foreR'][1]).round(),end=' ')
  report(p,1)
