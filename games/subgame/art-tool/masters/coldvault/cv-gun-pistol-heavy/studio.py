from common import *
from mathutils import Vector
reset()
C=bpy.context;D=bpy.data;scene=C.scene
scene.render.engine='CYCLES'
scene.cycles.samples=4;scene.cycles.use_denoising=True;scene.cycles.max_bounces=2
scene.cycles.diffuse_bounces=1;scene.cycles.glossy_bounces=1;scene.cycles.use_adaptive_sampling=False
scene.render.film_transparent=True
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=.35
scene.render.resolution_percentage=100
worlddata=D.worlds.new('box');scene.world=worlddata;worlddata.use_nodes=True
bg=worlddata.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.36,.38,.44,1);bg.inputs[1].default_value=.62
def point(o,to):
 o.rotation_euler=(Vector(to)-o.location).to_track_quat('-Z','Y').to_euler()
def light(p,power,size,color,ratio=1.0):
 lamp=D.lights.new('soft','AREA');o=D.objects.new('light',lamp);C.collection.objects.link(o);o.location=p
 lamp.energy=power;lamp.color=color;lamp.shape='RECTANGLE';lamp.size=size;lamp.size_y=size*ratio;point(o,(0,.12,0))
light((-.52,.08,.6),9,.7,(1,.84,.68),.58)
light((.32,.55,.42),12,.61,(.72,.86,1),.25)
light((-.09,-.6,.016),4,.55,(.84,.91,1),.5)
light((.52,-.2,-.12),4,.56,(1,.84,.66),.48)
cam=D.cameras.new('eye');camera=D.objects.new('lens',cam);C.collection.objects.link(camera);scene.camera=camera
cam.clip_start=.01;cam.clip_end=10
def render(tag,w,h,ax=None,scale=.32,center=(0,.079,.015)):
 scene.render.resolution_x=w;scene.render.resolution_y=h
 if ax is not None:
  cam.type='ORTHO';cam.ortho_scale=scale;camera.location=Vector(ax).normalized()+Vector(center);point(camera,center)
 else:
  cam.type='PERSP';cam.sensor_fit='VERTICAL';cam.sensor_height=24;cam.lens=12/math.tan(radians(32.5))
  camera.location=(0,0,0);camera.rotation_euler=(pi*.5,0,0)
 scene.render.filepath=os.path.abspath('tmp/'+tag+'.png')
 bpy.ops.render.render(write_still=True)
def tex(g,b,name,flat=False):
 m=D.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear()
 out=n.new('ShaderNodeOutputMaterial')
 bs=n.new('ShaderNodeBsdfPrincipled' if not flat else 'ShaderNodeEmission')
 l.new(bs.outputs[0],out.inputs[0])
 def img(j):
  path=os.path.abspath('tmp/'+name+str(j)+'.jpg')
  view=g['bufferViews'][g['images'][g['textures'][j]['source']]['bufferView']]
  start=view.get('byteOffset',0)
  open(path,'wb').write(b[start:start+view['byteLength']])
  t=n.new('ShaderNodeTexImage');t.image=D.images.load(path,check_existing=True)
  if j:t.image.colorspace_settings.name='Non-Color'
  return t.outputs[0]
 l.new(img(0),bs.inputs[0])
 if flat:return m
 nm=n.new('ShaderNodeNormalMap');l.new(img(1),nm.inputs['Color']);l.new(nm.outputs[0],bs.inputs['Normal'])
 orm=n.new('ShaderNodeSeparateColor');l.new(img(2),orm.inputs[0]);l.new(orm.outputs[1],bs.inputs['Roughness']);l.new(orm.outputs[2],bs.inputs['Metallic'])
 return m
