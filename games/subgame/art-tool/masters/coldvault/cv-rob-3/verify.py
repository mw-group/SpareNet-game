from check import geo,count,data
from package import read
import numpy as np
import io,json
from PIL import Image

def joints(g):
 return [g['nodes'][j]['name'] for j in g['skins'][0]['joints']]
def clips(g,b):
 result={}
 for a in g.get('animations',[]):
  times=[data(g,b,s['input'])[:,0] for s in a['samplers']]
  result[a['name']]=max(t[-1] for t in times)-min(t[0] for t in times)
 return result
def look(g,b,dims):
 P,F=geo(g,b)
 edges=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])
 print(len(P),'vertices after welding across UVs,',len(F),'triangles,',int((np.linalg.norm(edges,axis=1)<1.e-11).sum()),'degenerate')
 print(P.min(0),P.max(0))
 for prim in g['meshes'][0]['primitives']:
  attr=prim['attributes']
  assert set(attr)==set('POSITION NORMAL TEXCOORD_0 JOINTS_0 WEIGHTS_0 TANGENT'.split())
  assert all(np.isfinite(data(g,b,v)).all() for v in attr.values())
  for a in ['TANGENT','NORMAL']:
   length=np.linalg.norm(data(g,b,attr[a])[:,:3],axis=1)
   print(a,length.min(),length.max())
   assert np.max(abs(length-1))<1.e-3
  assert np.max(abs(1-data(g,b,attr['WEIGHTS_0']).sum(1)))<1.e-5
  assert np.max(data(g,b,attr['JOINTS_0']))<len(joints(g))
  assert 'targets' not in prim
  uv=data(g,b,attr['TEXCOORD_0']);assert uv.min()>=0 and uv.max()<=1
 assert len(g['meshes'])==1 and g['meshes'][0]['name']=='body' and 'cameras' not in g and 'extensionsUsed' not in g
 assert len(g['images'])==3*len(g['materials'])
 for im in g['images']:
  v=g['bufferViews'][im['bufferView']]
  a=v.get('byteOffset',0);p=Image.open(io.BytesIO(b[a:a+v['byteLength']]))
  assert p.size==(dims,dims) and p.format=='JPEG'
  check=io.BytesIO();Image.new('RGB',(16,16)).save(check,'JPEG',quality=95)
  assert p.quantization==Image.open(check).quantization
 return len(F),count(P,F),P[:,1].max()*g['nodes'][0]['scale'][1]
ref,rb=read('refs/cv-moves.glb')
g,b=read('out/cv-rob-3.glb')
f,fb=read('out/cv-rob-3-far.glb')
T,N,height=look(g,b,4096);t,n,h=look(f,fb,1024)
assert T<=40000 and t<=9000
assert joints(ref)==joints(g)==joints(f)
assert g['nodes']==f['nodes'] and g['nodes'][1:]==ref['nodes'][1:]
ib=lambda g,b:data(g,b,g['skins'][0]['inverseBindMatrices'])
assert np.array_equal(ib(ref,rb),ib(g,b)) and np.array_equal(ib(ref,rb),ib(f,fb))
assert clips(ref,rb)==clips(g,b) and not f.get('animations')
for a,ar in zip(g['animations'],ref['animations']):
 assert a['channels']==ar['channels'] and len(a['samplers'])==len(ar['samplers'])
 for l,r in zip(a['samplers'],ar['samplers']):
  for k in ('input','output'):assert np.array_equal(data(g,b,l[k]),data(ref,rb,r[k]))
print(T,N,height,t,n,h)
hits=np.load('tmp/clearance.npy')
names=['bind']
for key in sorted(clips(g,b)):names.extend([key]*(1 if not clips(g,b)[key] else 9))
assert len(hits)==len(names)
depths=hits.min(axis=(1,2,3));issues={key:float(-min(depths[i] for i,v in enumerate(names) if v==key)) for key in sorted(set(names)) if min(depths[i] for i,v in enumerate(names) if v==key)<-20}
print(issues)
summary=', '.join('`%s` (%.0f mm)'%(key,value) for key,value in issues.items())
clearance=f'The signed distance estimate across {len(hits)} sampled poses reached {max(0,-depths.min()):.1f} mm of rope penetration.'+(' Samples above 20 mm occurred in '+summary+'.' if issues else ' No sampled rope vertex exceeded 20 mm.')
readout=f'''# The Strong One · cv-rob-3

| Export | Triangles | Connected shells | Embedded textures |
| --- | ---: | ---: | --- |
| Main | {T:,} | {N} | body and head, 4096 × 4096 each |
| Far | {t:,} | {n} | one combined 1024 × 1024 atlas |

Both use base color, tangent normal (+Y), and occlusion, roughness and metallic in RGB. All nine JPEGs match the quality 95 quantization tables. Shell counts weld coincident vertices across material and UV seams. The main shell runs from the soles through the hands to the crown. Individual laces, hardware, rope coils and sewn details contribute to the count.

The bind figure stands {height:.3f} m in the main export. Both files use the same uniform scale on `root`. The rifle is a fitting prop for the sheet and motion review only.

## Rig check

`verify.py` read the final GLBs against `refs/cv-moves.glb`. All {len(joints(g))} joint names match in order in both files. Parent links and inverse bind matrices match. All {len(clips(g,b))} action names and durations match in the main export, with zero difference in every sampler time and value. The far export has no actions.

The two aim clips are single poses. The sheet shows run-f, crouch-f, rifle-fire, rifle-reload, work, out-back, glad and stand-1 in reading order.

## Remaining limitations

I sampled every action with a rifle at `hold.R`. The shared motion brings the arms across the rope. {clearance} This check covers the main coils at sampled times. It cannot rule out every intermediate contact. The beard edge and finger bends are the weakest areas up close. I have not verified a universal 4 mm surface gap or removed every covered triangle at moving attachments.

## Duration comparison

| Clip | Reference seconds | Main seconds |
| --- | ---: | ---: |
'''
for name,v in clips(ref,rb).items():readout+=f'| {name} | {v:.4f} | {clips(g,b)[name]:.4f} |\n'
open('out/notes.md','w').write(readout)
