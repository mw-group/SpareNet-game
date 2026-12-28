from mathutils.bvhtree import BVHTree
# strip construction points, orient the continuous manifold
used=sorted(set(x for z,v,t in faces for x in v))
ix={v:i for i,v in enumerate(used)}
xyz=np.array([verts[i] for i in used])/1000
tags=np.array([tags[i] for i in used])
wt=np.zeros((len(xyz),len(bones)))
for i,k in enumerate(used):
 for b,f in weights[k].items():wt[i,b]=f
ed=defaultdict(list)
fs=[]
for fi,(z,q,t) in enumerate(faces):
 v=[ix[x] for x in q]
 fs.append((z,v,t))
 for a,b in zip(v,v[1:]+v[:1]):ed[tuple(sorted((a,b)))].append((fi,1 if a<b else -1))
print('edges',Counter(map(len,ed.values())))
ad=defaultdict(list)
for v,links in ed.items():
 assert len(links)==2
 (i,a),(j,b)=links
 ad[i].append((j,-a*b));ad[j].append((i,-a*b))
ori={0:1}
queue=[0]
for i in queue:
 for k,f in ad[i]:
  if k not in ori:ori[k]=ori[i]*f;queue.append(k)
  assert ori[k]==ori[i]*f
assert len(queue)==len(fs)
tr=[];uv=[];zone=[]
for i,(z,v,t) in enumerate(fs):
 if ori[i]<0:v=v[::-1];t=t[::-1]
 if len(v)==4 and np.linalg.norm(xyz[v[0]]-xyz[v[2]])>np.linalg.norm(xyz[v[1]]-xyz[v[3]]):
  v=v[1:]+v[:1];t=t[1:]+t[:1]
 for j in range(1,len(v)-1):
  zone.append(z);tr.append([v[0],v[j],v[j+1]]);uv.append([t[0],t[j],t[j+1]])
tr=np.array(tr,dtype=int);zone=np.array(zone);uv=np.array(uv)
def norms(P):
 a,b,c=P[tr].transpose(1,0,2);return np.cross(b-a,c-a)
def normalized(x):
 return x/np.maximum(1e-12,np.linalg.norm(x,axis=-1,keepdims=True))
def normals(P):
 norm=np.zeros_like(P)
 for column in tr.T:np.add.at(norm,column,normalized(norms(P)))
 return normalized(norm)
if (norms(xyz)*xyz[tr[:,0]]).sum()<0:tr=tr[:,::-1];uv=uv[:,::-1]
def posed(key,frame):
 mat=poses[key][frame]
 return np.einsum('nij,nj->ni',(wt@mat.reshape(len(bones),-1)).reshape(-1,4,4)[:,:3,:],np.c_[xyz,np.ones(len(xyz))])
def check(P,verbose=False):
 bvh=BVHTree.FromPolygons(P,tr,all_triangles=True)
 bad=[(i,j) for i,j in bvh.overlap(bvh) if i<j and not set(tr[i])&set(tr[j])]
 if verbose:
  print('clash',len(bad),Counter((zone[i],zone[j]) for i,j in bad).most_common(30))
  if 'detail' in args:
   for i,j in bad[:30]:print(i,j,zone[i],zone[j],(P[tr[i]].mean(axis=0)*1000).round(),(P[tr[j]].mean(axis=0)*1000).round())
 return bad
stage('refine')
check(xyz,True)
if 'check' in args:
 for k,M in poses.items():
  f=len(M)//2;print(k,f,end=' ');check(posed(k,f),True)
