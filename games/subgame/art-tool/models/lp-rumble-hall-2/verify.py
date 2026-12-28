"""Checks the two on-disk GLBs, independent of Blender's object data."""
import struct,json,numpy as np
from collections import defaultdict
geometry=[]
def inspect(path,verbose=False):
 data=open(path,'rb').read()
 length=struct.unpack_from('<I',data,12)[0]
 doc=json.loads(data[20:20+length])
 def read(i):
  a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']]
  typ={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]
  width={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]
  return np.frombuffer(data,dtype=typ,count=a['count']*width,offset=28+length+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,width)
 summary={}
 allpts=[]
 for node in doc['nodes']:
  mesh=doc['meshes'][node['mesh']]
  prim,=mesh['primitives']
  mat=doc['materials'][prim['material']]
  pos=read(prim['attributes']['POSITION']).astype(float)
  idx=read(prim['indices']).reshape(-1,3)
  allpts.append(pos)
  geometry.append((pos,idx))
  origin=node.get('translation',[0,0,0])
  assert not any(key in node for key in ('rotation','matrix','scale','camera','skin','children'))
  pts,rev=np.unique(pos,axis=0,return_inverse=True)
  tr=rev.ravel()[idx]
  # Connected components, welding coincident vertices across UV and normal splits
  group=list(range(len(pts)))
  def root(a):
   while group[a]!=a:
    group[a]=group[group[a]]
    a=group[a]
   return a
  edges=defaultdict(list)
  for fi,tri in enumerate(tr):
   for j,a in enumerate(tri):
    b=tri[j-1]
    group[root(a)]=root(b)
    edges[(min(a,b),max(a,b))].append((a<b,fi))
  comps=len(set(root(i) for i in range(len(pts))))
  if verbose:
   assert set(prim['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
   assert 'targets' not in prim and 'extensions' not in prim
   tex=read(prim['attributes']['TEXCOORD_0'])[idx]
   assert np.min(tex)>=0 and np.max(tex)<=1 and np.all(abs(np.linalg.det(tex[:,1:]-tex[:,0:1]))>0)
   assert 'baseColorTexture' in mat['pbrMetallicRoughness']
   assert np.isfinite(pos).all()
   assert np.allclose(np.linalg.norm(read(prim['attributes']['NORMAL']),axis=1),1,atol=.001)
   lengths=[np.linalg.norm(pts[a]-pts[b]) for a,b in edges]
   assert min(lengths)>=.009999
   print('Minimum edge',min(lengths))
   orient=[(a,b,i) for (a,b),i in edges.items() if len(i)==2 and i[0][0]==i[1][0]]
   print('opposed winding',len(orient),'multiedges',sum(len(a)>2 for a in edges.values()))
   with open('tmp/wind-'+node['name']+'.txt','w') as f:
    for a,b,i in orient:f.write('%s %s %s\n'%(np.round(pts[a],4),np.round(pts[b],4),i))
   print('shells',comps, 'faces',len(idx),'bounds',pos.min(0),pos.max(0))
  summary[node['name']]=(mesh['name'],mat['name'],origin,len(idx),comps,pos.min(0),pos.max(0))
 pts=np.vstack(allpts)
 tex=[]
 for i in doc.get('images',[]):
  assert i['mimeType']=='image/jpeg'
  v=doc['bufferViews'][i['bufferView']];start=28+length+v['byteOffset']
  raw=data[start:start+v['byteLength']]
  h,w=struct.unpack_from('>HH',raw,raw.index(b'\xff\xc0')+5)
  assert max(h,w)<=2048
  tex.append((w,h))
 assert not any(k in doc for k in ('animations','cameras','skins'))
 return summary,pts.min(0),pts.max(0),tex
if __name__=='__main__':
 print(inspect('out/hall2.glb',True))

def compare():
 from mathutils.bvhtree import BVHTree
 def hull(data):
  return BVHTree.FromPolygons([tuple(v) for v in np.concatenate([x[0] for x in data])],np.vstack([data[0][1],data[1][1]+len(data[0][0])]),all_triangles=True)
 geometry.clear()
 old,lo,hi,_=inspect('refs/hall2.glb')
 first=hull(geometry)
 geometry.clear()
 new,mn,mx,maps=inspect('out/hall2.glb',True)
 second=hull(geometry)
 assert set(old)==set(new)
 assert all(old[o][:3]==new[o][:3] for o in new)
 assert np.array_equal(lo,mn) and np.array_equal(hi,mx)
 assert len(maps)<=6
 tri=sum(s[3] for s in new.values());shells=sum(s[4] for s in new.values())
 assert tri<=29790
 tests=[]
 def ray(origin,direction,kind):
  a=first.ray_cast(origin,direction)[3]; b=second.ray_cast(origin,direction)[3]
  assert a is not None and b is not None and abs(a-b)<.00001,(kind,origin,direction,a,b)
  tests.append(abs(a-b))
 for i in range(15):
  for j in range(15):
   x=-4.20+.6*i;y=.36+.6*j
   if abs(x-1.35)<.24 and .8<y<2.4:continue
   ray((x,.03,-y),(0,-1,0),'approach')
 for s in [-1,1]:
  for i in range(38):
   z=.3+i*.6
   for x in (1.16,1.76,2.36):
    if x>2 and any(s==S and abs(z-Z)<1 for S,Z in [(1,7),(-1,4.4),(1,13)]):continue
    ray((s*x,.03,z),(0,-1,0),'walk')
   if z<17.42:
    ray((0,.02,z),(s,0,0),'rail inner')
    ray((s*.81,.33,z),(0,-1,0),'rail top')
  for z in [17.5,17.72,18.3,19,20.18]:
   for y in [.11,.43,.82]:
    ray((0,y,z),(s,0,0),'pit wall')
 for x in [-.61,0,.61]:
  ray((x,.52,17.51),(0,1,0),'gate underside')
  for h in [.05,.2,.4,.84]:ray((x,h,19.2),(0,0,1),'backstop')
  ray((x,1,-.03),(0,-1,0),'foul line')
  ray((x,.06,19.8),(0,-1,0),'tray')
 def xyz(a):return '('+', '.join('%.3f'%x for x in a)+')'
 rows='\n'.join(f'| `{o}` | `{r[0]}` | `{r[1]}` | {r[3]:,} | {r[4]} | {maps[i][0]} × {maps[i][1]} |' for i,(o,r) in enumerate(new.items()))
 notes=f"""# hall2

**{tri:,} / 29,790 triangles** · {shells} loose shells · two embedded base-color JPEGs

| Object | Mesh | Material | Triangles | Shells | Texture |
|---|---|---|---:|---:|---:|
{rows}

Shell counts use connected vertices after welding exact position matches within each mesh. The bulbs, glass ornaments and rail sections account for most of them. Both meshes have normals and UVs. The two atlases use a 14 px gutter between painted regions.

## Program comparison with refs/hall2.glb

Both files use the object, mesh and material names above with identical assignments, identity transforms and origins at (0, 0, 0). Both have the same +Y-up bounds in metres, from {xyz(lo)} to {xyz(hi)}. Size is {xyz(hi-lo)}, with 0% change on each axis. The approach faces the pit along +Z in glTF.

All {len(tests)} surface samples matched within 0.01 mm across the approach, foul line, walkways, rails, opening, pit walls, cushion, backstop and tray. The center lane is open as in the source. The warm color seen through it on the sheet comes from the preview background.

## Finish

The tiny bulbs still look faceted close up. The lacquer reflections are painted and stay fixed as the camera moves.

Rebuild with `node blender.mjs make.py`. Add `-- checks` for extra inspection angles and geometry diagnostics.
"""
 with open('out/notes.md','w') as f:f.write(notes)
 print(notes)
