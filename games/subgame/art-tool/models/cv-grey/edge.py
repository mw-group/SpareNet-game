import meshgen as m
g=m.conform(m.build())
print('tri',sum(len(v)-2 for a in g.values() for v,_ in a))
from collections import defaultdict,Counter
d=defaultdict(list)
for obj,ls in g.items():
 for vs,_ in ls:
  for i,v in enumerate(vs):
   k=vs[i-1];d[tuple(sorted((v,k)))].append((obj,v<k))
print(Counter(map(len,d.values())))
bad=[(t,z) for t,z in d.items() if len(z)!=2 or z[0][1]==z[1][1]]
print(len(bad))
for t,z in bad: print(tuple(tuple(map(float,p)) for p in t),z)
