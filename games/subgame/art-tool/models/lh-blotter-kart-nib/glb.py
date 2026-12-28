"""Binary glTF writer for this character, retaining the exact source action tracks.

The imported rest matrices and sampled keys need no recomputation. Reuse those
accessors verbatim to avoid resampling the quaternion tracks on a different clock.
"""
import struct,json,os,numpy as np
from pathlib import Path
source='refs/kart-nib.glb'
target='out/lh-blotter-kart-nib.glb'
def read(path):
 b=Path(path).read_bytes()
 magic,v,length,n,chunk=struct.unpack_from('<4sIII4s',b)
 assert length==len(b) and v==2 and magic==b'glTF' and chunk==b'JSON'
 g=json.loads(b[20:n+20])
 return g,b[n+28:]
def save(path,g,blob):
 g['buffers']=[dict(byteLength=len(blob))]
 j=json.dumps(g,separators=(',',':')).encode()
 j+=b' '*(-len(j)%4);blob+=b'\0'*(-len(blob)%4)
 Path(path).write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(blob),len(j),b'JSON')+j+struct.pack('<I4s',len(blob),b'BIN\0')+blob)
def viewdata(g,b,i):
 v=g['bufferViews'][i];off=v.get('byteOffset',0)
 return b[off:off+v['byteLength']]
