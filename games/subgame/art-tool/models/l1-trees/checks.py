import numpy as np,sculpt,sys
from collections import Counter
def intersections(s,start=0):
 p=np.array(s.p)
 f=np.array(s.f)
 t=p[f];l=t.min(1);h=t.max(1)
 i,j=np.nonzero(np.triu(np.all((h[:,None]>l[None,start:]-1.e-8)&(l[:,None]<h[None,start:]+1.e-8),axis=2),1-start));j+=start
 sel=~(f[i,:,None]==f[j,None,:]).any((1,2));i=i[sel];j=j[sel]
 def sep(ax):
  d=(t[i]*ax[:,None]).sum(2);e=(t[j]*ax[:,None]).sum(2)
  return (d.min(1)>e.max(1)+1e-9)|(d.max(1)<e.min(1)-1e-9)
 edges=np.roll(t,-1,1)-t
 norms=np.cross(edges[:,0],edges[:,1])
 dis=sep(norms[i])|sep(norms[j])
 for a in range(3):
  for b in range(3):dis|=sep(np.cross(edges[i,a],edges[j,b]))
  for k in (i,j):dis|=sep(np.cross(edges[k,a],norms[k]))
 return list(zip(i[~dis].tolist(),j[~dis].tolist()))
def test(n):
 s=sculpt.build(n)
 e=Counter(tuple(sorted((a,b))) for f in s.f for a,b in zip(f,f[1:]+f[:1]))
 d=Counter((a,b) for f in s.f for a,b in zip(f,f[1:]+f[:1]))
 c=intersections(s)
 print(n,len(s.f),[v.round(2) for v in s.bounds()],Counter(e.values()),'bad',sum(i>1 for i in d.values()),'overlap',len(c))
 print([(s.f[i],s.f[j]) for i,j in c[:5]])
if __name__=='__main__':
 for n in sys.argv[1:]:test(n)
