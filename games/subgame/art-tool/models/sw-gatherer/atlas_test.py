from readback import *
def islands(o):
 U=(o.uv*1024).astype(float)
 edges=defaultdict(list)
 for i,f in enumerate(U):
  for j in range(3):
   line=tuple(sorted((tuple(f[j]),tuple(f[j-1]))))
   edges[line].append(i)
 nears=defaultdict(set)
 for k,F in edges.items():
  for i in F:nears[i].update(F)
 seen=set()
 bounds=[]
 for i in range(len(U)):
  if i in seen:continue
  s=[i];seen.add(i)
  for p in s:
   for q in nears[p]:
    if q not in seen:s.append(q);seen.add(q)
  a=U[s].reshape(-1,2)
  bounds.append([*a.min(0),*a.max(0)])
 A,B,C=U.transpose(1,0,2);a=B-A;b=C-A
 area=(a[:,0]*b[:,1]-a[:,1]*b[:,0])/2
 print(o.name,'uv islands',len(bounds),'coverage',abs(area).sum()/1024**2,'min',abs(area).min())
 return bounds
boxes=np.array(islands(m)+islands(b))
d=np.maximum(0,boxes[:,None,:2]-boxes[None,:,2:])
dist=np.linalg.norm(d+d.transpose(1,0,2),axis=-1)
print('min atlas clearance',np.min(dist[np.triu_indices(len(dist),1)]))
for i,j in zip(*np.where(np.triu(dist<7.99,1))):
 print(boxes[i],boxes[j],dist[i,j])
