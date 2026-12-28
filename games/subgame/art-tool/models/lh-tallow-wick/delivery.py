"""Binary glTF writer for this particular rig. Keep original sampled actions, joint
nodes and bind matrices bit for bit, avoiding a second conversion via Euler angles."""
import os, json, struct, numpy as np
from collections import Counter
import bpy
from sculpt import *
ref="refs/wick.glb"
dst="out/lh-tallow-wick.glb"
def read(path):
 d=open(path,'rb').read()
 magic,ver,total,n,k=struct.unpack_from('<5I',d,0)
 assert magic==0x46546C67 and ver==2 and total==len(d) and k==0x4e4f534a
 g=json.loads(d[20:20+n])
 data=d[28+n:]
 return g,[data[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']] for v in g['bufferViews']]
def xyz(p):return (p.x,p.z,-p.y)
def export(objs):
 g,views=read(ref)
 g['asset']['generator']='Wick / Blender '+bpy.app.version_string
 joints={g['nodes'][idx]['name']:j for j,idx in enumerate(g['skins'][0]['joints'])}
 assert set(joints)==set(objs[0].parent.data.bones.keys())
 source=bpy.data.meshes['surface']
 def store(ix,typ,kind,A):
  a=np.array(A,dtype={5121:'u1',5123:'<u2',5126:'<f4'}[typ])
  acc=dict(bufferView=ix,componentType=typ,type=kind,count=len(a))
  if ix in [0,7]:
   acc.update(min=a.min(0).tolist(),max=a.max(0).tolist())
  views[ix]=a.tobytes()
  g['accessors'][ix]=acc
 for gi,ob in enumerate(objs):
  lookup={};positions=[];normals=[];uvs=[];js=[];weights=[];ix=[]
  used=sorted(set(j for i,h in enumerate(G) if h==gi for j in F[i]))
  me=ob.data
  for f in me.polygons:
   assert len(f.vertices)==3
   for vi,li in zip(f.vertices,f.loop_indices):
    v=me.vertices[vi]
    u,t=me.uv_layers.active.data[li].uv
    key=(vi,u,t)
    if key not in lookup:
     lookup[key]=len(positions)
     positions.append(xyz(v.co));normals.append(xyz(source.vertices[used[vi]].normal))
     uvs.append((u,1.-t))
     w=sorted([(wt.weight,joints[ob.vertex_groups[wt.group].name]) for wt in v.groups],reverse=True)
     assert 1<=len(w)<=4
     w.extend([(0.,0)]*(4-len(w)))
     js.append([bone for _,bone in w]);weights.append([val for val,_ in w])
    ix.append(lookup[key])
  a=gi*7
  store(a,5126,'VEC3',positions)
  store(a+1,5126,'VEC3',normals)
  store(a+2,5126,'VEC2',uvs)
  store(a+3,5121,'VEC4',js)
  store(a+4,5126,'VEC4',weights)
  store(a+5,5123,'SCALAR',ix)
  g['meshes'][gi]=dict(name=ob.name,primitives=[dict(attributes=dict(POSITION=a,NORMAL=a+1,TEXCOORD_0=a+2,JOINTS_0=a+3,WEIGHTS_0=a+4),indices=a+5,material=gi)])
  g['materials'][gi]=dict(name=me.materials[0].name,pbrMetallicRoughness=dict(baseColorTexture={'index':0},metallicFactor=0.,roughnessFactor=1.))
 g['textures']=[dict(source=0)]
 g['images']=[dict(bufferView=len(views),name='Wick',mimeType='image/jpeg')]
 g['bufferViews'].append({})
 views.append(open('paint.jpg','rb').read())
 buf=bytearray()
 for v,data in zip(g['bufferViews'],views):
  v.update(buffer=0,byteOffset=len(buf),byteLength=len(data))
  buf.extend(data);buf.extend(bytes(-len(buf)%4))
 g['buffers']=[dict(byteLength=len(buf))]
 doc=json.dumps(g,separators=(',',':')).encode('utf8')
 doc+=b' '*(-len(doc)%4)
 with open(dst,'wb') as f:
  f.write(struct.pack('<5I',0x46546c67,2,28+len(buf)+len(doc),len(doc),0x4e4f534a))
  f.write(doc);f.write(struct.pack('<2I',len(buf),0x004e4942));f.write(buf)
def array(g,views,i):
 a=g['accessors'][i]
 dtype={5121:'u1',5123:'<u2',5126:'<f4'}[a['componentType']]
 return np.frombuffer(views[a['bufferView']],dtype).reshape(a['count'],-1)
def components(tri):
 adj={}
 for row in tri:
  for p in row:adj.setdefault(p,set()).update(row)
 count=0
 while len(adj):
  count+=1;front={next(iter(adj))}
  while front:front.update(adj.pop(front.pop(),set()))
 return count
def validate():
 old,src=read(ref);g,raw=read(dst)
 def labels(doc,k):return [d['name'] for d in doc[k]]
 def bones(doc):return [doc['nodes'][j]['name'] for j in doc['skins'][0]['joints']]
 def durations(doc,data):
  d={}
  for a in doc['animations']:
   samples=np.concatenate([array(doc,data,s['input']) for s in a['samplers']])
   d[a['name']]=float(samples.max()-samples.min())
  return d
 names=labels(g,'meshes')
 assert names==labels(old,'meshes')
 mats=labels(g,'materials');assert mats==labels(old,'materials')
 assert g['nodes']==old['nodes'] and g['skins']==old['skins'] and bones(g)==bones(old)
 assert g['animations']==old['animations']
 assert raw[6]==src[6] and old['accessors'][6]==g['accessors'][6]
 assert raw[13:-1]==src[13:] and g['accessors'][13:]==old['accessors'][13:]
 d0=durations(old,src);d1=durations(g,raw);assert d0==d1
 assert len(g['images'])==1 and raw[-1].startswith(b'\xff\xd8')
 assert g['images'][0]['mimeType']=='image/jpeg'
 assert not {'cameras','extensions','extensionsRequired'} & g.keys()
 pts={};keys={};tri=[];shells=[]
 uvtri=[]
 for mesh in g['meshes']:
  p=mesh['primitives'][0]
  assert 'targets' not in p and len(p['attributes'])==5
  co,no,uv,js,wt=(array(g,raw,p['attributes'][k]) for k in ('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'))
  assert np.allclose(wt.sum(1),1) and np.allclose(np.linalg.norm(no,axis=1),1)
  assert wt.shape[1]==4 and js.max()<len(bones(g)) and wt.min()>=0
  assert uv.min()>=0 and uv.max()<=1
  remap=[]
  for point,w,j in zip(co,wt,js):
   key=tuple(point)
   if key in keys:assert keys[key]==(tuple(j),tuple(w))
   keys[key]=(tuple(j),tuple(w));remap.append(pts.setdefault(key,len(pts)))
  ix=array(g,raw,p['indices']).reshape(-1,3)
  uvtri.extend(uv[ix]*1024)
  triangles=np.array(remap)[ix].tolist()
  tri+=triangles;shells.append(components(triangles))
 assert components(tri)==1
 assert len(tri)<=3200
 edges=Counter((t[i],t[i-1]) for t in tri for i in range(3))
 assert all(n==1 and edges[b,a]==1 for (a,b),n in edges.items())
 xyz=np.array(list(pts.keys()))
 assert len(xyz)-len(edges)//2+len(tri)==2
 a,b,c=xyz[np.array(tri)].transpose(1,0,2)
 volume=np.sum(a*np.cross(b,c))/6
 lo,hi=xyz[:,1].min(),xyz[:,1].max()
 edge=min(np.linalg.norm(xyz[a]-xyz[b])*1000 for a,b in edges)
 reference=array(old,src,old['meshes'][0]['primitives'][0]['attributes']['POSITION'])
 height=np.ptp(reference[:,1])
 assert lo==0 and abs(hi-height)<.00001 and edge>=8
 uv=np.asarray(uvtri);area=np.abs(np.linalg.det(uv[:,1:]-uv[:,:1]))/2
 assert area.min()>1.e-4
 import inspect_mesh
 gap=inspect_mesh.margins(uv)
 assert gap>=8
 print('GLB:',len(pts),'joined points',len(tri),'triangles',shells,'parts',volume,'m3',edge,'min edge',area.sum()/1024**2,'UV fraction')
 assert volume>0.
 lines=['# Wick','',f'{len(tri):,} triangles · {hi:.6f} m tall · one embedded 1024 × 1024 JPEG (quality 98). UV coverage is {area.sum()/1024**2:.1%} with {gap:.0f} px minimum spacing between islands.',
  '',f'One closed surface when matching border vertices are welded. The two mesh objects contain {sum(shells)} shells before joining their shared borders. The body has {shells[0]}, and the glow has {shells[1]} for two pupils, the mouth, and three fissures. Each border has matching skin weights. The shortest edge in the rest pose is {edge:.2f} mm.',
  '', '## File comparison','', 'Read back `refs/wick.glb` and `out/lh-tallow-wick.glb`. Mesh names match ('+', '.join(names)+'). Material names match ('+', '.join(mats)+').',
  '',f'All {len(bones(g))} joint names, parent links, rest transforms and inverse bind matrices match. Joint order is '+', '.join(bones(g))+'.',
  '', 'All seven action names and lengths match. The original sampled times, transforms and interpolation are preserved. Durations below run from first key to last key, in seconds.','',
  '| Action | Reference | Export |','| --- | ---: | ---: |']
 lines+=['| %s | %.6f | %.6f |'%(k,d0[k],d1[k]) for k in d0]
 lines+=['','## Limitations','','The shoulder folds pinch slightly at the top of attack. The legs and boots clip through each other when they cross in melt and rise. I kept the original motion, including its vertical squash to 5%.','']
 open('out/notes.md','w',encoding='utf-8').write('\n'.join(lines))
