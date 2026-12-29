from inspectref import load
from PIL import Image
from io import BytesIO
import numpy as np,struct,os
p='out/cv-map-south.glb'
j,read=load(p)
print('asset',j['asset'])
print('nodes',j['nodes'])
raw=open(p,'rb').read()
_,v,l,n=struct.unpack('<4sIII',raw[:16])
assert v==2 and l==len(raw)
assert all('matrix' not in nd and 'translation' not in nd and 'scale' not in nd for nd in j['nodes'])
assert 'cameras' not in j and 'extensionsRequired' not in j
for im in j['images']:
 b=j['bufferViews'][im['bufferView']]
 off=n+28+b['byteOffset']
 img=Image.open(BytesIO(raw[off:off+b['byteLength']]))
 assert img.size==(2048,2048) and img.format=='JPEG'
 print(im['name'],img.size,img.format,b['byteLength'])
 assert img.quantization[0][:4]==[2,1,1,2],img.quantization[0][:4]
 img.load()
assert len(j['materials'])<=14 and len(j['images'])==3*len(j['materials'])
for m in j['materials']:
 mr=m['pbrMetallicRoughness']
 assert m['occlusionTexture']['index']==mr['metallicRoughnessTexture']['index']
 assert len({m['occlusionTexture']['index'],m['normalTexture']['index'],mr['baseColorTexture']['index']})==3
colors=[];total=0
for mesh in j['meshes']:
 for prim in mesh['primitives']:
  a=prim['attributes']
  assert set(a)=={'POSITION','NORMAL','TEXCOORD_0','COLOR_0','TANGENT'}
  assert not prim.get('targets')
  n=read(a['NORMAL']);t=read(a['TANGENT'])
  assert np.max(abs((t[:,:3]*n).sum(1)))<1e-4
  assert np.max(abs(np.linalg.norm(t[:,:3],axis=1)-1))<1e-4 and set(np.unique(t[:,3]))<={-1,1}
  colors.append(read(a['COLOR_0'])[:,:3]/65535.)
  total+=read(prim['indices']).size//3
  assert np.max(np.abs(np.linalg.norm(read(a['NORMAL']),axis=1)-1.))<1e-5
  for k in a.values():assert j['bufferViews'][j['accessors'][k]['bufferView']]['byteOffset']%4==0
colors=np.concatenate(colors)
print('tris',total,'color',colors.min(0),colors.max(0))
print('sheet',Image.open('out/sheet.png').size)
assert total<=220000
