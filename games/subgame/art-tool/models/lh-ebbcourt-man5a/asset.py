"""GLB writer for Blender loop triangles. Pass through the original sampled tracks, skins and rest transforms losslessly."""
import numpy as np,struct,json
from collections import Counter,defaultdict
from pathlib import Path
original='refs/man5a.glb'
output='out/lh-ebbcourt-man5a.glb'
def read(path):
 raw=Path(path).read_bytes()
 assert raw[:4]==b'glTF' and len(raw)==struct.unpack_from('<I',raw,8)[0]
 n=struct.unpack_from('<I',raw,12)[0]
 j=json.loads(raw[20:20+n])
 binary=raw[28+n:]
 return j,binary
def view(js,raw,i):
 item=js['bufferViews'][i]
 offset=item.get('byteOffset',0)
 return raw[offset:offset+item['byteLength']]
def get(js,raw,i):
 a=js['accessors'][i]
 return np.frombuffer(view(js,raw,a['bufferView']),{5121:'u1',5123:'<u2',5126:'<f4'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
def bone_names(js):return [js['nodes'][i]['name'] for i in js['skins'][0]['joints']]
def write(me,ob):
 js,raw=read(original)
 me.calc_loop_triangles()
 names=bone_names(js)
 def vec(v):return (v.x,v.z,-v.y)
 attr=[[],[],[],[],[],[]]
 cache={}
 layer=me.uv_layers.active
 for t in me.loop_triangles:
  for vi,li in zip(t.vertices,t.loops):
   u,v=layer.data[li].uv
   key=vi,u,v
   if key not in cache:
    cache[key]=len(cache)
    p=me.vertices[vi]
    attr[0].append(vec(p.co))
    attr[1].append(vec(p.normal.normalized()))
    binding=sorted([(q.weight,names.index(ob.vertex_groups[q.group].name)) for q in p.groups if q.weight>0],reverse=True)
    assert len(binding)<=4 and abs(sum(w for w,i in binding)-1)<1e-5
    binding+=[(0,0)]*(4-len(binding))
    attr[2].append([i for w,i in binding])
    attr[3].append([w for w,i in binding])
    attr[5].append((u,1-v))
   attr[4].append(cache[key])
 js['asset']={'version':'2.0','generator':'Blender 5.1 / Low tide'}
 n=len(js['accessors'])
 chunks=[view(js,raw,i) for i in range(len(js['bufferViews']))]
 assert len(chunks)==n
 for i in range(6):
  dtype,component,kind=[('<f4',5126,'VEC3'),('<f4',5126,'VEC3'),('u1',5121,'VEC4'),('<f4',5126,'VEC4'),('<u2',5123,'SCALAR'),('<f4',5126,'VEC2')][i]
  index=i if i<5 else n
  data=np.array(attr[i],dtype=dtype)
  accessor=dict(bufferView=index,componentType=component,count=len(data),type=kind)
  if i==0:accessor.update(min=data.min(0).tolist(),max=data.max(0).tolist())
  if i<5:
   js['accessors'][index]=accessor;chunks[index]=data.tobytes()
  else:
   js['accessors'].append(accessor);chunks.append(data.tobytes())
 for action in js['animations']:
  for sam in action['samplers']:
   index=sam['input']
   a=js['accessors'][index];arr=get(js,raw,index)
   a.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
 js['meshes'][0]['primitives'][0].update(attributes={'POSITION':0,'NORMAL':1,'JOINTS_0':2,'WEIGHTS_0':3,'TEXCOORD_0':n},indices=4)
 js['materials'][0]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
 js['images']=[dict(name='Low tide',mimeType='image/jpeg',bufferView=len(chunks))]
 js['textures']=[dict(source=0)]
 chunks.append(Path('tmp/color.jpg').read_bytes())
 binary=bytearray()
 js['bufferViews']=[]
 for i,data in enumerate(chunks):
  info={'buffer':0,'byteLength':len(data),'byteOffset':len(binary)}
  if i<5 or i==n:info['target']=34963 if i==4 else 34962
  js['bufferViews'].append(info)
  binary.extend(data)
  binary.extend(b'\0'*(-len(data)%4))
 js['buffers']=[{'byteLength':len(binary)}]
 j=json.dumps(js,separators=(',',':')).encode()
 j+=b' '*(-len(j)%4)
 Path(output).write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(binary),len(j),b'JSON')+j+struct.pack('<I4s',len(binary),b'BIN\0')+binary)
def motions(js,raw):
 result={}
 for a in js['animations']:
  ts=[get(js,raw,s['input']) for s in a['samplers']]
  result[a['name']]=(min(float(t.min()) for t in ts),max(float(t.max()) for t in ts))
 return result
