import collections,hashlib,io,struct,json
import numpy as np
from PIL import Image
from pathlib import Path
from inspectrefs import parse
def count_islands(verts,indices):
 unique,idx=np.unique(verts,return_inverse=True,axis=0)
 def find(i):
  while parent[i]!=i:
   parent[i]=parent[parent[i]]
   i=parent[i]
  return i
 parent=list(range(len(unique)))
 for a,b,c in idx.flatten()[indices]:
  parent[find(b)]=find(a);parent[find(c)]=find(a)
 return len({find(i) for i in range(len(unique))})
def parts(d):
 return [(n['name'],d['meshes'][n['mesh']]['name'],[d['materials'][p['material']]['name'] for p in d['meshes'][n['mesh']]['primitives']]) for n in d['nodes']]
def bbox(d,read):
 p=np.vstack([read(p['attributes']['POSITION']) for m in d['meshes'] for p in m['primitives']])
 return np.array([np.min(p,0),np.max(p,0)])
def vec(v):
 return '('+', '.join('%.4f'%t for t in v)+')'
def report():
 limits=json.load(open('tmp/limits.json'))
 lines=['# Tallow Street','', 'Blender 5.1 · metre units · glTF +Y up · unlit Base Color · one 1024 × 1024 JPEG, quality 97, 4∶4∶4. The same UV regions and 12-pixel gutters serve every file.','', '## Export checks','', 'The script read back both GLBs for every pair. It compared the object names, mesh data names, assigned materials, node transforms, and all six bounds measured from the vertex buffers. Boxes below are in glTF X, Y, Z order. Shells are connected components within each object after welding identical positions across UV and normal splits.','', '| File | Triangles / limit | Shells | Objects → materials | Mesh names | Origin | Largest box error |','|---|---:|---:|---|---|---|---:|']
 rows=['','## Measured bounds in metres','','| File | Reference min to max | Export min to max |','|---|---|---|']
 tex=Path('tmp/tallow.jpg').read_bytes()
 stats={}
 for key,limit in limits.items():
  file='p-'+key+'.glb'
  ref,rd=parse('refs/'+file);model,get=parse('out/'+file)
  assert parts(model)==parts(ref)
  assert model['nodes']==ref['nodes'] and all(set(n)=={'name','mesh'} for n in model['nodes'])
  assert not {'animations','cameras','skins'}.intersection(model)
  assert len(model['images'])==len(model['textures'])==1
  assert model['images'][0]['mimeType']=='image/jpeg'
  b=Path('out/'+file).read_bytes()
  start=struct.unpack_from('<I',b,12)[0]+28
  view=model['bufferViews'][model['images'][0]['bufferView']]
  off=view.get('byteOffset',0)+start
  image=b[off:off+view['byteLength']]
  assert image==tex
  im=Image.open(io.BytesIO(image))
  assert im.format=='JPEG' and im.size==(1024,1024)
  for mat in model['materials']:
   assert mat['pbrMetallicRoughness']['baseColorTexture']=={'index':0}
   assert 'KHR_materials_unlit' in mat['extensions']
  a=bbox(ref,rd);c=bbox(model,get)
  diff=abs(a-c).max()
  assert diff<.00001
  shells=0;tri=0
  for m in model['meshes']:
   for q in m['primitives']:
    assert set(q['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'} and 'targets' not in q
    pos,n,uv=(get(q['attributes'][k]) for k in ['POSITION','NORMAL','TEXCOORD_0'])
    assert np.max(abs(np.linalg.norm(n,axis=1)-1))<.0001
    assert (uv>=0).all() and (uv<=1).all()
    ix=get(q['indices']).reshape(-1,3)
    assert ix.max()<len(pos)
    u,v,w=uv[ix].transpose(1,0,2)
    areas=(v-u)[:,0]*(w-u)[:,1]-(v-u)[:,1]*(w-u)[:,0]
    if np.min(abs(areas))<1e-11:print('collapsed uv',key,(abs(areas)<1e-11).sum())
    tri+=len(ix);shells+=count_islands(pos,ix)
  assert tri<=limit
  stats[key]=tri
  pairing='<br>'.join(f'`{obj}` → `{mat[0]}`' for obj,mesh,mat in parts(model))
  meshes=', '.join('`'+mesh+'`' for obj,mesh,mat in parts(model))
  lines.append(f'| {file} | {tri:,} / {limit:,} | {shells} | {pairing} | {meshes} ✓ | matched | {diff*1000:.4f} mm |')
  rows.append(f'| {file} | {vec(a[0])} to {vec(a[1])} | {vec(c[0])} to {vec(c[1])} |')
 lines+=['', f'**{sum(stats.values()):,} triangles total.** Each file contains the same {len(tex):,}-byte JPEG. Its SHA-256 digest is `{hashlib.sha256(tex).hexdigest()}`.','', 'All object transforms are identity. The offset lamppost, rearward bench, and buried tree roots retain the original placement. The table flame and lamp glass use `hard-light` with `lit_shine`.']+rows+['','## Art review','','The sack weave and the bark at the forks get soft up close. The quilt is a two-sided drape and its hem still looks angular from the side. Repeated grain and metal highlights are visible on the shared trims.','', 'The sheet uses unlit renders of the exported files. Display scales vary. Background and contact shadows belong to the sheet only.','']
 Path('out/notes.md').write_text('\n'.join(lines))
 json.dump(stats,open('tmp/stats.json','w'))
 print('VERIFIED',stats)
if __name__=='__main__':report()
