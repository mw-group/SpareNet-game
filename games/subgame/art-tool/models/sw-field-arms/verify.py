from pathlib import Path
from collections import Counter
import numpy as np, json, io,struct
from PIL import Image
def inspect(path):
 b=path.read_bytes()
 magic,version,L,n,m=struct.unpack_from('<4sIII4s',b,0)
 assert magic==b'glTF' and version==2 and len(b)==L and m==b'JSON'
 j=json.loads(b[20:20+n]);assert 'skins' not in j and 'animations' not in j
 def raw(i):
  v=j['bufferViews'][i];s=28+n+v.get('byteOffset',0);return b[s:s+v['byteLength']]
 def attr(i):
  a=j['accessors'][i];return np.frombuffer(raw(a['bufferView']),{5126:'<f4',5123:'<u2'}[a['componentType']]).reshape(a['count'],-1)
 assert len(j['images'])==len(j['textures'])==1
 img=Image.open(io.BytesIO(raw(j['images'][0]['bufferView'])))
 assert img.size==(512,512)
 if img.mode=='RGBA':assert set(np.unique(np.array(img)[:,:,3]))=={0,255}
 print(path,img.format,img.size)
 rows=[]
 for mesh in j['meshes']:
  p=mesh['primitives'][0];a=p['attributes'];V=attr(a['POSITION']);F=attr(p['indices']).reshape(-1,3);N=attr(a['NORMAL']);uv=attr(a['TEXCOORD_0'])
  assert set(a)=={'POSITION','NORMAL','TEXCOORD_0'}
  assert np.isfinite(V).all() and np.isfinite(uv).all() and uv.min()>0 and uv.max()<1
  assert np.allclose(np.linalg.norm(N,axis=1),1,atol=.001)
  v,ix=np.unique(V,axis=0,return_inverse=True);f=ix.ravel()[F]
  edges=Counter(tuple(sorted(pair)) for r in f for pair in zip(r,np.roll(r,-1)))
  groups={i:i for i in range(len(v))}
  def root(i):
   while i!=groups[i]:i=groups[i]
   return i
  for k,l in edges:groups[root(k)]=root(l)
  shells=len(set(root(i) for i in groups))
  q=v[f];area=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)
  assert area.min()>1e-9
  print(mesh['name'],len(f),'tris',len(v),'positions',shells,'shells, edges',dict(Counter(edges.values())), 'bounds',v.min(0).round(4),v.max(0).round(4))
  rows.append([mesh['name'],len(f),shells])
 return rows
if __name__=='__main__':
 stats={}
 for f in sorted(Path('out').glob('*.glb')):stats[f.stem[3:]]=inspect(f)
 json.dump(stats,open('tmp/verified.json','w'))
