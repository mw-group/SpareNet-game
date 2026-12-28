import numpy as np,json,struct
def read(path):
 f=open(path,'rb').read(); n=struct.unpack_from('<I',f,12)[0]
 return json.loads(f[20:20+n]),f[28+n:]
def acc(d,b,i):
 a=d['accessors'][i]; v=d['bufferViews'][a['bufferView']]; return np.frombuffer(b,{5126:'f',5123:'H',5125:'I',5121:'B'}[a['componentType']],count=a['count']*dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)[a['type']],offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
def export(objects):
 # Serialize Blender's bound geometry, reusing the original sampled streams verbatim.
 # This avoids any conversion of the unusual translated limbs into FK or Euler channels.
 d,b=read('refs/sp-moves.glb')
 sk=d['skins'][0]
 bones=[d['nodes'][i]['name'] for i in sk['joints']]
 d['asset']['generator']='Blender 5.1 / Satsuma'
 d['materials'][0]['name']='Satsuma'
 d['images'][0]['name']='Satsuma wool and plush'
 views={d['images'][0]['bufferView']:open('tmp/wool.jpg','rb').read()}
 for k,ob in enumerate(objects):
  mesh=ob.data
  primitive=d['meshes'][k]['primitives'][0]
  indices=[];rows=[];idx={}
  for loop,uv in zip(mesh.loops,mesh.uv_layers[0].data):
   i=loop.vertex_index;s,t=tuple(uv.uv)
   key=i,s,t
   if key not in idx:
    idx[key]=len(idx)
    vert=mesh.vertices[i]
    x,y,z=vert.co;nx,ny,nz=mesh.corner_normals[loop.index].vector
    weights=sorted([(g.weight,bones.index(ob.vertex_groups[g.group].name)) for g in vert.groups],reverse=True)
    assert 0<len(weights)<=4
    weights+=[(0,0)]*(4-len(weights))
    w,j=zip(*weights)
    rows.append(((x,z,-y),(nx,nz,-ny),(s,1-t),j,np.array(w)/sum(w)))
   indices.append(idx[key])
  assert len(rows)<65535
  for name,vals in zip(['POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0','indices'],[*zip(*rows),indices]):
   accid=primitive['indices'] if name=='indices' else primitive['attributes'][name]
   a=d['accessors'][accid]
   data=np.array(vals,dtype={5121:'u1',5123:'<u2',5126:'<f4'}[a['componentType']])
   views[a['bufferView']]=data.tobytes()
   a['count']=len(vals)
   if name=='POSITION':
    a['min']=data.min(axis=0).tolist();a['max']=data.max(axis=0).tolist()
 out=bytearray()
 for i,vw in enumerate(d['bufferViews']):
  start=vw.get('byteOffset',0)
  chunk=views.get(i,b[start:start+vw['byteLength']])
  vw['byteOffset']=len(out);vw['byteLength']=len(chunk)
  out.extend(chunk);out.extend(b'\0'*(-len(out)%4))
 d['buffers'][0]['byteLength']=len(out)
 header=json.dumps(d,separators=(',',':')).encode()
 header+=b' '*(-len(header)%4)
 with open('out/sp-tiger.glb','wb') as f:
  f.write(struct.pack('<4s4I',b'glTF',2,len(header)+len(out)+28,len(header),0x4e4f534a))
  f.write(header);f.write(struct.pack('<2I',len(out),0x004e4942));f.write(out)
def check(path='out/sp-tiger.glb'):
 ref,rb=read('refs/sp-moves.glb');d,b=read(path)
 def bones(d):return [d['nodes'][i]['name'] for i in d['skins'][0]['joints']]
 def duration(d,b,a):
  x=[acc(d,b,s['input'])[:,0] for s in a['samplers']]
  return round(30*(max(max(y) for y in x)-min(min(y) for y in x)))
 assert bones(d)==bones(ref)
 assert d['nodes']==ref['nodes'] and d['animations']==ref['animations']
 assert d['skins']==ref['skins']
 n=d['skins'][0]['inverseBindMatrices']
 assert np.array_equal(acc(d,b,n),acc(ref,rb,n))
 rows=[];frames=0
 for a,an in zip(ref['animations'],d['animations']):
  n0=duration(ref,rb,a);n1=duration(d,b,an)
  assert n0==n1
  frames+=n0+1
  rows.append('| '+a['name']+' | '+str(n0)+' | '+str(n1)+' |')
  for s in an['samplers']:
   for name in ('input','output'):
    k=s[name]
    assert np.array_equal(acc(d,b,k),acc(ref,rb,k))
 stats=[]
 def shells(tris):
  adj={}
  for a,b,c in tris:
   adj.setdefault(a,set()).update([b,c]);adj.setdefault(b,set()).update([a,c]);adj.setdefault(c,set()).update([a,b])
  n=0
  while adj:
   stack=[next(iter(adj))];n+=1
   while stack:stack.extend(adj.pop(stack.pop(),[]))
  return n
 tris=[]
 for mesh in d['meshes']:
  prim=mesh['primitives'][0];attrs={k:acc(d,b,i) for k,i in prim['attributes'].items()}
  assert set(attrs)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
  assert np.allclose(attrs['WEIGHTS_0'].sum(1),1,atol=1e-6)
  assert np.allclose(np.linalg.norm(attrs['NORMAL'],axis=1),1,atol=2e-4)
  ids=acc(d,b,prim['indices']).reshape(-1,3)
  tt=[[tuple(attrs['POSITION'][i]) for i in f] for f in ids]
  tris.extend(tt);stats.append((mesh['name'],len(tt),shells(tt)))
 assert len(tris)<=5500 and shells(tris)==1
 assert [k for name,n,k in stats]==[1,2]
 from collections import Counter
 edges=Counter((a,c) for f in tris for a,c in zip(f,f[1:]+f[:1]))
 assert all(count==1 and edges[c,a]==1 for (a,c),count in edges.items())
 print('verified',stats,'total',len(tris),'samples',frames)
 return stats,rows,bones(d)
