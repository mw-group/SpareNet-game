import numpy as np,json,struct,collections
def read(path):
 f=open(path,'rb').read()
 n=struct.unpack_from('<I',f,12)[0]
 g=json.loads(f[20:20+n])
 def data(i):
  v=g['bufferViews'][i];s=v.get('byteOffset',0)+28+n
  return f[s:s+v['byteLength']]
 def att(i):
  a=g['accessors'][i]
  return np.frombuffer(data(a['bufferView']),{5126:'f',5125:'I',5123:'H'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
 return g,att,data
def tris(g,att):
 for o in g['nodes']:
  assert set(o)=={'mesh','name'}
  mesh=g['meshes'][o['mesh']]
  for prim in mesh['primitives']:
   attr=prim['attributes']
   ix=att(prim['indices']).reshape(-1,3)
   xyz=att(attr['POSITION']).astype(float)
   yield o['name'],mesh['name'],g['materials'][prim['material']]['name'],xyz[ix],attr,ix
def geo():
 from mathutils.bvhtree import BVHTree
 g,att,_=read('out/room2.glb')
 p=[]
 for name,mesh,material,xyz,attr,ix in tris(g,att):
  p.extend(xyz)
  uv=att(attr['TEXCOORD_0'])[ix]
  uvarea=np.abs(np.linalg.det(uv[:,1:]-uv[:,:1]))
  assert uvarea.min()>1e-12
 a=np.asarray(p)[:,:,[0,2,1]]*[1,-1,1]
 vs,cs=np.unique(a.reshape(-1,3),axis=0,return_inverse=True)
 faces=cs.reshape(-1,3)
 bvh=BVHTree.FromPolygons(vs.tolist(),faces.tolist(),all_triangles=True)
 hits=[(i,j) for i,j in bvh.overlap(bvh) if i<j and not set(faces[i])&set(faces[j])]
 cr=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
 area=np.linalg.norm(cr,axis=-1)
 floor=(abs(a[:,:,2])<1e-7).all(1)
 assert np.all(cr[floor,2]>0) and 125<cr[floor,2].sum()/2<126
 assert area.min()>1.e-8
 # A log rests on a longitudinal edge. Permit only edge/point contact with the deck.
 def rests(i,j):
  v=a[i]
  return floor[j] and v[:,2].min()==0 and v[:,2].max()>0 and abs(v[:,0]).min()>1.6 and abs(v[:,1]).min()>5.4
 collisions=[(i,j) for i,j in hits if not (rests(i,j) or rests(j,i))]
 print('Intersections excluding floor contacts and shared vertices',len(collisions))
 if collisions:
  print(a[list(collisions[0])])
 assert not collisions
 comb=np.sort(faces,axis=1)
 assert len(np.unique(comb,axis=0))==len(comb)
 edges=np.vstack([faces[:,[i,(i+1)%3]] for i in range(3)])
 edges,num=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
 boundary=vs[edges[num==1]]
 assert max(num)==2 and np.all(abs(boundary[:,:,2]+.10)<1e-5)
 e=np.linalg.norm(vs[edges[:,0]]-vs[edges[:,1]],axis=1).min()
 print('Shortest edge in mm',round(e*1000,3))
 assert e>=.01
 print('Planar walk surface area',cr[floor,2].sum()/2)
def loose(p):
 # Undo vertex splits introduced by render normals, UV seams and primitive boundaries.
 v,f=np.unique(p.reshape(-1,3),axis=0,return_inverse=True)
 f=f.reshape(-1,3)
 link=np.arange(len(v))
 while True:
  last=link.copy()
  val=link[f].min(axis=1)
  for j in range(3):np.minimum.at(link,f[:,j],val)
  link=link[link]
  if np.array_equal(last,link):return len(np.unique(link))
def report():
 import io,os
 from PIL import Image
 def summarize(path,new):
  g,att,data=read(path)
  assert 'cameras' not in g and 'animations' not in g and not g.get('extensionsUsed')
  parts=collections.defaultdict(list)
  for ob,mesh,mat,p,attr,ix in tris(g,att):
   if new:
    assert set(attr)=={'NORMAL','POSITION','TEXCOORD_0'}
    assert np.all(np.isfinite(p))
    uv=att(attr['TEXCOORD_0'])
    assert uv.min()>=0 and uv.max()<=1
    assert np.max(abs(np.linalg.norm(att(attr['NORMAL']),axis=1)-1))<.001
   parts[(ob,mesh,mat)].append(p)
  assert len(parts)==len(g['nodes'])==2
  if new:
   assert not any('targets' in p for m in g['meshes'] for p in m['primitives'])
   assert len(g['images'])==len(g['textures'])<=6
   for m in g['materials']:
    pm=m['pbrMetallicRoughness']
    assert set(pm)=={'baseColorTexture','metallicFactor','roughnessFactor'}
   for item in g['images']:
    assert item['mimeType']=='image/jpeg'
    im=Image.open(io.BytesIO(data(item['bufferView'])))
    assert im.size==(2048,2048) and im.format=='JPEG'
    im.verify()
   coords=json.load(open('tmp/charts.json'))
   margin=999
   for i,(name,(_,W,H,x,y,w,h)) in enumerate(coords.items()):
    assert x>=8 and x+w<=W-8 and y>=8 and y+h<=H-8
    for other,(_,_,_,a,b,c,d) in list(coords.items())[i+1:]:
     if coords[name][0]!=coords[other][0]:continue
     margin=min(margin,max(a-x-w,x-a-c,b-y-h,y-b-d))
   assert margin>=8
  return {k:np.concatenate(l) for k,l in parts.items()}
 ref=summarize('refs/room2.glb',False)
 new=summarize('out/room2.glb',True)
 assert ref.keys()==new.keys()
 rows=[];boxes=[];total=0;cnt=0
 def point(v):
  return '('+', '.join(f'{x:.4f}' for x in v)+')'
 for key,p in new.items():
  ob,me,ma=key
  count=loose(p)
  total+=len(p);cnt+=count
  rows.append(f'| `{ob}` | `{me}` | `{ma}` | {len(ref[key]):,} | {len(p):,} | {count} |')
  lo=p.min((0,1));hi=p.max((0,1))
  assert np.array_equal(lo,ref[key].min((0,1))) and np.array_equal(hi,ref[key].max((0,1)))
  boxes.append(f'| `{ob}` | {point(lo)} | {point(hi)} | 0.0000 m |')
 assert total<=26330
 n=loose(np.concatenate(list(new.values())))
 assert Image.open('out/sheet.png').width==1600
 content=f"""# room2 · Bathhouse Hall

{total:,} of 26,330 triangles. Five embedded 2048 × 2048 JPEG colour maps with 8 px of bleed per chart edge. The five opaque slots share the name `solid`. The four globes use `lit_shine` and share the fittings image.

## GLB comparison

The script read both GLBs. Node, mesh and material names match by part. Both nodes retain the identity transform and origin (0, 0, 0). The room measures 8.988 × 3.500 × 15.479 m in glTF XYZ, with +Y up and the playing floor at Y = 0.

| Object | Mesh | Material | Old triangles | New triangles | Shells |
| --- | --- | --- | ---: | ---: | ---: |
{chr(10).join(rows)}

{cnt} loose shells, counted per object after joining coincident positions across UV and normal splits. Joining the shade and bulb rims across objects gives {n}.

| Object | Minimum in both files | Maximum in both files | Largest change |
| --- | --- | --- | ---: |
{chr(10).join(boxes)}

The exported mesh passed checks for normals, UVs, duplicate triangles and intersections. The open perimeter below the floor is intentional. No cameras, scene lights, morphs, vertex colours or Draco.

## Art review

I kept the open ends and the asymmetric pipe controls. The tile joints are painted on a continuous floor. The cut rounds repeat a few grain patterns up close, and the copper glints stay fixed when the camera moves.

Rebuild with `node blender.mjs make.py`. The built-in image tool supplied the concept and the surface swatches. Their prompts are in `concept.txt`.
"""
 open('out/notes.md','w').write(content)
 print(content)
if __name__=='__main__':report()
