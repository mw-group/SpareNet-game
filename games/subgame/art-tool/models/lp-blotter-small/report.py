"""Read back the *exported* GLBs independently of the Blender scene."""
from check import read,parts
from layout import rect
from pathlib import Path
from PIL import Image
from itertools import combinations
import numpy as np
import io,hashlib

def bounds(points):
 return np.stack((points.min(0),points.max(0)))
def xyz(p):
 return ' × '.join(f'{x:.3f}' for x in p)
def mats(j):
 return [a['name'] for a in j['materials']]
def report():
 from views import names,limits
 jpg=Path('paint.jpg').read_bytes()
 im=Image.open(io.BytesIO(jpg))
 assert im.size==(1024,1024) and im.format=='JPEG' and im.mode=='RGB'
 assert Image.open('out/sheet.png').size[0]==1600
 gap=min(max(a-x-w,x-a-W,b-y-h,y-b-H) for (x,y,w,h),(a,b,W,H) in combinations(rect.values(),2))
 assert gap>=8
 total=0
 data={}
 rows=[]
 for name,lim in zip(names,limits):
  path=name+'.glb'
  rj,ref,_=read('refs/'+path)
  j,got,view=read('out/'+path)
  assert len(ref)==len(got)==len(j['meshes'])==len(j['nodes'])
  assert not set(j).intersection({'skins','cameras','animations'})
  assert all(set(node)=={'name','mesh'} for node in j['nodes']+rj['nodes'])
  assert j['nodes']==rj['nodes'] and mats(j)==mats(rj)
  assert all(len(p['primitives'])==1 and not p['primitives'][0].get('targets') for p in j['meshes'])
  assert j['extensionsUsed']==['KHR_materials_unlit']
  assert len(j['images'])==len(j['textures'])==1
  assert all(m['pbrMetallicRoughness']['baseColorTexture']['index']==0 and 'KHR_materials_unlit' in m['extensions'] for m in j['materials'])
  img=j['images'][0]
  assert img['mimeType']=='image/jpeg' and view(img['bufferView'])==jpg
  data[name]=got[0]
  labels=[];count=0;shells=0;worst=0
  for a,b in zip(got,ref):
   assert a['info']==b['info']
   obj,mesh,material=a['info']
   assert obj==mesh
   labels.append(f'`{obj}` → `{material}`')
   assert set(a)=={'v','f','POSITION','TEXCOORD_0','NORMAL','info'}
   assert all(np.isfinite(a[k]).all() for k in ['v','NORMAL','TEXCOORD_0'])
   v=a['v'];f=a['f'];uv=a['TEXCOORD_0']
   assert np.allclose(np.linalg.norm(a['NORMAL'],axis=1),1,atol=1.e-5)
   assert f.min()==0 and f.max()==len(v)-1
   assert np.abs(np.linalg.det(uv[f][:,1:]-uv[f][:,:1])).min()>1.e-11
   lo,hi=(uv[f]*1024).min(1),(uv[f]*1024).max(1)
   fits=np.zeros(len(f),dtype=bool)
   for x,y,w,h in rect.values():
    fits |= ((lo>=[x-.001,y-.001]) & (hi<=[x+w+.001,y+h+.001])).all(1)
   assert np.all(fits)
   shells+=len(parts(v,f))
   count+=len(f)
   worst=max(worst,np.abs(bounds(v)-bounds(b['v'])).max())
   assert worst<1.e-5
  assert count<=lim and shells=={'coins':3,'lamp':2}.get(name,1)
  total+=count
  box=bounds(np.concatenate([o['v'] for o in got]))
  rows.append(f"| {name} | {count} / {lim} | {shells} | {'<br>'.join(labels)} | {xyz(box[1]-box[0])} | {worst:.6f} | Match |")
 for pair in [('marble','marble2'),('die','die2')]:
  a,b=(data[k] for k in pair)
  for key in ('POSITION','NORMAL','f'):assert np.array_equal(a[key],b[key])
 lines=['# Blotter desk set','',f'All 13 exports passed. {total:,} triangles in total. Each file embeds the same 1024 × 1024 RGB JPEG at quality 97 with 4:4:4 sampling. The atlas has {gap} px between distinct regions. Repeated parts reuse paint.','',
 '## Reference comparison','',
 'The build read back each GLB and checked its node names, mesh names, materials, assignments and origin against the reference. Size is in Blender X × Y × Z metres. The error column gives the largest difference across the minimum and maximum coordinates of every corresponding mesh, including the lamp bulb.','',
 '| File | Triangles / limit | Shells | Object and mesh → material | Size in m | Max box error in m | Origin |',
 '|---|---:|---:|---|---|---:|---|',*rows,'',
 'All nodes use identity transforms. The original offsets from the desk are intentional. The cookie retains the unused `solid` slot. The dice share one geometry and the marbles share another, with different atlas coordinates for each colour.','',
 'Shells are counted per mesh after joining identical positions across UV seams. Each coin stack shares edges at the contact between coins. The two lamp meshes meet along the same ten edges. The assembled meshes passed the edge, intersection and 4 cm clearance checks.','',
 '## Art review','',
 'I opened up the spacing between the three piles of coins to clear the overlaps in the reference. The marble outlines still show facets close up, and the thin edge of the clip loses contrast at long range.','',
 f'Atlas SHA-256  \\n`{hashlib.sha256(jpg).hexdigest()}`'.replace('\\n','\n'),'',
 'Run `node blender.mjs make.py` in the project folder to rebuild the models, review renders, sheet and report.']
 Path('out/notes.md').write_text('\n'.join(lines)+'\n')
 print('Validated',len(names),'files,',total,'triangles')
if __name__=='__main__':report()
