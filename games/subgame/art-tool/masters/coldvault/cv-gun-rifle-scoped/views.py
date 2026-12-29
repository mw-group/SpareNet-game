from studio import *
from readref import *
vm,buf=read('out/vm-rifle-scoped.glb');worldmodel,wb=read('out/w-rifle-scoped.glb')
def play(act,f):
 an=next(k for k in vm['animations'] if k['name']==act)
 loc=np.tile(np.eye(4),(49,1,1))
 for ch in an['channels']:
  target=ch['target'];v=get(an['samplers'][ch['sampler']]['output'],vm,buf)[f].astype(float);m=loc[target['node']]
  if target['path']=='translation':m[:3,3]=v*1000
  else:m[:3,:3]=quat(v)
 return world(loc)
def material(obj,data,name):
 mat=bpy.data.materials.new(name);mat.use_nodes=True
 nt=mat.node_tree;link=nt.links.new;new=nt.nodes.new
 bs=nt.nodes.get('Principled BSDF')
 refs=[]
 for i,desc in enumerate(obj['images']):
  h=obj['bufferViews'][desc['bufferView']];q=h.get('byteOffset',0)
  file=os.path.abspath('tmp/'+name+str(i)+'.jpg');open(file,'wb').write(data[q:q+h['byteLength']])
  tex=new('ShaderNodeTexImage');tex.image=bpy.data.images.load(file)
  if i:tex.image.colorspace_settings.name='Non-Color'
  refs.append(tex.outputs[0])
 split=new('ShaderNodeSeparateColor');link(refs[2],split.inputs[0])
 norm=new('ShaderNodeNormalMap');link(refs[1],norm.inputs['Color']);link(norm.outputs[0],bs.inputs['Normal'])
 link(refs[0],bs.inputs['Base Color']);link(split.outputs[1],bs.inputs['Roughness']);link(split.outputs[2],bs.inputs['Metallic'])
 return mat,refs[0]
def unlit(m,b):
 nt=m.node_tree;node=nt.nodes.new('ShaderNodeEmission')
 nt.links.new(b,node.inputs[0]);nt.links.new(node.outputs[0],nt.nodes.get('Material Output').inputs[0])
def draw(asset,binary,skin,M,material):
 objects=[]
 for obj in asset['meshes']:
  p=obj['primitives'][0]
  attrib={k:get(i,asset,binary) for k,i in p['attributes'].items()}
  v=attrib['POSITION'].astype(float);n=attrib['NORMAL'].astype(float)
  if skin is not None:
   W=attrib['WEIGHTS_0'];js=attrib['JOINTS_0']
   mats=np.einsum('ij,ijkl->ikl',W,skin[js])
   v=np.einsum('ijk,ik->ij',mats[:,:3,:3],v)+mats[:,:3,3]
   n=np.einsum('ijk,ik->ij',mats[:,:3,:3],n)
  v=points(M,v);n=n@M[:3,:3].T
  uv=attrib['TEXCOORD_0'].copy();uv[:,1]=1-uv[:,1]
  ob=mesh(obj['name'],v,get(p['indices'],asset,binary).reshape(-1,3),n,uv);ob.data.materials.append(material);objects.append(ob)
 return objects
def remove(obs):
 for ob in obs:bpy.data.meshes.remove(ob.data,do_unlink=True)
def game(act,f,mat,arms):
 P=play(act,f);P[:,:3,3]*=.001
 skin=P@get(0,vm,buf).reshape(-1,4,4).transpose(0,2,1)
 return draw(vm,buf,skin,np.eye(4),mat)+draw(a,c,skin,np.eye(4),arms)
shots=[('idle',32),('run',11),('fire',2),('aim-idle',18),('reload',20),('reload',46),('reload-empty',67),('look',32)]
def views(args):
 setup()
 scene.cycles.samples=9;scene.view_settings.exposure=-.44
 scene.view_settings.look='AgX - Medium High Contrast'
 first,tex=material(vm,buf,'atlas')
 h=inv(hold)@D;h[:3,3]*=.001
 if 'soft' in args or 'flat' in args:
  for i in (1,0):
   if i==0:unlit(first,tex);scene.view_settings.view_transform='Standard';scene.view_settings.exposure=0;scene.view_settings.look='None';scene.cycles.samples=4;scene.cycles.use_denoising=False;scene.cycles.max_bounces=0
   if ('soft' if i else 'flat') not in args:continue
   for j in (1,0):
    obs=draw(vm,buf,None,h,first) if j else draw(worldmodel,wb,None,D,first)
    render(f'gun{j}{i}a',1600,800,(-1,.085,.014))
    render(f'gun{j}{i}b',1600,824,(1,-.31,.28),at=(0,.085,.004),width=.86)
    if not i:
     render(f'end{j}a',350,760,(0,1,.014),width=.42);render(f'end{j}b',350,760,(0,-1,.014),width=.42)
    if i and j:render('macro',2000,784,(-.54,-.86,.34),at=(0,.025,.126),width=.465)
    remove(obs)
 if 'game' in args or 'contact' in args:
  scene.view_settings.exposure=-.14
  arms,tex2=material(a,c,'arms')
  if 'contact' in args:
   unlit(first,tex);unlit(arms,tex2);scene.view_settings.view_transform='Standard';scene.cycles.samples=1;scene.cycles.use_denoising=False
  for i,(act,f) in enumerate(shots):
   obs=game(act,f,first,arms)
   render(('shot' if 'game' in args else 'test')+str(i),960 if 'game' in args else 768,540 if 'game' in args else 432)
   if i==0 and 'contact' in args:
    for k,pos in enumerate([(-1,.3,-.25),(1,.3,-.25),(.4,.35,-1)]):
     render('grip'+str(k),1200,640,pos,at=(.09,.34,-.209),width=.53)
   remove(obs)
