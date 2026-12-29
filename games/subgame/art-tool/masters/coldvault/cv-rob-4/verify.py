import json, numpy as np,struct,io
from PIL import Image
from check import read
from transmit import shells
def acc(g,b,i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
 dim={'MAT4':16,'VEC3':3,'VEC4':4,'SCALAR':1,'VEC2':2}[a['type']]
 return np.frombuffer(b,dtype={5126:'f',5125:'I',5123:'H',5121:'B'}[a['componentType']],offset=v.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*dim).reshape(-1,dim)
def names(g):return [g['nodes'][j]['name'] for j in g['skins'][0]['joints']]
def durations(g,b):
 result=[]
 for a in g.get('animations',[]):
  alltimes=np.concatenate([acc(g,b,s['input']) for s in a['samplers']])
  result.append((a['name'],float(alltimes.max()-alltimes.min())))
 return result
def compare():
 r,rb=read('refs/cv-moves.glb')
 stats=[]
 for isfar in (False,True):
  g,b=read('out/cv-rob-4'+('-far' if isfar else '')+'.glb')
  assert names(r)==names(g) and len(g['skins'])==1
  assert g['nodes']==r['nodes'] and g['scenes']==r['scenes']
  assert np.array_equal(acc(g,b,g['skins'][0]['inverseBindMatrices']),acc(r,rb,r['skins'][0]['inverseBindMatrices']))
  assert len(g['meshes'])==1 and g['meshes'][0]['name']=='body'
  assert not any(s in g for s in ['extensionsUsed','cameras','extensionsRequired'])
  assert len(g['images'])==(3 if isfar else 6)
  side=1024 if isfar else 4096
  for im in g['images']:
   view=g['bufferViews'][im['bufferView']]
   off=view['byteOffset']
   pic=Image.open(io.BytesIO(b[off:off+view['byteLength']]))
   assert pic.size==(side,side) and pic.format=='JPEG' and pic.mode=='RGB'
   assert pic.quantization[0][0]==2
   pic.verify()
  assert [m['name'] for m in g['materials']]==(['body'] if isfar else ['body','head'])
  fs=[];vertices={};pos=[];deg=0
  for pr in g['meshes'][0]['primitives']:
   assert 'targets' not in pr
   v={k:acc(g,b,i) for k,i in pr['attributes'].items()}
   assert set(v)=={'POSITION','TEXCOORD_0','NORMAL','WEIGHTS_0','JOINTS_0'}
   for a in v.values():assert np.isfinite(a).all()
   assert v['JOINTS_0'].max()<len(names(r)) and v['WEIGHTS_0'].min()>=0 and np.max(np.abs(v['WEIGHTS_0'].sum(1)-1))<1.e-5
   assert v['TEXCOORD_0'].min()>=0 and v['TEXCOORD_0'].max()<=1
   lengths=np.linalg.norm(v['NORMAL'],axis=1)
   print('normals',lengths.min(),lengths.max())
   assert np.max(abs(lengths-1))<1e-4
   idx=acc(g,b,pr['indices']).reshape(-1,3)
   P=v['POSITION']
   pos.extend(P)
   ids=np.array([vertices.setdefault(tuple(q),len(vertices)) for q in P])
   fs.extend(ids[idx])
   a,c,d=P[idx].transpose(1,0,2)
   deg+=int(np.sum(np.linalg.norm(np.cross(c-a,d-a),axis=1)<1e-12))
  print('bounds',np.min(pos,0),np.max(pos,0),'degenerate',deg)
  assert len(fs)<=(9000 if isfar else 40000)
  parts=shells(fs)
  stats.append((len(fs),len(parts)))
  print('triangles, welded shells',stats[-1],parts.most_common(5))
  if isfar:
   assert not durations(g,b)
  else:
   assert durations(r,rb)==durations(g,b)
   for A,B in zip(r['animations'],g['animations']):
    assert A['channels']==B['channels']
    for u,v in zip(A['samplers'],B['samplers']):
     assert u.get('interpolation')==v.get('interpolation')
     for key in ['input','output']:assert np.array_equal(acc(r,rb,u[key]),acc(g,b,v[key]))
   print('animations',len(durations(g,b)))
   assert abs(max(np.array(pos)[:,1])-1.78)<.0001
 from posecheck import check
 nt=check()
 with open('out/notes.md','w') as f:
  f.write(f"""# Driver

| Model | Triangles | Loose shells | Embedded maps |
| --- | ---: | ---: | --- |
| Master | {stats[0][0]:,} | {stats[0][1]} | body and head, 4096 × 4096 each |
| Far | {stats[1][0]:,} | {stats[1][1]} | one combined 1024 × 1024 set |

Each set has base colour, tangent normal (+Y) and occlusion / roughness / metal (RGB) as quality 95 JPEGs. Shells count connected components after joining identical positions across UV seams. Standing height with helmet is 1.780 m.

## Rig check

`verify.py` compared both GLBs with `refs/cv-moves.glb`. All {len(names(r))} bone names, hierarchy, bind transforms and joint order match in both. All {len(durations(r,rb))} master action names and durations match exactly, including the two zero-duration aim poses. All channel targets, sample times and values match. The far file has no actions.

Applying the shared rig at {nt:,} key times to each model showed no separation across UV seams.

## Review

I reviewed two moments per clip with a test rifle on `hold.R`. The prop is only for review. It can cross the figure in clips meant for other equipment. The shoulder folds compress in high reaches and the nape still looks chunky up close. A rest-pose 4 mm clearance test using triangle-centre rays passed. It cannot rule out edge contacts or clipping between sampled poses.

The sheet shows lit and colour-only turnarounds, then run-f, crouch-f, rifle-fire, rifle-reload, work, out-back, glad and stand-1 in reading order.
""")
if __name__=='__main__':compare()
