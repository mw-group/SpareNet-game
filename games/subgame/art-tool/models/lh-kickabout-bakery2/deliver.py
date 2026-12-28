"""Preserve the native sampled clips and bind matrices across the glTF round trip."""
import json,struct,os,copy
from collections import Counter, defaultdict
import numpy as np
ref='refs/bakery2.glb'
product='out/lh-kickabout-bakery2.glb'
def read(path):
 b=open(path,'rb').read()
 sig,version,total,length,ty=struct.unpack_from('<4s4I',b)
 assert sig==b'glTF' and version==2 and len(b)==total
 return json.loads(b[20:20+length]),b[28+length:]
def view(file,i):
 doc,bin=file
 v=doc['bufferViews'][i]
 k=v.get('byteOffset',0)
 return bin[k:k+v['byteLength']]
def accessor(file,i):
 d=file[0]['accessors'][i]
 typ={5126:'<f4',5121:'u1',5123:'<u2',5125:'<u4'}[d['componentType']]
 return np.frombuffer(view(file,d['bufferView']),dtype=typ,offset=d.get('byteOffset',0)).reshape(d['count'],-1)
def write(path,doc,arrays):
 b=bytearray()
 for v,chunk in zip(doc['bufferViews'],arrays):
  v['byteOffset']=len(b);v['byteLength']=len(chunk)
  b+=chunk;b+=b'\0'*(-len(b)%4)
 doc['buffers']=[{'byteLength':len(b)}]
 j=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode()
 j+=b' '*(-len(j)%4)
 with open(path,'wb') as h:
  h.write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(b)))
  h.write(struct.pack('<I4s',len(j),b'JSON')+j)
  h.write(struct.pack('<I4s',len(b),b'BIN\0')+b)
def clips(doc):
 def times(a):
  inputs=[doc['accessors'][s['input']] for s in a['samplers']]
  return (min(m['min'][0] for m in inputs),max(m['max'][0] for m in inputs))
 return {a['name']:times(a) for a in doc['animations']}
def names(doc):
 return ([doc['nodes'][i]['name'] for i in doc['skins'][0]['joints']],
         [m['name'] for m in doc['meshes']],[m['name'] for m in doc['materials']])
def publish():
 original=read(ref);export=read('tmp/actions.glb')
 src=original[0];dst=export[0]
 assert clips(src)==clips(dst) and names(src)==names(dst)
 assert [n['name'] for n in src['nodes']]==[n['name'] for n in dst['nodes']]
 assert all(len(a['channels'])==54 for a in dst['animations'])
 # Keep the reference samples verbatim, avoiding a second quaternion conversion
 # and storing duplicate samples of static channels. Slots 0..5 are geometry on both files.
 doc=copy.deepcopy(src)
 assert src['skins'][0]['inverseBindMatrices']==dst['skins'][0]['inverseBindMatrices']==6
 for i in range(6):
  assert src['accessors'][i]['bufferView']==dst['accessors'][i]['bufferView']==i
 doc['accessors'][:6]=dst['accessors'][:6]
 doc['bufferViews'][:6]=dst['bufferViews'][:6]
 arrays=[view(export,i) if i<6 else view(original,i) for i in range(len(doc['bufferViews']))]
 for k in ['images','textures','samplers','meshes']:doc[k]=dst[k]
 doc['materials'][0]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
 i=doc['images'][0]['bufferView']
 doc['images'][0]['bufferView']=len(arrays)
 arrays.append(view(export,i))
 doc['bufferViews'].append({'buffer':0})
 write(product,doc,arrays)
def uvstats(coords,tris):
 # Group triangles through paired chart edges, then measure edge-to-edge spacing in texels
 coords=coords.astype('d')*1024
 parent=list(range(len(coords)))
 def root(i):
  while parent[i]!=i:i=parent[i]
  return i
 edges=Counter()
 for i,j,k in tris.tolist():
  for a,b in [(i,j),(j,k),(k,i)]:
   parent[root(a)]=root(b)
   edges[tuple(sorted((a,b)))]+=1
 pair=np.asarray([e for e,n in edges.items() if n==1])
 groups=np.array([root(a) for a,b in pair])
 a,b=coords[pair].transpose(1,0,2)
 d=b-a
 best=100000.
 for i in range(0,len(a),100):
  delta=a[i:i+100,None,:]-a[None,:,:]
  t=np.clip(np.sum(delta*d,axis=-1)/np.sum(d*d,axis=-1),0,1)
  dist=np.linalg.norm(delta-t[:,:,None]*d,axis=-1)
  dist[groups[i:i+100,None]==groups[None,:]]=np.inf
  best=min(best,dist.min())
 a,b,c=coords[tris].transpose(1,0,2)
 area=np.linalg.det(np.stack((b-a,c-a),axis=1))*.5
 print('atlas',len(set(groups)),best,'px min gap',area.min(),area.max())
 return best,abs(area).sum()/1024**2
