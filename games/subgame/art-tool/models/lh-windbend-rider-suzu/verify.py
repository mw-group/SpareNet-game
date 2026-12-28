import numpy as np
from gltfdata import Glb
def verify():
 a=Glb('refs/rider-suzu.glb')
 b=Glb('out/lh-windbend-rider-suzu.glb')
 def names(g):
  j=g.j
  return [j['nodes'][i]['name'] for i in j['skins'][0]['joints']],[m['name'] for m in j['meshes']],[m['name'] for m in j['materials']]
 assert names(a)==names(b)
 bones,meshes,mats=names(b)
 assert a.j['nodes']==b.j['nodes']
 np.testing.assert_array_equal(a.acc(a.j['skins'][0]['inverseBindMatrices']),b.acc(b.j['skins'][0]['inverseBindMatrices']))
 def motions(g):
  def keys(m):return np.unique(np.concatenate([g.acc(sm['input']).ravel() for sm in m['samplers']]))
  return {m['name']:(float(keys(m)[0]),float(keys(m)[-1])) for m in g.j['animations']}
 ma,mb=motions(a),motions(b)
 assert ma==mb
 for c,d in zip(a.j['animations'],b.j['animations']):
  assert c['name']==d['name'] and c['channels']==d['channels']
  for s,t in zip(c['samplers'],d['samplers']):
   for key in ('input','output'):np.testing.assert_array_equal(a.acc(s[key]),b.acc(t[key]))
   assert s.get('interpolation')==t.get('interpolation')
 def shellcount(tris):
  graph={}
  for f in tris:
   for v in f:graph.setdefault(v,set()).update(f)
  n=0
  while graph:
   stack=[next(iter(graph))]
   while stack:stack.extend(graph.pop(stack.pop(),()))
   n+=1
  return n
 allf=[];counts=[];tris=[];weight=0
 for m in b.j['meshes']:
  prim=m['primitives'][0]
  att={k:b.acc(i) for k,i in prim['attributes'].items()}
  assert set(att)=={'POSITION','NORMAL','TEXCOORD_0','WEIGHTS_0','JOINTS_0'}
  assert np.max(np.abs(np.linalg.norm(att['NORMAL'],axis=1)-1))<.0001
  assert att['TEXCOORD_0'].min()>=0 and att['TEXCOORD_0'].max()<=1
  assert np.max(np.abs(att['WEIGHTS_0'].sum(1)-1))<.00001
  weight=max(weight,int((att['WEIGHTS_0']>0).sum(1).max()))
  assert att['JOINTS_0'].max()<len(bones)
  xyz=[tuple(pt) for pt in att['POSITION']]
  faces=[[xyz[i] for i in ix] for ix in b.acc(prim['indices']).reshape((-1,3))]
  counts.append(shellcount(faces));tris.append(len(faces));allf+=faces
 assert len(set(tuple(sorted(f)) for f in allf))==len(allf)
 assert len(allf)<=4000
 pts=np.array(allf)
 lengths=np.linalg.norm(pts-np.roll(pts,1,axis=1),axis=2)
 assert np.min(lengths)>=.008
 print('Minimum edge length (mm)',round(lengths.min()*1000,3))
 lo,hi=np.array(allf)[:,:,1].min(),np.array(allf)[:,:,1].max()
 lo0,hi0=a.acc(0)[:,1].min(),a.acc(0)[:,1].max()
 assert max(abs(lo0-lo),abs(hi0-hi))<.00001,(lo0,lo,hi0,hi)
 assert len(b.j['images'])==1
 im=b.j['bufferViews'][b.j['images'][0]['bufferView']]
 bb=b.buf[im['byteOffset']:im['byteOffset']+im['byteLength']]
 assert bb.startswith(b'\xff\xd8')
 idx=bb.index(b'\xff\xc0')
 assert bb[idx+5:idx+9]==b'\x04\0\x04\0'
 s=f"""# Suzu · Windbend

{len(allf):,} triangles ({tris[0]:,} on frame and {tris[1]} on frame-light). One embedded 1024 × 1024 JPEG at quality 98, with 10 px between UV charts. Baked color includes occlusion and reflections.

{sum(counts)} loose shells after welding positions within each mesh. The rider is a single continuous shell. The machine has {counts[0]-1} solid shells and {counts[1]} lenses that meet their housings along shared boundaries. Welding across both objects gives {shellcount(allf)} shells.

## GLB comparison

Read both files after export. Mesh names match ({', '.join(meshes)}). Material names match ({', '.join(mats)}). The source's unused wax slot remains unused. The {len(bones)} joints match in name and order, including all local rest transforms and inverse bind matrices. At most {weight} joint influences per vertex.

{', '.join(bones)}

The wheel hubs retain their original locations. The combined vertical bounds match at {lo:.6f}–{hi:.6f} m, including the space below the bike for the separate wheels.

Motion names, channels, sample times, interpolation and transform values match exactly. Times below run from the first keyed sample to the last, in seconds.

| Motion | Reference range | Export range | Reference length | Export length |
| --- | ---: | ---: | ---: | ---: |
"""
 for k,(i,f) in ma.items():
  ii,ff=mb[k]
  s+=f'| {k} | {i:.6f}–{f:.6f} | {ii:.6f}–{ff:.6f} | {f-i:.6f} | {ff-ii:.6f} |\n'
 s+="""
## What I would improve

The inside knees crease sharply in the stunt, and the elbows compress in the fall. The glove fingers share a curled silhouette with painted separations. The source wait and stunt poses leave gaps at the grips.
"""
 print(s)
 open('out/notes.md','w').write(s)
verify()
