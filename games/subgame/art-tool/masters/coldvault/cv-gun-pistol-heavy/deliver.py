from motion import *
from copy import deepcopy
parts=json.load(open('tmp/parts.json'))
def emit(view):
 data=np.load('tmp/'+('lo' if view else 'world')+'.npz')
 path='out/'+('vm' if view else 'w')+'-pistol-heavy.glb'
 js=dict(asset=dict(version='2.0',generator='Quarry / Blender 5.1 / Mesa'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],accessors=[],bufferViews=[],images=[],textures=[],materials=deepcopy(g['materials']))
 js['materials'][0]['name']='Satin and phenolic'
 binary=bytearray()
 def block(buf):
  while len(binary)%4:binary.append(0)
  js['bufferViews'].append(dict(buffer=0,byteOffset=len(binary),byteLength=len(buf)));binary.extend(buf)
  return len(js['bufferViews'])-1
 def acc(a,d='f',ext=False):
  a=np.ascontiguousarray(a,d)
  m=a.shape[-1] if a.ndim>1 else 1
  ac=dict(bufferView=block(a.tobytes()),componentType={'f':5126,'H':5123,'B':5121}[d],type={1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4',16:'MAT4'}[m],count=len(a))
  if ext:ac.update(min=a.reshape(len(a),m).min(0).tolist(),max=a.reshape(len(a),m).max(0).tolist())
  js['accessors'].append(ac);return len(js['accessors'])-1
 for j,k in enumerate(('color','normal','orm')):
  js['images'].append(dict(name='Canyon '+k,bufferView=block(open('tmp/'+k+'.jpg','rb').read()),mimeType='image/jpeg'));js['textures'].append(dict(source=j))
 rest=world(g,local(g))
 if view:
  js['nodes']=deepcopy(g['nodes'][:49]);js['scenes'][0]['nodes']=[0]
  js['skins']=deepcopy(g['skins'])
  js['skins'][0]['inverseBindMatrices']=acc(read(g,b,g['skins'][0]['inverseBindMatrices']))
  js['animations']=[]
  tracks={}
  for action,duration in times.items():
   clip=dict(name=action,channels=[],samplers=[]);js['animations'].append(clip)
   poses=np.array([pose(action,f) for f in range(duration+1)])
   tracks[action]=poses
   ticks=acc(np.arange(duration+1)/30,ext=True)
   for i in range(49):
    quats=np.array([quat(r) for r in poses[:,i]])
    for j in range(1,len(quats)):
     if quats[j]@quats[j-1]<0:quats[j]*=-1
    for key,val in [('translation',poses[:,i,:3,3]),('rotation',quats)]:
     clip['channels'].append(dict(target=dict(node=i,path=key),sampler=len(clip['samplers'])))
     clip['samplers'].append(dict(input=ticks,output=acc(val),interpolation='LINEAR'))
  np.savez('tmp/actions.npz',**tracks)
 def mesh(name,arr,idx):
  a,ix=np.unique(np.vstack(arr).astype('f'),axis=0,return_inverse=True)
  attrs=dict(POSITION=acc(a[:,:3],ext=True),NORMAL=acc(a[:,3:6]),TEXCOORD_0=acc(a[:,6:8]))
  nd=dict(name=name,mesh=len(js['meshes']))
  if view:
   nd['skin']=0
   attrs.update(TANGENT=acc(a[:,8:12]),JOINTS_0=acc(np.tile([idx,0,0,0],(len(a),1)),'B'),WEIGHTS_0=acc(np.tile([1,0,0,0],(len(a),1))))
  js['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,indices=acc(ix.ravel(),'H'),material=0)]))
  js['scenes'][0]['nodes'].append(len(js['nodes']));js['nodes'].append(nd)
 whole=[]
 for j,(name,m,bone,*_) in enumerate(parts):
  v,f,n,uv=(data[str(j)+k] for k in 'vfnu')
  key=next(i for i in range(49) if g['nodes'][i]['name']==bone)
  # reflection to eye frame. Flip winding, and V for the glTF texture convention.
  P=v[f].reshape(-1,3)*.001
  J=np.array([[-1,0,0],[0,0,1],[0,-1,0]])
  P=P@J.T+(rest[38,:3,3] if view else 0)
  N=n.reshape(-1,3)@J.T;N/=np.maximum(1.e-8,np.linalg.norm(N,axis=1,keepdims=True))
  Q=uv.reshape(-1,2)*[1,-1]+[0,1]
  A=np.column_stack([P,N,Q])
  if view:
   tan=data[str(j)+'t'].reshape(-1,4)
   A=np.column_stack([A,tan[:,:3]@J.T,tan[:,3]])
  A=A.reshape(len(f),3,-1)[:,::-1].reshape(-1,A.shape[1])
  if view:mesh(name,[A],key)
  else:whole.append(A)
 if not view:mesh('w-pistol-heavy',whole,0)
 while len(binary)%4:binary.append(0)
 js['buffers']=[dict(byteLength=len(binary))]
 txt=json.dumps(js,separators=(',',':')).encode();txt+=b' '*(-len(txt)%4)
 with open(path,'wb') as fo:
  fo.write(struct.pack('<4s4I',b'glTF',2,len(txt)+len(binary)+28,len(txt),0x4e4f534a));fo.write(txt);fo.write(struct.pack('<I4s',len(binary),b'BIN\0'));fo.write(binary)
 print(path,os.stat(path).st_size)
emit(True);emit(False)
