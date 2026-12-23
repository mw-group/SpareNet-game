"""Delivery checks on the packed files, with positional welding for UV seams."""
from pathlib import Path
import json, struct
from collections import Counter
import numpy as np
from inspectglb import read
limits=dict(zip('letterbox letterbox-far chest chest-open crate cart well bell bell-cup dummy kite horn'.split(),[700,60,700,800,150,1200,900,350,420,700,900,800]))
def inspect(name,limit,paint):
 path=Path('out',name+'.glb')
 data=path.read_bytes()
 magic,version,total,k,typ=struct.unpack_from('<4sIII4s',data)
 assert (magic,version,total,typ)==(b'glTF',2,len(data),b'JSON')
 doc=json.loads(data[20:20+k])
 def get(i):
  a=doc['accessors'][i];bv=doc['bufferViews'][a['bufferView']]
  return np.frombuffer(data,dtype='H' if a['componentType']==5123 else 'f',count=bv['byteLength']//(2 if a['componentType']==5123 else 4),offset=k+28+bv['byteOffset']).reshape(a['count'],-1)
 def sizes(p):
  v=np.vstack([a for _,a,_,_ in read(p)])
  return np.ptp(v,axis=0)
 assert np.max(abs(sizes(path)/sizes(Path('refs',name.replace('-far','')+'.glb'))-1))<=.05,name
 assert all(set(n)=={'mesh','name'} for n in doc['nodes'])
 assert [m['name'] for m in doc['meshes']]==(['hard','hard-light'] if name=='chest-open' else ['hard'])
 assert [m['name'] for m in doc['materials']]==(['set','lit_shine'] if name=='chest-open' else ['set'])
 assert len(doc['images'])==len(doc['textures'])==1
 bv=doc['bufferViews'][doc['images'][0]['bufferView']]
 assert paint==data[k+28+bv['byteOffset']:][:bv['byteLength']]
 triangles=0;shells=0;min_ppm=1e6
 for idx,(_,v,f,groups) in enumerate(read(path)):
  p=doc['meshes'][idx]['primitives'][0];attr=p['attributes']
  assert set(attr)=={'POSITION','NORMAL','TEXCOORD_0'}
  assert np.allclose(np.linalg.norm(get(attr['NORMAL']),axis=1),1,atol=.0001)
  uv=get(attr['TEXCOORD_0'])[get(p['indices']).reshape(-1,3)]*1024
  assert np.all((uv>=4)&(uv<=1020))
  points=v[f]
  ar=np.linalg.norm(np.cross(points[:,1]-points[:,0],points[:,2]-points[:,0]),axis=1)
  assert min(ar)>1e-9
  ppm=np.sqrt(abs(np.linalg.det(uv[:,1:]-uv[:,0:1]))/ar)
  min_ppm=min(min_ppm,float(min(ppm)))
  edges=Counter((a,b) for t in f for a,b in zip(t,np.roll(t,-1)))
  assert max(edges.values())==1
  if name=='letterbox-far':
   assert len(groups)==1 and all(edges[b,a]==1 for a,b in edges)
  triangles+=len(f);shells+=len(groups)
 assert triangles<=limit and min_ppm>=70,(name,triangles,min_ppm)
 print(name,triangles,'triangles,',shells,'shells, minimum',round(min_ppm,1),'px/m')
 return triangles,shells

def write():
 paint=Path('atlas.jpg').read_bytes()
 assert paint.startswith(b'\xff\xd8')
 lines=['# Lost Letters · Courier props','',
 'All 12 files embed the same 1024 × 1024 JPEG. The unlit sheet uses a 512 × 512 copy. Counts join vertices split at UV or normal seams.','',
 '| Model | Triangles | Limit | Shells |','|---|---:|---:|---:|']
 for name,limit in limits.items():
  tris,count=inspect(name,limit,paint)
  lines.append(f'| {name} | {tris} | {limit} | {count} |')
 lines+=['','The open chest includes 22 triangles in its separate lit surface. The far letterbox is closed. The near post, well, dummy and frame extend below the ground line shown on the sheet.','',
 '## Remaining compromises','',
 'The far crown is more pointed. The well’s stone pattern repeats at the sides. The open lid follows the reference’s diagonal swing, so it appears to balance on one corner. Fitted pieces meet inside their sockets, especially the windlass and the grip.','']
 Path('out/notes.md').write_text('\n'.join(lines))
if __name__=='__main__':write()