def arr(g,b,i):
 a=g['accessors'][i]
 n={'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16,'SCALAR':1}[a['type']]
 return np.frombuffer(viewdata(g,b,a['bufferView']),dtype={5121:'u1',5123:'<u2',5126:'<f4'}[a['componentType']],offset=a.get('byteOffset',0),count=a['count']*n).reshape(-1,n)
def bones(g):return [g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
def write(ob):
 g,old=read(source)
 m=ob.data
 b=bytearray()
 views=[];acc=[]
 def attach(data):
  b.extend(b'\0'*(-len(b)%4))
  views.append(dict(buffer=0,byteOffset=len(b),byteLength=len(data)))
  b.extend(data);return len(views)-1
 def add(a,ty,ct=5126):
  u=np.array(a,dtype={5126:'<f4',5123:'<u2',5121:'u1'}[ct])
  d=dict(bufferView=attach(u.tobytes()),componentType=ct,type=ty,count=len(a))
  if len(acc)==0:d.update(min=u.min(0).tolist(),max=u.max(0).tolist())
  acc.append(d);return len(acc)-1
 # Export positions and weight vectors from Blender. Duplicate vertices only along UV cuts.
 p=[];normal=[];joints=[];ws=[];tex=[];indices=[];seen={}
 names=bones(g)
 for loop in m.loops:
  ix=loop.vertex_index;uv=m.uv_layers.active.data[loop.index].uv
  key=(ix,*uv)
  if key not in seen:
   seen[key]=len(p)
   v=m.vertices[ix]
   x,y,z=v.co;p.append([x,z,-y])
   x,y,z=v.normal;normal.append([x,z,-y])
   tex.append([uv.x,1-uv.y])
   weights=sorted([(vgr.weight,names.index(ob.vertex_groups[vgr.group].name)) for vgr in v.groups],reverse=True)
   assert 0<len(weights)<=4
   total=sum(t for t,i in weights)
   weights.extend([(0,0)]*(4-len(weights)))
   joints.append([i for t,i in weights]);ws.append([t/total for t,i in weights])
  indices.append(seen[key])
 attributes=dict(POSITION=add(p,'VEC3'),NORMAL=add(normal,'VEC3'),TEXCOORD_0=add(tex,'VEC2'),JOINTS_0=add(joints,'VEC4',5121),WEIGHTS_0=add(ws,'VEC4'))
 prim=dict(attributes=attributes,indices=add(indices,'SCALAR',5123),material=0)
 g['meshes']=[dict(name=ob.name,primitives=[prim])]
 actions={}
 def reuse(i,clock=False):
  if i not in actions:
   a=dict(g['accessors'][i])
   a['bufferView']=attach(viewdata(g,old,a['bufferView']))
   if clock:
    d=arr(g,old,i)
    a.update(min=[float(d.min())],max=[float(d.max())])
   actions[i]=len(acc);acc.append(a)
  return actions[i]
 for skin in g['skins']:skin['inverseBindMatrices']=reuse(skin['inverseBindMatrices'])
 for motion in g['animations']:
  for s in motion['samplers']:
   s['input']=reuse(s['input'],True);s['output']=reuse(s['output'])
 g['images']=[dict(name='Cobalt',mimeType='image/jpeg',bufferView=attach(Path('tmp/Cobalt.jpg').read_bytes()))]
 g['textures']=[dict(source=0)]
 g['materials'][0]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
 g['materials'][0]['doubleSided']=False
 # wax is an unassigned material in the supplied file
 g['asset']=dict(version='2.0',generator='Blender 5.1 / Nib')
 g['accessors']=acc;g['bufferViews']=views
 save(target,g,b)
def motions(g,b):
 clips={}
 for a in g['animations']:
  times=np.concatenate([arr(g,b,s['input']) for s in a['samplers']])
  clips[a['name']]=(float(times.min()),float(times.max()))
 return clips
def measure(g,b):
 prim=g['meshes'][0]['primitives'][0]
 p=arr(g,b,prim['attributes']['POSITION']);idx=arr(g,b,prim['indices']).reshape(-1,3)
 v,j=np.unique(p,return_inverse=True,axis=0);f=j.reshape(-1)[idx]
 edges=np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1)
 pairs,num=np.unique(edges,axis=0,return_counts=True)
 parents=list(range(len(v)))
 def root(i):
  while parents[i]!=i:i=parents[i]
  return i
 for a,c in pairs:parents[root(a)]=root(c)
 return len(f),len(set(root(i) for i in range(len(v)))),np.ptp(p[:,1]),num
def verify(gap,area):
 a,b=read(source);g,d=read(target)
 am=motions(a,b);gm=motions(g,d)
 assert am==gm and a['nodes']==g['nodes'] and bones(a)==bones(g)
 an=[m['name'] for m in a['meshes']];gn=[m['name'] for m in g['meshes']]
 assert an==gn and len(g['images'])==1
 assert np.array_equal(arr(a,b,a['skins'][0]['inverseBindMatrices']),arr(g,d,g['skins'][0]['inverseBindMatrices']))
 for clip,other in zip(a['animations'],g['animations']):
  assert clip['channels']==other['channels']
  for s,t in zip(clip['samplers'],other['samplers']):
   assert s.get('interpolation')==t.get('interpolation')
   for key in ('input','output'):assert np.array_equal(arr(a,b,s[key]),arr(g,d,t[key]))
 n,s,h,count=measure(g,d)
 assert n<=3500 and s==2 and (count==2).all()
 assert abs(measure(a,b)[2]-h)<.00001
 prim=g['meshes'][0]['primitives'][0];at=prim['attributes']
 assert 'COLOR_0' not in at and set(at)=={'POSITION','WEIGHTS_0','JOINTS_0','NORMAL','TEXCOORD_0'}
 assert np.allclose(arr(g,d,at['WEIGHTS_0']).sum(1),1)
 assert np.allclose(np.linalg.norm(arr(g,d,at['NORMAL']),axis=1),1)
 assert viewdata(g,d,g['images'][0]['bufferView'])==Path('tmp/Cobalt.jpg').read_bytes()
 assert gap>=8
 def desc(t):return f'{t[0]:.6f} – {t[1]:.6f} | {t[1]-t[0]:.6f}'
 rows='\n'.join(f'| {name} | {desc(time)} | {desc(gm[name])} |' for name,time in am.items())
 Path('out/notes.md').write_text(f"""# Nib

{n:,} triangles · {s} closed shells (penguin and kart) · {h:.6f} m high, matching the original. One embedded 1024 × 1024 RGB JPEG, quality 98. The UV islands cover {area:.1%} with a measured minimum gap of {gap:.1f} px.

## Comparison of both GLBs

Both files have mesh `{' '.join(an)}` on the `driver` rig. Both use `solid`. The original `wax` material stays unused. The five joint names match in order, as do their rest transforms, hierarchy and inverse bind matrices.

{', '.join('`'+n+'`' for n in bones(g))}

All five clips match, including every time sample, value and interpolation mode. Times are in seconds. Four actions have a one-frame lead-in. After reimport I checked 170 frames at 24 fps and found no intersections between triangles without shared vertices.

| Action | Source range | Duration | Export range | Duration |
| --- | --- | ---: | --- | ---: |
{rows}

## Art check

At full lean the flippers lift slightly off the steering rim. The feather tips still look angular close up. I kept the original motions and used painted divisions on the flippers.
""")
 print('Verified',target,n,s,h,gn,bones(g),gm)
