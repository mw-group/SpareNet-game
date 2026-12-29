"""Independent checks against the emitted buffers, including welded shell counts."""
from collections import Counter
from pathlib import Path
from ref import GL,arms
import numpy as np
from io import BytesIO
def shells(g):
 result=0
 for mesh in g.j['meshes']:
  p=mesh['primitives'][0];point=g.arr(p['attributes']['POSITION'])
  _,idx=np.unique(point,axis=0,return_inverse=True)
  ids=idx.reshape(-1)[g.arr(p['indices']).reshape(-1,3)]
  ed=np.vstack([ids[:,[0,1]],ids[:,[1,2]],ids[:,[2,0]]])
  components=np.arange(len(point))
  for _ in range(120):
   before=components.copy()
   np.minimum.at(components,ed[:,0],components[ed[:,1]])
   np.minimum.at(components,ed[:,1],components[ed[:,0]])
   components=components[components]
   if np.array_equal(before,components):break
  result+=len(set(components[ed.ravel()]))
 return result
def test(kind):
 from PIL import Image
 g=GL(f'out/{kind}-sniper-bolt.glb')
 images=[]
 assert len(g.j['images'])==3 and len(g.j['materials'])==1
 for record in g.j['images']:
  v=g.j['bufferViews'][record['bufferView']];i=v.get('byteOffset',0)
  data=g.b[i:i+v['byteLength']];images.append(data)
  im=Image.open(BytesIO(data))
  assert im.format=='JPEG' and im.size==(4096,4096)
  print(record['name'],len(data),im.size)
 assert all(k not in g.j for k in ['cameras','lights','extensionsUsed'])
 assert (kind=='w')==('skins' not in g.j)
 cnt=0;geom=[]
 for m in g.j['meshes']:
  p=m['primitives'][0];att=p['attributes']
  assert 'COLOR_0' not in att and 'targets' not in p
  t=g.arr(att['TANGENT']);n=g.arr(att['NORMAL']);v=g.arr(att['POSITION'])
  geom.append(v)
  assert np.max(abs(np.linalg.norm(t[:,:3],axis=1)-1))<.001
  assert np.max(abs((n*t[:,:3]).sum(1)))<.001
  assert np.abs(t[:,3]).min()==1
  uv=g.arr(att['TEXCOORD_0']);assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1
  f=g.arr(p['indices']).reshape(-1,3)
  assert np.abs(np.linalg.det(uv[f[:,1:]]-uv[f[:,:1]])).min()>1e-12
  cnt+=len(f)
  if kind=='vm':assert (g.arr(att['WEIGHTS_0'])[:,0]==1).all()
 assert cnt<=dict(vm=34000,w=7000)[kind]
 print(kind,cnt,shells(g),'shells')
 old=Path(f'out-low/{kind}-sniper-bolt.glb')
 if old.exists():
  ref=GL(old)
  size=np.ptp(np.vstack(geom),axis=0)
  oldsize=np.ptp(np.vstack([ref.arr(m['primitives'][0]['attributes']['POSITION']) for m in ref.j['meshes']]),axis=0)
  print('Extent in m',size,'size change in %',100*(size/oldsize-1))
  assert np.max(abs(size/oldsize-1))<=.05
  assert [m['name'] for m in g.j['meshes']]==[m['name'] for m in ref.j['meshes']]
  if kind=='vm':
   assert g.ns[:49]==ref.ns[:49]==arms.ns[:49]
   assert len(g.j['animations'])==len(ref.j['animations'])==12
   for a,b in zip(g.j['animations'],ref.j['animations']):
    assert a['name']==b['name'] and a['channels']==b['channels']
    for s,q in zip(a['samplers'],b['samplers']):
     for item in ['input','output']:assert np.array_equal(g.arr(s[item]),ref.arr(q[item]))
    print(a['name'],'all keys preserved')
 return images
if __name__=='__main__':assert test('vm')==test('w')
