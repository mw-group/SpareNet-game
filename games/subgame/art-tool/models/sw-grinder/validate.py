from inspect_asset import glb
import numpy as np
from PIL import Image
from io import BytesIO
from movement import lengths
src,_=glb('refs/sw-hero.glb')
g,b=glb('out/sw-grinder.glb')
def raw(i):
 v=g['bufferViews'][i];j=v.get('byteOffset',0);return b[j:j+v['byteLength']]
def data(i):
 a=g['accessors'][i];buf=raw(a['bufferView'])
 return np.frombuffer(buf,{5126:'<f4',5123:'<u2',5121:'u1'}[a['componentType']]).reshape(a['count'],-1)
skin=g['skins'][0]
assert g['skins']==src['skins']
assert all(g['nodes'][n]==src['nodes'][n] for n in skin['joints'])
assert len(g['materials'])==len(g['images'])==len(g['textures'])==1
img=Image.open(BytesIO(raw(g['images'][0]['bufferView'])))
assert (img.size,img.format)==((1024,1024),'JPEG')
p=np.array(img.convert('RGB'));print('max RGB spread',np.ptp(p,axis=2).max())
idx=[g['nodes'][i]['name'] for i in skin['joints']]
total=0
for m in g['meshes']:
 n=m['name'];p=m['primitives'][0]
 assert set(p['attributes'])=={'POSITION','WEIGHTS_0','JOINTS_0','NORMAL','TEXCOORD_0'}
 P={a:data(v) for a,v in p['attributes'].items()}
 assert np.allclose(P['WEIGHTS_0'].sum(1),1)
 assert np.allclose(np.linalg.norm(P['NORMAL'],axis=1),1)
 assert (P['TEXCOORD_0']>0).all() and (P['TEXCOORD_0']<1).all()
 tags={idx[i] for i in P['JOINTS_0'][P['WEIGHTS_0']>0]}
 if n!='body':assert tags=={'knife':{'handR'},'stone':{'root'},'box':{'handL'},'blades':{'root'}}[n]
 triangles=len(data(p['indices']))//3;total+=triangles
 print(n,triangles,len(P['POSITION']),tags)
assert total<=3500
assert len(g['animations'])==6
for a in g['animations']:
 n=a['name'];N=lengths[n];trs={}
 for c in a['channels']:
  s=a['samplers'][c['sampler']]
  assert s['interpolation']=='LINEAR'
  t=data(s['input']).ravel()
  assert np.allclose(t,np.arange(N+1)/30)
  key=c['target'];bone=g['nodes'][key['node']]['name']
  z=data(s['output'])
  if key['path']=='rotation':assert np.allclose(np.linalg.norm(z,axis=1),1)
  if bone=='root':assert np.allclose(z,z[0])
  if n not in ['flinch','gives']:assert np.allclose(z[0],z[-1])
  trs[bone,key['path']]=z
 assert len(trs)==2*len(idx)
 if n=='talk':start={k:v[0] for k,v in trs.items()}
 if n in ['flinch','gives']:
  for k in start:
   assert np.array_equal(trs[k][0],start[k]) and np.array_equal(trs[k][-1],start[k])
 print(n,N/30,max(float(abs(x[0]-x[-1]).max()) for x in trs.values()))
assert Image.open('out/sheet.png').width==1600
