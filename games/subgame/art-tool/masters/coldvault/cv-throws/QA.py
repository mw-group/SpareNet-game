from mathutils.bvhtree import BVHTree
from collections import Counter
def audit(o):
 root=list(range(len(o.v)))
 def get(x):
  if root[x]!=x:root[x]=get(root[x])
  return root[x]
 edges=Counter()
 for f in o.f:
  for a,b in zip(f,f[1:]+f[:1]):
   root[get(a)]=get(b);edges[a,b]+=1
 shells=Counter(get(i) for i in range(len(root)))
 print(o.k,len(shells),shells)
 print('open edges',sum(1 for a,b in edges if (b,a) not in edges),'bad winding',sum(1 for e in edges if edges[e]>1))
 tree=BVHTree.FromPolygons(o.v,o.f)
 xx=Counter()
 for i,j in tree.overlap(tree):
  if i<j and not set(o.f[i])&set(o.f[j]):xx[tuple(sorted((get(o.f[i][0]),get(o.f[j][0]))))]+=1
 print('contacts',xx)
 for a,num in shells.items():print(a,o.b[a],num,[round(v,1) for v in o.v[a]])