B=np.array([[-1.,0,0],[0,0,1],[0,1,0]])
def load(path,ma):
 g,b=glb(path)
 if ma=='arms':ma=tex(g,b,'kit')
 objects=[]
 if 'skins' in g:ib=read(g,b,g['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
 for mesh in g['meshes']:
  pr=mesh['primitives'][0]
  def attr(t):return read(g,b,pr['attributes'][t])
  v=attr('POSITION');norm=attr('NORMAL')
  f=read(g,b,pr['indices']).reshape(-1,3).astype('i')
  uv=attr('TEXCOORD_0')*[1,-1]+[0,1]
  me=D.meshes.new(mesh['name']);me.from_pydata((v@B.T).tolist(),[],f.tolist());me.update()
  layer=me.uv_layers.new();layer.uv.foreach_set('vector',uv[f].astype('f').ravel())
  me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
  obj=D.objects.new(mesh['name'],me);C.collection.objects.link(obj);me.materials.append(ma)
  me.normals_split_custom_set_from_vertices((norm@B.T).tolist())
  if 'skins' in g:objects.append([obj,v,norm,attr('JOINTS_0'),attr('WEIGHTS_0'),ib])
  else:objects.append([obj])
 return objects,g
def pose_mesh(lst,W):
 for o,v,n,j,wt,ib in lst:
  mat=((W@ib)[j]*wt[:,:,None,None]).sum(1)
  vn=(np.einsum('ijk,ik->ij',mat[:,:3,:3],v)+mat[:,:3,3])@B.T
  nn=np.einsum('ijk,ik->ij',mat[:,:3,:3],n)@B.T
  mesh=o.data;mesh.vertices.foreach_set('co',vn.astype('f').ravel());mesh.update()
  mesh.normals_split_custom_set_from_vertices(nn.tolist())
def hide(lst,hide):
 for o,*_ in lst:o.hide_render=hide
def staticpose(g):
 w=world(g,local(g));return T(*-w[38,:3,3])@w
def action(g,b,name,f):
 l=local(g);clip=next(a for a in g['animations'] if a['name']==name)
 for c in clip['channels']:
  j=c['target']['node'];v=read(g,b,clip['samplers'][c['sampler']]['output'])[f]
  if len(v)==3:l[j][:3,3]=v
  else:l[j][:3,:3]=mat(v)
 return world(g,l)
g,b=glb('out/vm-pistol-heavy.glb')
coat=tex(g,b,'Satin');unlit=tex(g,b,'Flat',True)
vm,_=load('out/vm-pistol-heavy.glb',coat)
wm,_=load('out/w-pistol-heavy.glb',coat)
final='sheet' in arg or not arg
hide(wm,True)
if 'hands' not in arg:
 pose_mesh(vm,staticpose(g))
 for k,lst in enumerate((vm,wm)):
  hide(vm,k!=0);hide(wm,k!=1)
  if final:
   scene.cycles.samples=13
   render('p'+str(k)+'a',1224,720,(-1,-.36,.25),.315)
   render('p'+str(k)+'b',1224,720,(1,.29,.16),.315)
  else:
   render('side'+str(k),940,560,(-1,-.29,.29))
   render('nose'+str(k),850,600,(.75,.86,.4),.285)
   if k==0:
    render('ends',590,610,(.02,-1,.1),.19)
    render('bore',590,610,(-.02,1,.09),.19)
  for o,*_ in lst:o.data.materials[0]=unlit
  scene.view_settings.view_transform='Standard';scene.view_settings.look='None';scene.view_settings.exposure=0
  scene.cycles.samples=7 if final else 3;scene.cycles.use_denoising=False
  render('p'+str(k)+'c',1160 if final else 940,685 if final else 560,(-1,0,.012),.318)
  if final:render('p'+str(k)+'d',1160,685,(1,.16,.055),.318)
  for o,*_ in lst:o.data.materials[0]=coat
  scene.cycles.use_denoising=True;scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.35
hide(wm,True);hide(vm,False)
if final and 'hands' not in arg:
 scene.cycles.samples=13
 render('macro1',854,598,(-.74,.85,.48),.087,(0,.179,.07))
 render('macro2',854,598,(-.74,-.91,.52),.091,(0,-.007,.067))
 render('macro3',854,598,(1,.54,.3),.081,(0,-.002,-.008))
arms,_=load('refs/arms-police.glb','arms')
scene.cycles.samples=10 if final else 3
for tag,act,f in [('idle','idle',0),('aim','aim-idle',0),('look','look',31),('out','reload',23),('in','reload',46),('run','run',6),('fire','fire',2),('close','reload-empty',58)]:
 W=action(g,b,act,f);pose_mesh(vm+arms,W)
 render(tag,1152 if final else 768,648 if final else 432)
if final:py('page.py')
