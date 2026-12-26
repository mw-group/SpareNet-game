"""Emit the reference armature verbatim, with sampled linear TR curves."""
from movement import *
from mathutils import Quaternion,Matrix
import json,struct
def stacked(p):
 return np.array([p[n] for n in names])
def deproject(models):
 for m in models:
  weights=np.array([[w.get(n,0) for n in names] for w in m.W])
  assert np.allclose(weights.sum(axis=1),1.) and max((weights>0).sum(1))<=4
  m.w=weights
  M=np.einsum('ij,jab->iab',weights,stacked(base))
  v=np.column_stack((m.V,np.ones(len(m.V))))
  m.bind=np.linalg.solve(M,v[...,None])[:,:,0]
  m.normal=np.einsum('ijk,ij->ik',M[:,:3,:3],m.N)
  m.normal/=np.maximum(.00001,np.linalg.norm(m.normal,axis=1)[:,None])
  print('bind bounds',m.name,m.bind.min(0).round(),m.bind.max(0).round())
def deform(models,pose):
 palette=stacked(pose)[:,:3].reshape(len(names),12)
 return [np.einsum('ijk,ik->ij',(m.w@palette).reshape(-1,3,4),m.bind) for m in models]
def publish(models):
 from copy import deepcopy
 buf=bytearray()
 doc=dict(asset=dict(version="2.0",generator="Blender 5.1 / Grinder"),scenes=[dict(nodes=[30])],scene=0,
          nodes=deepcopy(nodes),meshes=[],skins=[deepcopy(skin)],buffers=[{}],bufferViews=[],accessors=[],animations=[],
          textures=[dict(source=0)],materials=[dict(name='Whet',doubleSided=True,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1))])
 def view(a):
  buf.extend(bytes(-len(buf)%4))
  doc['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(a)))
  buf.extend(a)
  return len(doc['bufferViews'])-1
 def access(a,typ,fmt=5126,bounds=False):
  a=np.array(a,{5126:'<f4',5123:'<u2',5121:'u1'}[fmt])
  spec=dict(bufferView=view(a.tobytes()),type=typ,componentType=fmt,count=len(a))
  if bounds:
   spec.update(min=a.min(axis=0).reshape(-1).tolist(),max=a.max(axis=0).reshape(-1).tolist())
  doc['accessors'].append(spec)
  return len(doc['accessors'])-1
 assert access(ibm.transpose(0,2,1).reshape(-1,16),'MAT4')==skin['inverseBindMatrices']
 doc['images']=[dict(name='Ink',mimeType='image/jpeg',bufferView=view(open('tmp/ink.jpg','rb').read()))]
 for j,m in enumerate(models):
  doc['nodes'][[28,29,35,36,37][j]]=dict(mesh=j,skin=0,name=m.name)
  seen={};verts=[];tex=[];indices=[]
  for f,uv in zip(m.actual,m.UV[np.arange(len(m.F))[:,None],m.idx,:]):
   for i,t in zip(f,uv):
    k=(i,*t)
    if k not in seen:
     seen[k]=len(verts);verts.append(i);tex.append(t)
    indices.append(seen[k])
  w=m.w[verts];J=np.argsort(-w,axis=1)[:,:4]
  attrs=dict(POSITION=access(m.bind[verts,:3]@swap*.001,'VEC3',bounds=True),
    NORMAL=access(m.normal[verts]@swap,'VEC3'),
    TEXCOORD_0=access(np.array(tex)*[1/1024,-1/1024]+[0,1],'VEC2'),
    JOINTS_0=access(J,'VEC4',5121),WEIGHTS_0=access(np.take_along_axis(w,J,axis=1),'VEC4'))
  doc['meshes'].append(dict(name=m.name,primitives=[dict(attributes=attrs,indices=access(indices,'SCALAR',5123),material=0)]))
 bind_mats=np.linalg.inv(ibm.astype(float))
 for clip,N in lengths.items():
  # Off-beat control stations are baked onto the 30 Hz clock
  times=np.arange(N+1)
  source=access(times/30,'SCALAR',bounds=True)
  frames=np.array([stacked(motion(clip,t)[0]) for t in times])
  frames[:,:,:3,:3]=swap@frames[:,:,:3,:3]@swap
  frames[:,:,:3,3]=(frames[:,:,:3,3]@swap)*.001
  world=frames@bind_mats
  channels=[];samplers=[]
  for i,n in enumerate(names):
   local=world[:,i] if i==0 else np.linalg.inv(world[:,names.index(parent[n])])@world[:,i]
   q=np.array([list(Matrix(m[:3,:3]).to_quaternion()) for m in local])[:,[1,2,3,0]]
   for f in range(1,len(q)):
    if q[f]@q[f-1]<0:q[f]*=-1
   if i==0:q[:]=nodes[skin['joints'][0]]['rotation']
   p=local[:,:3,3].copy()
   if clip in ['stay','talk','stay2','talk2']:
    p[-1]=p[0];q[-1]=q[0]
    # match seam speeds while preserving the extremum
    if clip in ('stay2','talk2','talk','stay'):
     for x in (p,q):
      d=(x[1]-x[-2])*.5;x[1]=x[0]+d;x[-2]=x[0]-d
   q/=np.linalg.norm(q,axis=1)[:,None]
   for key,a,typ in [('rotation',q,'VEC4'),('translation',p,'VEC3')]:
    channels.append(dict(sampler=len(samplers),target=dict(node=skin['joints'][i],path=key)))
    samplers.append(dict(input=source,output=access(a,typ),interpolation='LINEAR'))
  doc['animations'].append(dict(name=clip,channels=channels,samplers=samplers))
 doc['buffers'][0]['byteLength']=len(buf)
 raw=json.dumps(doc,separators=(',',':')).encode();raw+=b' '*(-len(raw)%4)
 buf.extend(bytes(-len(buf)%4))
 with open('out/sw-grinder.glb','wb') as fp:
  fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(raw)+len(buf),len(raw),b'JSON')+raw+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
