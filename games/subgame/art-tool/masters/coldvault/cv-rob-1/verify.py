"""Read the delivered bytes independently of Blender and compare every channel."""
import json,struct,io
from pathlib import Path
import numpy as np
from PIL import Image
def parse(p):
 data=Path(p).read_bytes()
 magic,ver,size,n,kind=struct.unpack_from('<4sIIII',data)
 assert (magic,ver,size,kind)==(b'glTF',2,len(data),0x4e4f534a)
 g=json.loads(data[20:20+n]);raw=memoryview(data)[n+28:]
 def view(i):
  v=g['bufferViews'][i];j=v.get('byteOffset',0)
  return raw[j:j+v['byteLength']]
 def array(i):
  a=g['accessors'][i]
  d={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
  return np.frombuffer(view(a['bufferView']),dtype=d,offset=a.get('byteOffset',0)).reshape(a['count'],-1)
 return g,array,view
def bones(doc):return [doc['nodes'][i]['name'] for i in doc['skins'][0]['joints']]
def duration(a,arr):
 times=[arr(s['input']) for s in a['samplers']]
 return float(max(t.max() for t in times)-min(t.min() for t in times))
ref,refdat,rv=parse('refs/cv-moves.glb')
stats=json.load(open('tmp/stats.json'))
for lod,suffix in enumerate(['','-far']):
 g,arr,view=parse('out/cv-rob-1'+suffix+'.glb')
 assert bones(g)==bones(ref)
 assert np.array_equal(arr(g['skins'][0]['inverseBindMatrices']),refdat(ref['skins'][0]['inverseBindMatrices']))
 assert g['nodes']==ref['nodes']
 assert len(g['meshes'])==1 and g['meshes'][0]['name']=='body'
 assert not g.get('cameras') and not g.get('extensionsUsed')
 assert len(g['images'])==[6,3][lod]
 assert [m['name'] for m in g['materials']]==[['body','head'],['body']][lod]
 for im in g['images']:
  tex=Image.open(io.BytesIO(view(im['bufferView'])))
  assert tex.format=='JPEG' and tex.size==([4096,1024][lod],)*2
  tex.verify()
 count=0
 for p in g['meshes'][0]['primitives']:
  at={k:arr(i) for k,i in p['attributes'].items()}
  assert set(at)=={'POSITION','NORMAL','JOINTS_0','WEIGHTS_0','TEXCOORD_0'}
  assert not p.get('targets')
  assert all(np.isfinite(v).all() for v in at.values())
  assert np.allclose(at['WEIGHTS_0'].sum(1),1,atol=.00001)
  assert at['JOINTS_0'].max()<len(bones(g))
  ix=arr(p['indices']).reshape(-1,3)
  count+=len(ix)
  n=np.linalg.norm(at['NORMAL'],axis=1)
  assert abs(n-1).max()<.0001
  pos=at['POSITION'];uv=at['TEXCOORD_0']
  print('bounds',suffix,pos.min(0),pos.max(0),'UV',uv.min(0),uv.max(0))
  pt=pos[ix]
  area=np.linalg.norm(np.cross(pt[:,1]-pt[:,0],pt[:,2]-pt[:,0]),axis=1)
  print('collapsed',int(np.sum(area<1e-11)))
 assert count==stats[lod][0] and count<=[40000,9000][lod]
 if lod:assert not g.get('animations')
 else:
  acts=ref['animations']
  assert len(g['animations'])==len(acts)
  report=[]
  for a,r in zip(g['animations'],acts):
   assert a['name']==r['name'] and a['channels']==r['channels']
   t=duration(a,arr);tr=duration(r,refdat)
   assert t==tr
   for s,rs in zip(a['samplers'],r['samplers']):
    assert all(np.array_equal(arr(s[key]),refdat(rs[key])) for key in ['input','output'])
   report.append(f"| {a['name']} | {tr:.6f} | {t:.6f} |")
sz=Image.open('out/sheet.png').size
assert sz[0]==1600
doc=f"""# Vault crew · Lead

| File | Triangles | Loose shells | Maps |
| --- | ---: | ---: | --- |
| cv-rob-1.glb | {stats[0][0]:,} | {stats[0][1]} | body and head, each 4096 × 4096 |
| cv-rob-1-far.glb | {stats[1][0]:,} | {stats[1][1]} | body, 1024 × 1024 |

Shells are connected components before the exporter splits UV seams. The jacket, sleeves and trousers form one surface. Most separate pieces are hair locks, hardware and webbing. Each set contains base colour, tangent normal (+Y) and packed occlusion, roughness and metalness in RGB. All are embedded JPEG at quality 95.

## Review

I checked a sample pose from every action with a temporary rifle at hold.R. The sheet uses the prop in the firing, reload and standing views. The GLBs contain only the character. The rifle crosses the figure in some clips intended for other activities.

The coat can pull tight in deep crouches. Hair locks can look regular at the nape. The master passed a 4 mm rest-pose check along the normals from triangle centres to other shells facing the same way (normal dot product above 0.93). This check does not cover every point. Intersections and buried surfaces may remain around the hair, scarf and hardware.

I tested strap, webbing and welt vertices against the jacket and shoulder surface at 60 fps across 3,054 frames. Maximum inward distances along the nearest surface normal were 12.53 mm, 4.03 mm and 11.97 mm respectively. This test covers those panels only. Run `node blender.mjs make.py -- cached clearance` to repeat it.

## Rig comparison

verify.py read both exported GLBs and refs/cv-moves.glb. All {len(bones(ref))} bone names, parent links, rest transforms and inverse bind matrices match in both files. The far mesh has no animations. The master matches all {len(acts)} action names and lengths, including the two zero-duration aim poses. Channel targets, key times and values also match.

| Action | Reference seconds | Master seconds |
| --- | ---: | ---: |
"""+'\n'.join(report)+"""

## Rebuild

Run `node blender.mjs make.py` in the model directory. The imagegen sources and prompts live in `paint/`. The lower rows show run-f, crouch-f, rifle-fire, rifle-reload, work, out-back, glad and stand-1, in that order. Use `node blender.mjs make.py -- cached poses` for the motion contact sheets and `node blender.mjs make.py -- reload` for a separate reimport check.
"""
Path('out/notes.md').write_text(doc)
print('validated',stats,sz,len(report))
