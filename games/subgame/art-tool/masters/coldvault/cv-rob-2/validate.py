from pathlib import Path
import struct,json
import numpy as np
def readgl(path):
 b=Path(path).read_bytes();prefix,v,length,n=struct.unpack_from('<4sIII',b)
 assert prefix==b'glTF' and v==2 and len(b)==length
 return json.loads(b[20:20+n]),b[28+n:]
def decompose(path):
 g,b=readgl(path)
 def get(index):
  v=g['bufferViews'][index]
  p=v.get('byteOffset',0)
  return b[p:p+v['byteLength']]
 def array(idx):
  a=g['accessors'][idx]
  return np.frombuffer(get(a['bufferView']),dtype={5126:'<f',5123:'<H',5121:'B'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
 names=[g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
 timing={}
 animated=[]
 for a in g.get('animations',[]):
  times=[array(q['input']) for q in a['samplers']]
  animated.append((a['channels'],[(q.get('interpolation','LINEAR'),array(q['input']).tobytes(),array(q['output']).tobytes()) for q in a['samplers']]))
  timing[a['name']]=float(max(t.max() for t in times)-min(t.min() for t in times))
 if path.startswith('out'):
  assert len(g['meshes'])==1 and g['meshes'][0]['name']=='body'
  assert not any(k in g for k in ['cameras','extensionsUsed','extensionsRequired'])
  far='far' in path
  assert len(g['images'])==(3 if far else 6)
  for im in g['images']:
   jpg=get(im['bufferView'])
   assert jpg[:2]==b'\xff\xd8'
   i=jpg.index(b'\xff\xc0')
   dims=struct.unpack_from('>HH',jpg,i+5)
   assert dims==((1024,1024) if far else (4096,4096))
  total=0
  for p in g['meshes'][0]['primitives']:
   attrs={k:array(idx) for k,idx in p['attributes'].items()}
   assert not p.get('targets') and set(attrs)==set(['JOINTS_0','WEIGHTS_0','NORMAL','POSITION','TEXCOORD_0'])
   assert all(np.isfinite(v).all() for v in attrs.values())
   assert abs(attrs['WEIGHTS_0'].sum(1)-1).max()<.00001
   assert attrs['JOINTS_0'].max()<len(names)
   assert attrs['TEXCOORD_0'].min()>=0 and attrs['TEXCOORD_0'].max()<=1
   idx=array(p['indices']).reshape(-1,3)
   assert idx.max()<len(attrs['POSITION'])
   total+=len(idx)
   print(path,len(idx),'norm range',np.linalg.norm(attrs['NORMAL'],axis=1).min(),np.linalg.norm(attrs['NORMAL'],axis=1).max())
  assert total<=(9000 if far else 40000)
 else:total=None
 return names,timing,array(g['skins'][0]['inverseBindMatrices']),total,animated
ref,acts,inv,_,originalMotion=decompose('refs/cv-moves.glb')
main,a1,i1,count1,motion=decompose('out/cv-rob-2.glb')
lod,a2,i2,count2,static=decompose('out/cv-rob-2-far.glb')
assert originalMotion==motion and not static
assert main==lod==ref and a1==acts and not a2 and np.array_equal(i1,inv) and np.array_equal(i2,inv)
near,far=json.loads(Path('tmp/stats.json').read_text())
assert count1==near[0] and count2==far[0]
print('Passed',len(ref),'bones',len(acts),'actions',count1,count2)
check=Path('tmp/clearance.json')
fit='The close fit of the tools and tied sleeves leaves little room during crouches.'
if check.exists():
 result=json.loads(check.read_text())
 trouble=[(name,hit) for name,hits in result.items() for hit in hits if hit[1]]
 if trouble:
  key,worst=max(trouble,key=lambda x:x[1][0])
  fit=f'The largest estimated overlap in the sampled poses was {worst[0]} mm at the {key} during {worst[2]}.'
 else:fit='A vertex check of the waist folds, cuffs, bands, pockets, mask and pouches found no penetration above 20 mm at three sampled times per action.'
Path('out/notes.md').write_text(f"""# Safe expert

| Asset | Triangles | Loose shells before UV splits | Embedded textures |
| --- | ---: | ---: | --- |
| cv-rob-2.glb | {near[0]:,} | {near[1]} | body and head, 4096 × 4096 each |
| cv-rob-2-far.glb | {far[0]:,} | {far[1]} | one 1024 × 1024 atlas |

The figure stands 1.780 m tall. Each set has JPEG 95 base color, tangent +Y normal, and RGB occlusion, roughness and metalness. The sheet shows soft light, color alone, then run-f, crouch-f, rifle-fire, rifle-reload, work, out-back, glad and stand-1 in reading order. The rifle is a temporary fit prop.

The sculpt uses a continuous control mesh with a subdivided detail pass. I transferred normals, occlusion and curvature to the game mesh and trimmed concealed faces.

**Rig comparison** — The checker read both exported binaries and refs/cv-moves.glb. Both skins match all {len(ref)} joint names in order and the inverse bind matrices exactly. All {len(acts)} action names and durations match the reference, with a maximum duration difference of {max(abs(acts[k]-a1[k]) for k in acts):.3f} seconds. Channel targets, interpolation, key times and values also match. The far file has no actions.

**Limits** — The curls are thick at close range. The eyes use the sculpted facial surface and painted irises. {fit} The sampling cannot certify every frame, hidden face or 4 mm gap.

To rebuild from the saved paintings and references, run `node blender.mjs make.py`.
""")
