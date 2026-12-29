import pickle,collections,copy
from rig import *
def write(level):
 vm=bool(level);name=('vm' if vm else 'w')+'-rifle-scoped'
 nodes=copy.deepcopy(r['nodes'][:49]) if vm else []
 roots=[0] if vm else []
 gl={'asset':{'version':'2.0','generator':'Blender 5.1 / Canyon Station'},'scene':0,'scenes':[{'nodes':roots}],'nodes':nodes,'meshes':[],'bufferViews':[],'accessors':[], 'images':[], 'textures':[], 'materials':copy.deepcopy(r['materials'])}
 gl['materials'][0]['name']='Sage phosphate'
 buf=bytearray()
 def store(d):
  while len(buf)%4:buf.append(0)
  gl['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(d)))
  buf.extend(d);return len(gl['bufferViews'])-1
 def acc(x,fmt=5126,mm=False):
  x=np.asarray(x,dtype={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[fmt]).reshape(len(x),-1)
  k=dict(bufferView=store(x.tobytes()),count=len(x),componentType=fmt,type={1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4',16:'MAT4'}[x.shape[1]])
  if mm:k.update(min=x.min(0).tolist(),max=x.max(0).tolist())
  gl['accessors'].append(k);return len(gl['accessors'])-1
 for i,tag in enumerate(['Sage','Tangent','ORM']):
  gl['images'].append(dict(name=tag,bufferView=store(open(f'tmp/map{i}.jpg','rb').read()),mimeType='image/jpeg'))
  gl['textures'].append(dict(source=i))
 if vm:
  gl['skins']=copy.deepcopy(r['skins']);gl['skins'][0]['inverseBindMatrices']=acc(get(0))
  gl['animations']=[]
  for action,n in frames.items():
   sam=[];ch=[];time=acc(np.arange(n+1)/30,mm=True)
   for path,x in zip(('translation','rotation'),keys(action)):
    for i in range(49):
     ch.append({'target':{'node':i,'path':path},'sampler':len(sam)})
     sam.append(dict(input=time,output=acc(x[:,i]),interpolation='LINEAR'))
   gl['animations'].append(dict(name=action,samplers=sam,channels=ch))
 parts=collections.defaultdict(list);total=0
 for group,bone,A,idx in pickle.load(open('tmp/meshes','rb'))[level]:
  parts[group if vm else name].append((bone,A,idx));total+=len(idx)
 for group,arr in parts.items():
  X=[];face=[];joints=[];start=0
  for bone,A,idx in arr:
   X.append(A);face.append(idx+start);joints.extend([bone]*len(A));start+=len(A)
  A=np.concatenate(X);idx=np.concatenate(face)
  # Coalesce identical corners without welding seams or hard edges.
  B=np.c_[A[:,:6],A[:,10:12],joints].astype('f')
  _,select,index=np.unique(B,axis=0,return_index=True,return_inverse=True)
  A=A[select];idx=index[idx];joints=np.array(joints)[select]
  m=D@(hold if vm else mat());uv=A[:,10:12].copy();uv[:,1]=1-uv[:,1]
  att=dict(POSITION=acc(points(m,A[:,:3])*.001,mm=True),NORMAL=acc(A[:,3:6]@m[:3,:3].T),TEXCOORD_0=acc(uv))
  if vm:
   att.update(JOINTS_0=acc(np.column_stack([joints,np.zeros((len(A),3))]),5121),WEIGHTS_0=acc(np.tile([1.,0.,0.,0.],(len(A),1))))
  p=dict(attributes=att,indices=acc(idx.flatten(),5123 if len(A)<65536 else 5125),material=0)
  roots.append(len(nodes));o=dict(name=group,mesh=len(gl['meshes']))
  if vm:o.update(skin=0)
  nodes.append(o);gl['meshes'].append(dict(name=group,primitives=[p]))
 while len(buf)%4:buf.append(0)
 gl['buffers']=[dict(byteLength=len(buf))]
 data=json.dumps(gl,separators=(',',':')).encode();data+=b' '*(-len(data)%4)
 with open('out/'+name+'.glb','wb') as file:file.write(struct.pack('<4sIIII',b'glTF',2,28+len(data)+len(buf),len(data),0x4e4f534a)+data+struct.pack('<II',len(buf),0x004e4942)+buf)
 print(name,total,len(parts),sum(map(len,parts.values())))
if __name__=='__main__':write(1);write(0)
