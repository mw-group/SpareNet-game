from gl import *
from collections import Counter,defaultdict
g,b=read(target);p=g['meshes'][0]['primitives'][0]
f=accessor(g,b,p['indices']).ravel().reshape(-1,3)
a=lambda n:accessor(g,b,p['attributes'][n])
pos=a('POSITION');uv=a('TEXCOORD_0')*1024
names=np.load('tmp/types.npy')
edges=defaultdict(list)
for j,row in enumerate(f):
 for l,r in zip(row,np.roll(row,1)):
    edges[tuple(sorted([tuple(uv[l]),tuple(uv[r])]))].append(j)
nei=defaultdict(list)
for L in edges.values():
 if len(L)==2:
    i,j=L;nei[i].append(j);nei[j].append(i)
seen=set();islands=Counter()
for i in range(len(f)):
 if i in seen:continue
 q=[i];seen.add(i)
 for j in q:
    for k in nei[j]:
        if k in seen:continue
        seen.add(k);q.append(k)
 n=str(names[i]);islands[n]+=1
 tri=uv[f[q]]
 d=tri[:,1:]-tri[:,:1]
 area=d[:,0,0]*d[:,1,1]-d[:,0,1]*d[:,1,0]
 if min(area)*max(area)<=0:print('folded',n,len(q),area.min(),area.max())
print('split',[(n,v) for n,v in islands.items() if v>1])
