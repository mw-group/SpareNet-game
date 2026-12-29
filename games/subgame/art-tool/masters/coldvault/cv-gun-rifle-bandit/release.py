"""Export Blender triangle meshes with the project's unchanged skin and bind frame."""
import os,struct,json,copy
import numpy as np
import bpy
from mathutils import Matrix
import rig,motion
from rig import glb,acc,vec,C,G,ib
B=np.diag([-1,-1,1,1])
D=B@C
def encode(path,objs,takes=None):
 skinned=takes is not None
 material={'name':'Canyon / Burnished','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicRoughnessTexture':{'index':2}},'normalTexture':{'index':1},'occlusionTexture':{'index':2}}
 j=dict(asset={'version':'2.0','generator':'Bandit / Blender 5.1'},scene=0,scenes=[{'nodes':[]}],nodes=[],meshes=[],accessors=[],buffers=[],bufferViews=[],images=[],textures=[{'source':i} for i in range(3)],materials=[material])
 buf=bytearray()
 def view(raw):
  j['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(raw)))
  buf.extend(raw);buf.extend(bytes(-len(buf)%4))
  return len(j['bufferViews'])-1
 def add(arr,typ,dtype='<f4',bounds=False):
  arr=np.asarray(arr,dtype=dtype)
  a=dict(bufferView=view(arr.tobytes()),componentType={'<f4':5126,'<u2':5123,'u1':5121}[dtype],type=typ,count=len(arr))
  if bounds:a.update(min=arr.min(0).reshape(-1).tolist(),max=arr.max(0).reshape(-1).tolist())
  j['accessors'].append(a)
  return len(j['accessors'])-1
 j['images']=[dict(name='bandit-'+key,mimeType='image/jpeg',bufferView=view(open('tmp/'+key+'.jpg','rb').read())) for key in ('base','normal','orm')]
 if skinned:
  j['nodes']=copy.deepcopy(rig.j['nodes'][:49])
  j['scenes'][0]['nodes'].append(0)
  j['skins']=[dict(skeleton=0,joints=list(range(49)),inverseBindMatrices=add(ib.transpose(0,2,1),'MAT4'))]
 transform=(np.linalg.inv(G) if skinned else C)@B
 for group in ([[o] for o in objs] if skinned else [objs]):
  ix=[];V=[];N=[];UV=[];T=[];sign=[]
  for ob in group:
   m=ob.data;m.calc_tangents();tex=m.uv_layers.active.data;unpack={}
   for f in m.polygons:
    for k in f.loop_indices:
     i=m.loops[k].vertex_index;u,v=tex[k].uv;l=m.loops[k];key=(i,u,v,*l.normal,*l.tangent,l.bitangent_sign)
     if key not in unpack:
      unpack[key]=len(V);V.append(tuple(m.vertices[i].co));N.append(tuple(l.normal));T.append(tuple(l.tangent));sign.append(l.bitangent_sign);UV.append((u,1-v))
     ix.append(unpack[key])
  n=np.array(N)@transform[:3,:3].T;n/=np.maximum(1e-12,np.linalg.norm(n,axis=1)[:,None])
  attrs=dict(POSITION=add(vec(transform,V),'VEC3',bounds=True),NORMAL=add(n,'VEC3'),TEXCOORD_0=add(UV,'VEC2'))
  t=np.array(T)@transform[:3,:3].T;t-=np.einsum('ij,ij->i',t,n)[:,None]*n
  t/=np.maximum(1e-10,np.linalg.norm(t,axis=1)[:,None])
  assert np.min(np.linalg.norm(t,axis=1))>.99
  attrs['TANGENT']=add(np.column_stack((t,sign)),'VEC4')
  name=group[0].name if skinned else 'w-rifle-bandit'
  node=dict(name=name,mesh=len(j['meshes']))
  if skinned:
   node['skin']=0
   attrs.update(JOINTS_0=add([[group[0]['bone'],0,0,0]]*len(V),'VEC4','u1'),WEIGHTS_0=add([[1,0,0,0]]*len(V),'VEC4'))
  j['meshes'].append(dict(name=name,primitives=[dict(indices=add(ix,'SCALAR','<u2'),attributes=attrs,material=0)]))
  j['scenes'][0]['nodes'].append(len(j['nodes']));j['nodes'].append(node)
 if skinned:
  j['animations']=[]
  for name,M in takes.items():
   samp=[];ch=[]
   time=add(np.arange(len(M))/30,'SCALAR',bounds=True)
   for i in range(49):
    r=np.linalg.inv(M[:,rig.parent[i]])@M[:,i] if i else M[:,0]
    q=np.array([tuple(Matrix(a).to_quaternion()) for a in r])[:,[1,2,3,0]]
    for k in range(1,len(q)):
     if q[k]@q[k-1]<0:q[k]*=-1
    for pathkey,A,typ in [('translation',r[:,:3,3],'VEC3'),('rotation',q,'VEC4')]:
     ch.append(dict(target=dict(node=i,path=pathkey),sampler=len(samp)))
     samp.append(dict(input=time,output=add(A,typ),interpolation='LINEAR'))
   j['animations'].append(dict(name=name,samplers=samp,channels=ch))
 j['buffers']=[dict(byteLength=len(buf))]
 J=json.dumps(j,separators=(',',':'),allow_nan=False).encode()
 J+=b' '*(-len(J)%4)
 with open(path,'wb') as fp:
  fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(J)+len(buf),len(J),b'JSON')+J+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def arms(g):
 j,b=glb('refs/arms-police.glb')
 paths=[]
 for i,img in enumerate(j['images']):
  v=j['bufferViews'][img['bufferView']];off=v.get('byteOffset',0)
  paths.append('tmp/uniform%d.jpg'%i)
  open(paths[-1],'wb').write(b[off:off+v['byteLength']])
 m=g['surf'](paths,'Police uniform')
 objects=[]
 for mesh in j['meshes']:
  p=mesh['primitives'][0];a={k:acc(j,b,i) for k,i in p['attributes'].items()}
  F=acc(j,b,p['indices']).reshape(-1,3).astype(int);uv=a['TEXCOORD_0'].copy();uv[:,1]=1-uv[:,1]
  ob=g['mesh'](mesh['name'],vec(D,a['POSITION']),F,uv[F],m,False)
  ob.data.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
  objects.append((ob,a))
 return objects
