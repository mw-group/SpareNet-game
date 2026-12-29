import copy,os,struct,json,pickle
from rig import *
def quat(m):
 # symmetric quaternion fit corrects floating point drift in the source rotations
 x,y,z=m[:3,:3]
 Q=np.array([[x[0]-y[1]-z[2],x[1]+y[0],x[2]+z[0],z[1]-y[2]],
 [y[0]+x[1],y[1]-x[0]-z[2],y[2]+z[1],x[2]-z[0]],
 [z[0]+x[2],z[1]+y[2],z[2]-x[0]-y[1],y[0]-x[1]],
 [z[1]-y[2],x[2]-z[0],y[0]-x[1],x[0]+y[1]+z[2]]])
 return np.linalg.eigh(Q)[1][:,-1]
def write(vm):
 model=('vm' if vm else 'w')+'-rifle-bullpup'
 data=dict(asset=dict(version='2.0',generator='Blender 5.1 / Canyon Station'),scene=0,scenes=[dict(nodes=[0] if vm else [])],nodes=copy.deepcopy(ag['nodes'][:49]) if vm else [],meshes=[],materials=[dict(name='Sand and phosphate',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicRoughnessTexture=dict(index=2)),normalTexture=dict(index=1),occlusionTexture=dict(index=2))],textures=[],images=[],accessors=[],bufferViews=[])
 binary=bytearray()
 def view(raw):
  i=len(data['bufferViews']);data['bufferViews'].append(dict(buffer=0,byteOffset=len(binary),byteLength=len(raw)))
  binary.extend(raw);binary.extend(bytes(-len(binary)%4));return i
 def accessor(array,bounds=False):
  a=np.ascontiguousarray(array);a=a.reshape(len(array),-1)
  n=a.shape[1];tp={1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4',16:'MAT4'}[n]
  x=dict(bufferView=view(a.tobytes()),componentType={'f':5126,'H':5123,'B':5121,'I':5125}[a.dtype.char],count=len(a),type=tp)
  if bounds:x.update(min=a.min(0).tolist(),max=a.max(0).tolist())
  data['accessors'].append(x);return len(data['accessors'])-1
 for i,n in enumerate(['sand','normal','orm']):
  data['images'].append(dict(name=n,mimeType='image/jpeg',bufferView=view(open('tmp/'+n+'.jpg','rb').read())))
  data['textures'].append(dict(source=i))
 if vm:
  data['skins']=[dict(joints=list(range(49)),inverseBindMatrices=accessor(get(ag,ab,ag['skins'][0]['inverseBindMatrices'])))]
  data['animations']=[]
  idle=keys('idle')[0];ads=keys('aim-idle')[0]
  for source in g['animations']:
   name=source['name'];poses=keys(name)
   if name!='draw':poses[0]=ads if name in ['aim-fire','aim-idle'] else idle
   if name!='away':poses[-1]=ads if name.startswith('aim') else idle
   ani=dict(name=name,channels=[],samplers=[]);data['animations'].append(ani)
   times=accessor(np.arange(len(poses),dtype='f')/np.float32(30),True)
   for j in range(49):
    q=np.stack([quat(frame[j]) for frame in poses])
    for i in range(1,len(q)):
     if q[i]@q[i-1]<0:q[i]*=-1
    for path,samples in [('translation',poses[:,j,:3,3]),('rotation',q)]:
     ani['channels'].append(dict(sampler=len(ani['samplers']),target=dict(node=j,path=path)))
     ani['samplers'].append(dict(input=times,output=accessor(samples.astype('f')),interpolation='LINEAR'))
 P=pickle.load(open('tmp/'+('uv' if vm else 'world')+'.pkl','rb'))
 def add(name,group):
  T=bind if vm else inv(A)
  records=[]
  for d in group:
   v=trans(T,d['v'][d['f']]*.001)
   nn=unit(d['n']@T[:3,:3].T)
   records.append(np.concatenate([v,nn,d['uv']/4096],axis=-1).reshape(-1,8))
  a=np.concatenate(records).astype('f')
  assert np.isfinite(a).all()
  a,indices=np.unique(a,axis=0,return_inverse=True)
  att=dict(POSITION=accessor(a[:,:3],True),NORMAL=accessor(a[:,3:6]),TEXCOORD_0=accessor(a[:,6:]))
  if vm:
   weights=np.zeros((len(a),4),'f');weights[:,0]=1
   joints=np.zeros((len(a),4),'B');joints[:,0]=group[0]['bone']
   att.update(JOINTS_0=accessor(joints),WEIGHTS_0=accessor(weights))
  assert len(a)<65536
  primitive=dict(attributes=att,indices=accessor(indices.ravel().astype('H')),material=0)
  node=dict(name=name,mesh=len(data['meshes']))
  if vm:node.update(skin=0)
  data['meshes'].append(dict(name=name,primitives=[primitive]))
  data['scenes'][0]['nodes'].append(len(data['nodes']));data['nodes'].append(node)
 if vm:
  for d in P:add('gun-'+d['name'],[d])
 else:add(model,P)
 data['buffers']=[dict(byteLength=len(binary))]
 h=json.dumps(data,separators=(',',':')).encode();h+=b' '*(-len(h)%4)
 with open('out/'+model+'.glb','wb') as stream:
  stream.write(struct.pack('<4sIII4s',b'glTF',2,len(binary)+len(h)+28,len(h),b'JSON'));stream.write(h);stream.write(struct.pack('<I4s',len(binary),b'BIN\0'));stream.write(binary)
 print(model,sum(len(d['f']) for d in P),'tris',len(binary))
if __name__=='__main__':
 write(True);write(False)
