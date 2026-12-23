"""Read finished binary assets back, independently of Blender and their builders."""
from survey import read,parts
from pathlib import Path
from PIL import Image
from collections import Counter
from io import BytesIO
import hashlib,struct,numpy as np
limits={'jetty':420,'jetty-far':50,'rowboat':480,'oar':60,'wreck':1100,'wreck-far':90,'net':380,'roll':180,'buoy':260,'trap':180,'stake':70,'tidepost':420}
root=Path('out')
art=Path('tmp/coast.jpg').read_bytes()
board=Image.open(root/'sheet.png')
assert board.size[0]==1600
assert len(list(root.glob('*.glb')))==12
records=[]
for name,limit in limits.items():
 path=root/('m3-'+name+'.glb')
 near=name.removesuffix('-far')
 ref=read('refs/m3-'+near+'.glb')[0]
 v,f,j=read(path);v=v.astype(float)
 assert set(j['nodes'][0])=={'name','mesh'} and len(j['nodes'])==1
 assert j['meshes'][0]['name']=='hard' and len(j['meshes'])==1
 assert len(j['materials'])==len(j['textures'])==len(j['images'])==1
 m=j['materials'][0];assert m['name']=='set' and m.get('alphaMode','OPAQUE')=='OPAQUE'
 assert 'KHR_materials_unlit' in m['extensions'] and m['pbrMetallicRoughness']['baseColorTexture']=={'index':0}
 b=path.read_bytes();assert len(b)==struct.unpack_from('<I',b,8)[0]
 buf=b[28+struct.unpack_from('<I',b,12)[0]:]
 def view(i):
  q=j['bufferViews'][i];off=q['byteOffset'];return buf[off:off+q['byteLength']]
 jpg=view(j['images'][0]['bufferView'])
 im=Image.open(BytesIO(jpg))
 assert jpg==art and im.format=='JPEG' and im.size==(1024,1024) and im.mode=='RGB'
 primitive=j['meshes'][0]['primitives'][0]
 att=primitive['attributes']
 assert set(att)=={'POSITION','TEXCOORD_0','NORMAL'}
 assert len(f)<=limit and f.max()<len(v)
 def get(what,dim):
  return np.frombuffer(view(j['accessors'][att[what]]['bufferView']),'<f4').reshape(-1,dim).astype(float)
 normals=get('NORMAL',3)
 assert np.allclose(np.linalg.norm(normals,axis=1),1,atol=2e-5)
 uv=get('TEXCOORD_0',2);assert uv.min()>0 and uv.max()<1
 a,b,c=v[f].transpose(1,0,2);x,y,z=(1024*uv[f]).transpose(1,0,2)
 n=np.cross(b-a,c-a);area=np.linalg.norm(n,axis=1)
 assert area.min()>1e-8
 assert (((n/area[:,None])*normals[f[:,0]]).sum(1)>.998).all()
 pa=abs(np.linalg.det(np.stack((y-x,z-x),axis=1)))
 td=(pa/area)**.5
 assert td.min()>=70 or name!=near
 shells=parts(v,f)
 _,mapping=np.unique(v.round(5),axis=0,return_inverse=True)
 wf=mapping.ravel()[f]
 edges=Counter((a,b) for t in wf for a,b in zip(t,np.roll(t,-1)))
 assert max(edges.values())==1
 if name!=near:
  assert len(shells)==1 and all((b,a) in edges for (a,b) in edges)
  assert len(edges)//2==len(np.unique(wf))+len(wf)-2
 err=abs(np.ptp(v,0)/np.ptp(ref,0)-1).max()
 assert err<.05
 print('%-13s %4dt   %d shells   %4.2f%%  min %6.1f px/m'%(name,len(f),len(shells),err*100,td.min()))
 if name=='jetty':
  for end in [-4,4]:
   assert np.allclose(np.sort(v[(v[:,2]==end)&np.isclose(v[:,1],2.195),0])[[0,-1]],[-1.1,1.1])
 if name=='rowboat':
  for sg in (-1,1):
   assert (np.linalg.norm((v-[sg*.84,.84,.1]),axis=1)<.071).sum()>=4
 records.append(f'| m3-{name} | {len(f)} / {limit} | {len(shells)} |')
print('One shared JPEG',hashlib.sha256(art).hexdigest(), 'Board',board.size)
(root/'notes.md').write_text('''# The Drowned Coast

All twelve files embed the same 1024 × 1024 RGB JPEG. The unlit sheet uses a 512 × 512 reduction. Shells count connected pieces after welding UV and normal splits.

| Model | Triangles / limit | Shells |
| --- | ---: | ---: |
'''+'\n'.join(records)+'''

The jetty deck is level at 2.195 m and tiles every 8 m. The rowlock seats are centred at (±0.84, 0.84, 0.10) in game coordinates. The tidepost's gold band crosses 1.60 m.

## Reservations

The 60 m change is still visible from some angles. The distant jetty legs taper, and the wreck closes several spaces between ribs. The net floats look faceted close up. Some separate parts overlap slightly at their attachments.

Rebuild from the workspace root with `node blender.mjs make.py -- check`. The source paintings are included beside the script. Extra inspection renders go to `tmp/`.
''')