shots=[('idle',38),('run',9),('fire',2),('aim-idle',30),('reload',18),('reload',45),('reload-empty',67),('look',24)]
def finish(g):
 takes=motion.actions();vm=g['vm'];args=g['args'];render=g['render']
 encode('out/vm-rifle-bandit.glb',vm,takes)
 if 'qa' in args:
  import qa
  qa.moving(vm,takes)
 for ob in vm:ob.hide_render=True
 w=g['build'](True,g['M'])
 if 'qa' in args:qa.check(w)
 encode('out/w-rifle-bandit.glb',w)
 g['proofs'](w,'w')
 for ob in w:ob.hide_render=True
 for ob in vm:ob.hide_render=False
 A=arms(g)
 def pose(key,k,local=False):
  m=takes[key][k];change=m@ib
  space=B@G@np.linalg.inv(change[38]) if local else D
  for ob in vm:
   ob.matrix_world=Matrix(space@change[ob['bone']]@np.linalg.inv(G)@B)
  for ob,a in A:
   V=np.column_stack([a['POSITION'],np.ones(len(a['POSITION']))])
   Y=np.einsum('ijkl,il,ij->ik',change[a['JOINTS_0']],V,a['WEIGHTS_0'])
   ob.data.vertices.foreach_set('co',np.asarray(vec(space,Y[:,:3]),np.float32).ravel());ob.data.update()
 for i,(name,k) in enumerate(shots):
  pose(name,k);render('eye%d'%i,1504,846)
 if 'check' in args:
  g['flat'](vm,True)
  g['scene'].cycles.samples=3
  uniform=g['shader'](bpy.data.images.load(os.path.abspath('tmp/uniform0.jpg'),check_existing=True))
  for ob,a in A:ob.data.materials[0]=uniform
  for idx,(name,k) in enumerate(shots):
   pose(name,k);render('flat-eye%d'%idx,1280,720)
  for name,k in [('draw',0),('look',62),('aim-fire',2),('reload',29),('reload',40),('reload-empty',62)]:
   pose(name,k);render('test%s%d'%(name,k),800,450)
  for name,k in [('idle',0),('reload',18),('reload-empty',67),('fire',2)]:
   pose(name,k,True)
   for l,eye in enumerate([(-2,-.12,.5),(2,.35,-.35)]):
    render('hands%s%d'%(name,l),1400,700,eye,(0,127,5),.57)
 g['flat'](vm,False)
 import press
 press.page(g,shots,takes,vm,w)
