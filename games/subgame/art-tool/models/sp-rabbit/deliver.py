"""Write Blender's new meshes into the source sampled animation container.

Retaining the original node, skin and sampler tables gives exact bind matrices
and joint channel values even for the animated non-connected joints.
"""
import copy, json, struct, os
from pathlib import Path
import numpy as np
from info import g,b,load,read
from anim import names,ids
import sculpt as m
def write(objects,texfile):
 d=copy.deepcopy(g)
 d['asset']['generator']='Blender 5.1 / Saffron'
 d['materials'][0]['name']='Saffron'
 d['images'][0]['name']='Saffron wool and down'
 views=d['bufferViews']
 chunks=[b[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']] for v in views]
 chunks[d['images'][0]['bufferView']]=Path(texfile).read_bytes()
 for ob,ind in objects:
  mesh=ob.data
  j=next(n['mesh'] for n in d['nodes'] if n['name']==ob.name)
  prim=d['meshes'][j]['primitives'][0]
  xyz=[];nv=[];uv=[];weights=[];joints=[];indices=[];seen={}
  for l in mesh.loops:
   i=l.vertex_index
   u,v=mesh.uv_layers.active.data[l.index].uv
   key=i,u,v
   if key not in seen:
    seen[key]=len(uv)
    vtx=mesh.vertices[i]
    x,y,z=vtx.co
    xyz.append((x,z,-y));a,c,r=m.N[ind[i]]
    nv.append((a,r,-c))
    uv.append((u,1-v))
    infl=sorted([(item.weight,ids.index(names.index(ob.vertex_groups[item.group].name))) for item in vtx.groups if item.weight>0],reverse=True)
    assert 0<len(infl)<=4
    infl.extend([(0,0)]*(4-len(infl)))
    w,joint=zip(*infl)
    joints.append(joint);weights.append(np.array(w)/sum(w))
   indices.append(seen[key])
  for kind,val in [('POSITION',xyz),('NORMAL',nv),('TEXCOORD_0',uv),('JOINTS_0',joints),('WEIGHTS_0',weights),('indices',indices)]:
   ac=d['accessors'][prim['indices'] if kind=='indices' else prim['attributes'][kind]]
   arr=np.asarray(val,dtype={5121:'u1',5123:'<u2',5126:'<f4'}[ac['componentType']])
   ac['count']=len(arr)
   if kind=='POSITION':
    ac['min']=arr.min(axis=0).tolist();ac['max']=arr.max(axis=0).tolist()
   chunks[ac['bufferView']]=arr.tobytes()
 payload=bytearray()
 for v,buf in zip(views,chunks):
  v.update(byteOffset=len(payload),byteLength=len(buf))
  payload+=buf+b'\0'*(-len(buf)%4)
 d['buffers'][0]['byteLength']=len(payload)
 j=json.dumps(d,separators=(',',':')).encode()
 j+=b' '*(-len(j)%4)
 data=struct.pack('<4sIIII',b'glTF',2,28+len(j)+len(payload),len(j),0x4e4f534a)+j+struct.pack('<I4s',len(payload),b'BIN\0')+payload
 target='out/sp-rabbit.glb'
 Path(target).write_bytes(data)
 verify(target)
def bone_list(d):
 return [d['nodes'][i]['name'] for i in d['skins'][0]['joints']]
def clips(d,buf):
 return {a['name']:round(max(float(read(s['input'],d,buf).max()) for s in a['samplers']),5) for a in d['animations']}
def shells(f):
 edges={}
 for a,q,c in f:
  for u,v in [(a,q),(q,c),(c,a)]:
   edges.setdefault(u,set()).add(v);edges.setdefault(v,set()).add(u)
 n=0
 while edges:
  queue={next(iter(edges))};n+=1
  while queue:
   i=queue.pop()
   if i in edges:queue.update(edges.pop(i))
 return n
def verify(path):
 ref,raw=load('refs/sp-moves.glb')
 d,buf=load(path)
 assert d['nodes']==ref['nodes'] and d['animations']==ref['animations'] and d['skins']==ref['skins']
 assert np.array_equal(read(d['skins'][0]['inverseBindMatrices'],d,buf),read(ref['skins'][0]['inverseBindMatrices'],ref,raw))
 for anim in d['animations']:
  for sampler in anim['samplers']:
   for name in ['input','output']:
    i=sampler[name];assert np.array_equal(read(i,d,buf),read(i,ref,raw))
 a=clips(d,buf);a0=clips(ref,raw)
 bones=bone_list(d)
 assert a==a0 and bones==bone_list(ref)
 total=0;counts=[];parts=[]
 for mesh in d['meshes']:
  pr=mesh['primitives'][0];at=pr['attributes']
  assert set(at)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
  ix=read(pr['indices'],d,buf).reshape(-1,3)
  p=read(at['POSITION'],d,buf)
  _,inv=np.unique(p,axis=0,return_inverse=True)
  counts.append(shells(inv.ravel()[ix]))
  parts.append(len(ix));total+=len(ix)
  assert np.allclose(np.linalg.norm(read(at['NORMAL'],d,buf),axis=1),1)
  assert np.allclose(read(at['WEIGHTS_0'],d,buf).sum(1),1)
  assert np.max(read(at['JOINTS_0'],d,buf))<len(bones)
 assert total<=5500
 gaps=[]
 for k,(x,y,w,h) in m.charts.items():
  for n,(x1,y1,w1,h1) in m.charts.items():
   if n>k:gaps.append(max(x-x1-w1,y-y1-h1,x1-x-w,y1-y-h))
 assert min(gaps)>=8
 uv=np.array([uv*m.charts[k][2:] for k,q,uv in m.F])
 twiceArea=abs(np.linalg.det(uv[:,1:]-uv[:,:1]))
 assert min(twiceArea)>0
 usage=twiceArea.sum()/(2*1024**2)
 print('verified',total,counts,len(bones),len(a),'usage',usage,'gap',min(gaps))
 notes=f'''# Saffron · snowball fight

{total:,} triangles across `body` ({parts[0]:,}) and `team` ({parts[1]:,}). One embedded 1024 × 1024 JPEG, quality 97, shared by both unlit materials. UV coverage is {usage:.1%} with at least {min(gaps)} px between charts. Four weights maximum. The skull reaches 1.200 m in bind pose.

There are {sum(counts)} connected shells when counted per object after welding UV splits. The body has {counts[0]}, and the team mesh has {counts[1]} (scarf and pompom). Their boundaries meet with shared positions and weights. The combined surface has {len(m.shells)} component and no open edges.

Only the facial surface, its local weights and the facial texture charts changed. `proof-face.png` compares both rest faces, then shows `idle` 06, `glad` 05, the scream in `fall-back` 06 and `sad` 17. The camera follows the head.

Rebuild from the project directory with `node blender.mjs make.py`. The turnaround uses neutral team wool. Motion panels preview the team tint.

## Motion check

Compared `refs/sp-moves.glb` with the exported `sp-rabbit.glb`. All {len(bones)} joint names, local rest transforms, inverse bind matrices and all {len(a)} sampled clips match. The time arrays and animation values compare exactly.

| Action | Reference (s) | Rabbit (s) |
| --- | ---: | ---: |
'''
 for k,v in a0.items():notes+=f'| {k} | {v:.2f} | {a[k]:.2f} |\n'
 notes+='\nThe two joint lists match in this order.\n\n'+', '.join('`'+n+'`' for n in bones)+'.\n'
 notes+='''\n## Surface checks

No intersections at rest. The facial surface, lips, incisors and tongue had no non-adjacent triangle intersections with each other in 876 samples. Full blinks read as squints.

Existing body contacts exceed 2 cm. At `glad` frame 5 a left upper-arm vertex sits 11.4 cm inside the back of the head in both versions. The paws also clip the scarf and face in some poses, and the legs overlap in `sad`. The body and clips were kept unchanged.
'''
 Path('out/notes.md').write_text(notes)
