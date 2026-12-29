# Direct GLB writer keeps the shared rest matrices and animation names bit-for-bit.
from motion import *
from mathutils import Matrix
from copy import deepcopy
class Writer:
 def __init__(self,skin):
  self.b=bytearray();self.j=j=dict(asset={'version':'2.0','generator':'Canyon Station / Blender 5.1'},scene=0,scenes=[{'nodes':[0] if skin else []}],nodes=[],meshes=[],accessors=[],bufferViews=[],textures=[{'source':i} for i in range(3)])
  j['images']=[dict(name='Burnish'+suffix,mimeType='image/jpeg',bufferView=self.add(Path('tmp/'+nm+'.jpg').read_bytes())) for nm,suffix in [('oxide',''),('normal','-normal'),('orm','-orm')]]
  j['materials']=[dict(name='Burnish',pbrMetallicRoughness={'baseColorTexture':{'index':0},'metallicRoughnessTexture':{'index':2}},normalTexture={'index':1},occlusionTexture={'index':2})]
  self.skin=skin
  if skin:
   j['nodes']=deepcopy(arms.ns[:49]);j['skins']=deepcopy(arms.j['skins'])
   j['skins'][0]['inverseBindMatrices']=self.acc(arms.arr(0),'MAT4')
   j['animations']=[]
 def add(self,bs):
  i=len(self.j['bufferViews']);self.j['bufferViews'].append(dict(buffer=0,byteOffset=len(self.b),byteLength=len(bs)))
  self.b.extend(bs);self.b.extend(b'\x00'*(-len(self.b)%4));return i
 def acc(self,a,form,num=5126,bounds=False):
  arr=np.asarray(a,dtype={5126:'<f4',5121:'u1',5123:'<u2'}[num])
  d=dict(bufferView=self.add(arr.tobytes()),componentType=num,count=len(arr),type=form)
  if bounds:
   q=arr.reshape(len(arr),-1);d.update(min=q.min(0).tolist(),max=q.max(0).tolist())
  self.j['accessors'].append(d);return len(self.j['accessors'])-1
 def geometry(self,name,objects):
  j=self.j
  ids=[];verts={};xyzs=[];norms=[];uvs=[];joints=[];tangents=[]
  for ob in objects:
   mesh=ob.data;mesh.calc_tangents();uvs0=mesh.uv_layers.active.data
   for f in mesh.polygons:
    assert len(f.vertices)==3
    for k in f.loop_indices:
     i=mesh.loops[k].vertex_index;pt=mesh.vertices[i]
     uv=tuple(uvs0[k].uv)
     # Duplicate vertices only on UV seams
     normal=tuple(mesh.corner_normals[k].vector)
     tangent=tuple(mesh.loops[k].tangent)
     sign=mesh.loops[k].bitangent_sign
     ref=(ob.name,i,uv,normal,tangent,sign)
     if ref not in verts:
      verts[ref]=len(xyzs)
      v0=np.array(pt.co)
      if self.skin:v0+=bind[38,:3,3]*.001
      xyzs.append(v0@C);norms.append(unit(np.array(normal))@C)
      tangents.append([*(unit(np.array(tangent))@C),sign])
      uvs.append([uv[0],1-uv[1]]);joints.append([ob['bone'],0,0,0])
     ids.append(verts[ref])
  attrs={'POSITION':self.acc(xyzs,'VEC3',bounds=True),'NORMAL':self.acc(norms,'VEC3'),'TANGENT':self.acc(tangents,'VEC4'),'TEXCOORD_0':self.acc(uvs,'VEC2')}
  node={'name':name,'mesh':len(j['meshes'])}
  if self.skin:
   attrs['JOINTS_0']=self.acc(joints,'VEC4',5121)
   attrs['WEIGHTS_0']=self.acc([[1,0,0,0]]*len(xyzs),'VEC4')
   node['skin']=0
  j['scenes'][0]['nodes'].append(len(j['nodes']));j['nodes'].append(node)
  j['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,indices=self.acc(ids,'SCALAR',5123),material=0)]))
 def anim(self,name,length):
  chan=[];samp=[]
  tm=self.acc(np.arange(length+1)/30,'SCALAR',bounds=True)
  def channel(j,path,val):
   chan.append(dict(sampler=len(samp),target={'node':j,'path':path}))
   samp.append(dict(interpolation='LINEAR',input=tm,output=self.acc(val,'VEC4' if path=='rotation' else 'VEC3')))
  par={c:j for j,o in enumerate(arms.ns[:49]) for c in o.get('children',[])}
  m=np.array([pose(name,i) for i in range(length+1)])
  for k in range(49):
   local=np.linalg.inv(m[:,par[k]])@m[:,k] if k else mat(C.T)@m[:,k]
   t=local[:,:3,3]/1000
   q=np.array([np.roll(np.array(Matrix(a[:3,:3]).to_quaternion()),-1) for a in local])
   for i in range(1,len(q)):
    if np.dot(q[i],q[i-1])<0:q[i]*=-1
   channel(k,'translation',t);channel(k,'rotation',q)
   if k==45 and name=='bolt':
    # reset the spent case while off-screen
    scale=np.ones((length+1,3));scale[22:25]=.0001;channel(k,'scale',scale)
  self.j['animations'].append(dict(name=name,channels=chan,samplers=samp))
 def finish(self,f):
  self.j['buffers']=[dict(byteLength=len(self.b))]
  js=json.dumps(self.j,separators=(',',':'),allow_nan=False).encode();js+=b' '*(-len(js)%4)
  Path('out/'+f+'.glb').write_bytes(struct.pack('<4s4I',b'glTF',2,len(self.b)+len(js)+28,len(js),0x4E4F534A)+js+struct.pack('<I4s',len(self.b),b'BIN\x00')+self.b)
def save(hi,lo):
 w=Writer(False);w.geometry('w-sniper-bolt',lo);w.finish('w-sniper-bolt')
 vm=Writer(True)
 for ob in hi:vm.geometry(ob.name,[ob])
 for n,f in frames.items():vm.anim(n,f)
 vm.finish('vm-sniper-bolt')
