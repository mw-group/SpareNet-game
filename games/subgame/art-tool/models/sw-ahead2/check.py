"""Independent measurements on decoded output accessors and deformed surfaces."""
from asset import *
from mathutils.bvhtree import BVHTree
from collections import Counter,defaultdict
def tree(m,P):return BVHTree.FromPolygons(P.tolist(),m[-1].tolist(),all_triangles=True)
def connected(indices):
 links=defaultdict(set)
 for f in indices:
  for i in f:links[i].update(f)
 groups=[]
 while links:
  a=next(iter(links));seen={a};todo=[a]
  for v in todo:
   unseen=links.pop(v)-seen
   seen.update(unseen);todo.extend(unseen)
  groups.append(todo)
 return groups
def validate():
 g,b=read(outpath)
 assert [m['name'] for m in g['meshes']]==['body','sword','case']
 assert g['skins']==src['skins'] and len(joints)==32
 assert np.array_equal(acc(g,b,0),acc(src,buf,0))
 assert all(g['nodes'][i]==src['nodes'][i] for i in joints)
 assert len(g['images'])==len(g['textures'])==len(g['materials'])==1
 assert g['images'][0]['mimeType']=='image/jpeg'
 assert 'KHR_materials_unlit' in g['materials'][0]['extensions']
 assert 'cameras' not in g and all('targets' not in p for m in g['meshes'] for p in m['primitives'])
 ms=[mesh(g,b,i) for i in range(3)]
 assert all(np.array_equal(a,b) for a,b in zip(body,ms[0]))
 assert all((m[3][:,0]==names.index(k)).all() and (m[4][:,0]==1.).all() for m,k in zip(ms[1:],['gripR','root']))
 assert np.allclose(ms[2][0].min(0),[.30,0,-.09]) and np.allclose(ms[2][0].max(0),[.80,.34,.09])
 tris=[len(m[-1]) for m in ms]
 assert sum(tris)<=3500 and tris[2]<=150
 boxes=[];shells=[];area=0;uvs=[];triangles=[]
 for k,(V,N,U,J,W,F) in enumerate(ms):
  assert set(g['meshes'][k]['primitives'][0]['attributes'])=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
  assert np.allclose(W.sum(1),1) and W.shape[1]==4 and J.max()<32
  assert np.allclose(np.linalg.norm(N,axis=1),1,atol=1.e-5)
  assert U.min()>=0 and U.max()<=1
  A=np.abs(np.linalg.det(U[F[:,1:]]-U[F[:,:1]]))
  assert A.min()>1.e-10
  area+=float(A.sum()*.5)
  for idx in connected(F):
   bb=U[idx]*1024
   boxes.append((bb.min(0),bb.max(0)))
  triangles.extend((F+len(uvs)).tolist())
  uvs.extend([(float(u),float(v),0.) for u,v in U])
  p,idx=np.unique(V,axis=0,return_inverse=True)
  faces=idx.reshape(-1)[F]
  shells.append(len(connected(faces)))
  sides=Counter(tuple(sorted((a,b))) for f in faces for a,b in zip(f,np.roll(f,-1)))
  assert max(sides.values())==2
  if k:assert min(sides.values())==2
  t=tree(ms[k],V)
  cuts=[(a,b) for a,b in t.overlap(t) if a<b and not set(faces[a])&set(faces[b])]
  print('Rest intersections',k,len(cuts));assert not cuts
 assert shells==[5,1,1]
 t=BVHTree.FromPolygons(uvs,triangles,all_triangles=True)
 bad=[(a,b) for a,b in t.overlap(t) if a<b and not set(triangles[a])&set(triangles[b])]
 assert not bad,bad[:3]
 gap=min(np.max([mn-MX,MN-mx]) for i,(mn,mx) in enumerate(boxes) for MN,MX in boxes[:i])
 print('Triangles',tris,sum(tris),'shells',shells,'UV coverage',area,'gap',gap,len(boxes),'islands')
 assert gap>=7.999
 anim=clips(g,b)
 assert list(anim)==['stay','talk','stand','flinch','count']
 for clip in g['animations']:
  n=clip['name']
  assert set(k for k,path in anim[n])==set(names)
  for s in clip['samplers']:
   ts=acc(g,b,s['input']).ravel()
   assert s['interpolation']=='LINEAR' and np.array_equal(ts,(np.arange(len(ts))/30).astype('f'))
  for key,vs in anim[n].items():
   if key[0]=='root':assert np.all(vs==vs[0])
   if n in old:assert np.array_equal(vs,old[n][key])
   else:
    assert len(vs)==91 and np.array_equal(vs[0],old['talk'][key][0])
    assert np.array_equal(vs[0],vs[-1]) and np.array_equal(vs[1],vs[-2])
    if key[1]=='rotation':assert np.min(np.sum(vs[1:]*vs[:-1],axis=1))>.97
  if n in old:
   c=next(a for a in src['animations'] if a['name']==n)
   for a1,a2 in zip(c['samplers'],clip['samplers']):
    assert np.array_equal(acc(src,buf,a1['input']),acc(g,b,a2['input']))
 print('All source channels, rest bones, inverse binds and body attributes unchanged')
 errors,slip=contact(ms,anim)
 return tris,shells,gap,area,errors,slip

def contact(ms,anim):
 from count import contacts,trace,tip
 case=tree(ms[2],ms[2][0])
 P,N,U,J,W,F=ms[0]
 labels=np.array(names)[J[F,0]]
 labels=np.array([Counter(l).most_common(1)[0][0] for l in labels])
 hand=np.where((P[F].mean(1)[:,0]>.603)&(P[F].mean(1)[:,1]<1.105))[0]
 outside=np.where(P[F].mean(1)[:,0]<.545)[0]
 errors=[];slip=0;hits=Counter()
 for n,C in anim.items():
  travel=[]
  for i in np.arange(0,len(next(iter(C.values())))-.9999,.25 if n=='count' else 1.):
   L=sample(C,i)
   w=world(L);V=skin(L);S=skin(L,ms[1])
   tb=tree(ms[0],V);ts=tree(ms[1],S)
   hits[n,'case']+=len(case.overlap(tb))+len(case.overlap(ts))
   if n!='count':continue
   hits[n,'sword']+=sum(labels[b] not in ('handR','fingersR') for a,b in ts.overlap(tb))
   v=V.tolist()
   A,B=[BVHTree.FromPolygons(v,F[k].tolist(),all_triangles=True) for k in (hand,outside)]
   hits[n,'hand']+=len(A.overlap(B))
   if any(a<=i<=b for a,b in contacts):
    errors.append(np.linalg.norm(V[tip]-trace(i)+Z*.0004))
   travel.append([w[k][0] for k in ['hips','footR','toeR','footL','toeL']])
  if travel:slip=np.max(np.linalg.norm(np.array(travel)-travel[0],axis=-1))
 print('Intersections',hits,'finger error mm',np.max(errors)*1000,'seat and feet mm',slip*1000)
 assert not sum(hits.values()) and slip<.005 and np.max(errors)<.002
 return np.max(errors)*1000,slip*1000