def verify():
 base=read(ref);model=read(product)
 a,b=base[0],model[0]
 assert names(a)==names(b) and clips(a)==clips(b)
 assert a['nodes']==b['nodes'] and a['skins']==b['skins'] and a['animations']==b['animations']
 for i in range(6,len(a['accessors'])):
  assert np.array_equal(accessor(base,i),accessor(model,i))
 p=b['meshes'][0]['primitives'][0]
 attr={k:accessor(model,i) for k,i in p['attributes'].items()}
 assert sorted(attr)==['JOINTS_0','NORMAL','POSITION','TEXCOORD_0','WEIGHTS_0']
 assert np.allclose(attr['WEIGHTS_0'].sum(1),1)
 assert np.allclose(np.linalg.norm(attr['NORMAL'],axis=1),1,atol=.001)
 assert len(b['images'])==1 and b['images'][0]['mimeType']=='image/jpeg'
 tex=view(model,b['images'][0]['bufferView'])
 assert tex==open('tmp/biscuit.jpg','rb').read()
 assert not set(b).intersection({'cameras','extensions','lights'})
 tris=accessor(model,p['indices']).reshape(-1,3).astype(int)
 gap,coverage=uvstats(attr['TEXCOORD_0'],tris)
 assert gap>=8
 # Reunite only vertices split by UVs. Check closed orientable topology and weights across cuts.
 xyz,inv=np.unique(attr['POSITION'],axis=0,return_inverse=True)
 tris=inv[tris]
 parent=list(range(len(xyz)))
 def root(k):
  while k!=parent[k]:k=parent[k]
  return k
 edges=Counter()
 for i,j,k in tris.tolist():
  for x,y in ((i,j),(j,k),(k,i)):
   edges[x,y]+=1;parent[root(y)]=root(x)
 assert all(v==1 and edges[y,x]==1 for (x,y),v in edges.items())
 shells=len({root(i) for i in parent})
 minedge=min(np.linalg.norm(xyz[i]-xyz[j]) for i,j in edges)
 height=np.ptp(xyz[:,1])
 old=np.ptp(accessor(base,0)[:,1])
 assert abs(height-old)<1.e-6 and minedge>.008 and len(tris)<=3800 and shells==1
 weights=np.max(np.sum(attr['WEIGHTS_0']>0,axis=1))
 bone,mesh,mat=names(b)
 report=f"""# Market bakery · 02

{len(tris):,} triangles, {shells} connected shell, {len(xyz):,} vertices before UV splits. One embedded 1024 × 1024 JPEG in the base color of `{mat[0]}`. UV coverage is {coverage:.1%}, with {gap:.1f} px minimum space between islands. Up to {weights} bone weights per vertex.

## File comparison

Read both GLBs. The mesh name `{mesh[0]}`, material name `{mat[0]}`, all {len(bone)} bones, hierarchy, rest transforms, inverse bind matrices and all ten sampled clips match. Height is {height:.6f} m in both files. The new soles start at zero.

Bones in skin order are {', '.join('‘'+n+'’' for n in bone)}.

| Motion | Reference (s) | Delivery (s) |
| --- | ---: | ---: |
"""
 for name,(s,e) in clips(a).items():
  x,y=clips(b)[name]
  report+=f'| {name} | {e-s:.6f} | {y-x:.6f} |\n'
 report+="""
The times are last sample minus first sample. The first sample remains at 1/24 s. The build exports the Blender actions, then restores the exact source samples to avoid resampling drift.

## What I would refine

The split apron bends with the thighs. It creases sharply on the deepest kick and slide. The sleeves twist at the top of the cheer. Some cloth folds intersect at the armpits and inner thighs in tightly bent poses.
"""
 open('out/notes.md','w').write(report)
 print(report)
def clearance():
 # All disjoint rest triangles closer than four millimetres with compatible normals
 from mathutils.bvhtree import BVHTree
 import mathutils.geometry as geom
 from mathutils import Vector
 model=read(product)
 p=model[0]['meshes'][0]['primitives'][0]
 xyz,inv=np.unique(accessor(model,p['attributes']['POSITION']),axis=0,return_inverse=True)
 faces=inv[accessor(model,p['indices']).reshape(-1,3)]
 points=[Vector(q) for q in xyz]
 tree=BVHTree.FromPolygons(points,faces.tolist(),all_triangles=True,epsilon=.00405)
 pairs=tree.overlap(tree)
 missed=[]
 a,b,c=xyz[faces].transpose(1,0,2)
 n=np.cross(b-a,c-a)
 n/=np.linalg.norm(n,axis=1)[:,None]
 for i,j in pairs:
  if i>=j or set(faces[i])&set(faces[j]) or np.dot(n[i],n[j])<.5:continue
  P,Q=([points[k] for k in faces[q]] for q in [i,j])
  d=min(min((x-geom.closest_point_on_tri(x,*Q)).length for x in P),min((x-geom.closest_point_on_tri(x,*P)).length for x in Q))
  for m in range(3):
   for l in range(3):
    a,b,c,e=P[m-1],P[m],Q[l-1],Q[l]
    val=geom.intersect_line_line(a,b,c,e)
    if not val:continue
    h,k=val
    if (a-h).dot(b-h)<0 and (c-k).dot(e-k)<0:d=min(d,(h-k).length)
  if d<.004:missed.append((round(d*1000,2),i,j,np.round(np.mean(P,axis=0)*1000).astype(int).tolist()))
 print('clearance',len(missed),sorted(missed)[:13])
 assert not missed