def islands(index,tri):
 groups=list(range(len(index)))
 def find(i):
  while groups[i]!=i:
   groups[i]=groups[groups[i]];i=groups[i]
  return i
 for a,b,c in tri:
  for u in [b,c]:groups[find(u)]=find(a)
 return np.array([find(i) for i in range(len(index))])
def check_uv(uv,tri):
 ids=islands(uv,tri)
 edge=Counter(tuple(sorted((a,b))) for t in tri for a,b in zip(t,np.roll(t,-1)))
 seg=np.array([k for k,n in edge.items() if n==1])
 points=np.unique(seg)
 x,y=uv[seg[:,0]],uv[seg[:,1]]
 d=y-x
 den=np.maximum(1e-12,np.sum(d*d,axis=1))
 best=10000
 for v in points:
  t=np.clip(np.sum((uv[v]-x)*d,axis=1)/den,0,1)
  dist=np.linalg.norm(x+t[:,None]*d-uv[v],axis=1)
  best=min(best,dist[ids[v]!=ids[seg[:,0]]].min())
 a,b,c=uv[tri].transpose((1,0,2))
 d=b-a;e=c-a
 signed=(d[:,0]*e[:,1]-d[:,1]*e[:,0])/2
 print('margin px',best,'uv area',np.abs(signed).sum()/1024**2,'flips',(signed>0).sum())
 return best,len(set(ids)),np.abs(signed).sum()/1024**2
def compare():
 ref,bytes0=read(original);js,raw=read(output)
 a,b=motions(ref,bytes0),motions(js,raw)
 assert a==b and js['animations']==ref['animations'] and js['nodes']==ref['nodes'] and js['skins']==ref['skins']
 for i in range(5,len(ref['accessors'])):
  assert np.array_equal(get(js,raw,i),get(ref,bytes0,i))
 def names(obj,kind):return [i['name'] for i in obj[kind]]
 for kind in ['meshes','materials']:assert names(ref,kind)==names(js,kind)
 assert bone_names(ref)==bone_names(js)
 prim=js['meshes'][0]['primitives'][0]
 attr={k:get(js,raw,v) for k,v in prim['attributes'].items()}
 xyz=attr['POSITION'];uv=attr['TEXCOORD_0']
 index=get(js,raw,prim['indices']).reshape(-1,3)
 assert np.allclose(attr['WEIGHTS_0'].sum(axis=1),1)
 assert np.allclose(np.linalg.norm(attr['NORMAL'],axis=1),1)
 assert len(index)<=5600
 height=float(np.ptp(xyz[:,1]))
 origHeight=float(np.ptp(get(ref,bytes0,0)[:,1]))
 assert abs(height-origHeight)<1e-6
 pos,weld=np.unique(xyz,axis=0,return_inverse=True)
 faces=weld.ravel()[index]
 shells=len(set(islands(pos,faces)))
 edges=Counter(tuple(sorted([a,b])) for f in faces for a,b in zip(f,np.roll(f,-1)))
 assert set(edges.values())=={2} and shells==1
 gap,num,area=check_uv(uv*1024,index)
 print('shells',shells,'height',height,'max joints',np.sum(attr['WEIGHTS_0']>0,axis=1).max())
 assert gap>=8
 assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1
 assert not any(k.startswith("COLOR") for k in attr)
 total=0
 rows=[]
 for name,(start,end) in a.items():
  x,y=b[name]
  rows.append(f'| {name} | {start:.6f} | {end:.6f} | {end-start:.6f} | {y-x:.6f} |')
  total+=round((end-start)*24)+1
 notes=f"""# Low tide · man5a

- {len(index):,} triangles, {shells} connected closed shell after welding UV seams. Rest height {height:.6f} m, equal to the source. The soles sit at Z = 0.
- One embedded 1024 × 1024 JPEG, quality 98. {num} UV islands with {gap:.2f} px minimum separation. Base colour only, with painted lighting and baked occlusion.
- The short ivory moustache is my interpretation of the pale upper lip in the original. The shoulders pinch on high reaches. The arms can clip the face or visor in glad, serve and spike, and the hair can touch through the collar in dive. The smile stays fixed during sad.

## Export check

Read both GLBs. Mesh names match ({', '.join(names(js,'meshes'))}). Material names match ({', '.join(names(js,'materials'))}). All {len(bone_names(js))} bone names, rest transforms, hierarchy and inverse bind matrices match.

{', '.join(bone_names(js))}

At most {int(np.sum(attr["WEIGHTS_0"]>0,axis=1).max())} weights per corner. All {len(a)} sampled actions match by name, channel, time and value. Times below are seconds. Both files share the listed start and end times.

| Action | Start | End | Source length | Export length |
|---|---:|---:|---:|---:|
"""+"\n".join(rows)+"\n"
 Path('out/notes.md').write_text(notes)
 print('matching clips',len(a),'frames',total)
if __name__=='__main__':compare()
