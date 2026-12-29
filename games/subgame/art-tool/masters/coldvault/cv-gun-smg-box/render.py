from kiln import *
from mathutils import Vector
import kiln as K
palette=['344551','2d3844','48494b','646364','262423','b19976','3b4146','a6814a','736743']
def studio(preview=False):
 sc=bpy.context.scene
 sc.render.engine='CYCLES'
 sc.cycles.samples=3 if preview else 9
 sc.cycles.use_denoising=True
 sc.cycles.max_bounces=3
 sc.render.film_transparent=True
 sc.render.image_settings.color_mode='RGBA'
 sc.render.image_settings.file_format='PNG'
 sc.render.resolution_percentage=100
 sc.view_settings.view_transform='AgX'
 sc.view_settings.look='AgX - Medium High Contrast'
 sc.view_settings.exposure=.2
 sc.world=bpy.data.worlds.new('sky')
 sc.world.use_nodes=True
 bg=sc.world.node_tree.nodes.get('Background')
 bg.inputs[0].default_value=(.62,.71,.83,1);bg.inputs[1].default_value=.78
 for i,(p,col,pow,size) in enumerate([((-.45,.4,.65),(1,.87,.72),13,.45),((.4,-.2,.4),(.67,.81,1),19,.5),((-.08,-.62,.18),(.87,.93,1),6,.31),((.1,.24,-.5),(1,.82,.65),4,.42)]):
  light=bpy.data.lights.new(str(i),'AREA');light.energy=pow;light.shape='DISK';light.size=size;light.color=col
  obj=bpy.data.objects.new(str(i),light);sc.collection.objects.link(obj);obj.location=p;obj.rotation_euler=(-V(p)).to_track_quat('-Z','Y').to_euler()
 cam=bpy.data.cameras.new('camera');sc.camera=bpy.data.objects.new('camera',cam)
 sc.collection.objects.link(sc.camera);cam.clip_start=.004;cam.clip_end=10
 return sc
def shoot(sc,name,direction,target=(0,-.036,-.023),scale=.52,size=(1050,640)):
 cam=sc.camera
 if direction:
  cam.location=V(target)+unit(direction)*1.5;cam.rotation_euler=(-V(direction)).to_track_quat('-Z','Y').to_euler()
  cam.data.type='ORTHO';cam.data.ortho_scale=scale
 else:
  cam.location=(0,0,0);cam.rotation_euler=(pi/2,0,0);cam.data.type='PERSP';cam.data.sensor_fit='VERTICAL';cam.data.lens=cam.data.sensor_height/(2*math.tan(radians(32.5)))
 sc.render.resolution_x,sc.render.resolution_y=size;sc.render.filepath=os.path.abspath('tmp/'+name+'.png')
 bpy.ops.render.render(write_still=True)
def draft(parts):
 sc=studio(True)
 for p in parts:
  obj=p.obj;obj.scale=(.001,)*3
  mat=bpy.data.materials.new(p.name);mat.use_nodes=True
  pr=mat.node_tree.nodes.get('Principled BSDF')
  pr.inputs['Base Color'].default_value=(*[(v/255)**2.2 for v in bytes.fromhex(palette[p.mat])],1)
  pr.inputs['Metallic'].default_value=.1 if p.mat in [4,5,8] else .62
  pr.inputs['Roughness'].default_value=.48
  obj.data.materials.append(mat)
 for i,d in enumerate([(-1,0,0),(.74,.45,.23),(-.42,-1,.44),(0,1,0),(0,-1,0)]):
  shoot(sc,'draft'+str(i),d,scale=.50 if i<3 else .19,size=(1000,620) if i<3 else (350,600))
def material(names):
 mat=bpy.data.materials.new('Oxide');mat.use_nodes=True
 tree=mat.node_tree;pr=tree.nodes.get('Principled BSDF')
 link=tree.links.new
 def channel(name,col=False):
  t=tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(os.path.abspath(name),check_existing=True)
  if not col:t.image.colorspace_settings.name='Non-Color'
  return t.outputs[0]
 al=channel(names[0],True)
 nr=tree.nodes.new('ShaderNodeNormalMap');link(channel(names[1]),nr.inputs['Color']);link(nr.outputs[0],pr.inputs['Normal'])
 sep=tree.nodes.new('ShaderNodeSeparateColor');link(channel(names[2]),sep.inputs[0])
 link(sep.outputs[1],pr.inputs['Roughness']);link(sep.outputs[2],pr.inputs['Metallic'])
 ao=tree.nodes.new('ShaderNodeMixRGB');ao.blend_type='MULTIPLY';ao.inputs[0].default_value=.52;link(al,ao.inputs[1]);link(sep.outputs[0],ao.inputs[2]);link(ao.outputs[0],pr.inputs['Base Color'])
 out=tree.nodes.get('Material Output')
 emit=tree.nodes.new('ShaderNodeEmission');link(al,emit.inputs[0])
 def switch(flat):
  link(emit.outputs[0] if flat else pr.outputs[0],out.inputs[0])
  sc=bpy.context.scene;sc.view_settings.view_transform='Standard' if flat else 'AgX';sc.view_settings.look='None' if flat else 'AgX - Medium High Contrast';sc.view_settings.exposure=0 if flat else .2
 return mat,switch
def model(a,mat):
 mesh=bpy.data.meshes.new(a['name'])
 mesh.from_pydata(a['pos']*.001,[],a['tri'])
 mesh.update();uv=mesh.uv_layers.new();c=a['uv'].copy();c[:,:,1]=1-c[:,:,1];uv.data.foreach_set('uv',c.astype('f').ravel())
 mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),dtype=bool))
 mesh.normals_split_custom_set(a['norm'].reshape(-1,3).tolist())
 obj=bpy.data.objects.new(a['name'],mesh);bpy.context.collection.objects.link(obj)
 mesh.materials.append(mat)
 return obj
def maps():return material(['tmp/'+i+'.jpg' for i in ['BaseColor','Normal','ORM']])
def review(full=False):
 sc=studio(not full)
 mat,switch=maps()
 for g in ['view','world']:
  if not full and g=='world':continue
  items=pickle.load(open('tmp/'+g+'.pkl','rb'))
  objects=[model(a,mat) for a in items]
  switch(False)
  for k,d in enumerate([(-1,0,.015),(.89,-.52,.235)]):
   shoot(sc,g+str(k),d,scale=.509 if k==0 else .526,size=(1440,942))
  if g=='view':
   shoot(sc,'detail',(-.51,-1,.59),target=(0,.005,.071),scale=.272,size=(1400,754))
   if not full:
    for i,d in enumerate([(0,1,0),(0,-1,0)]):shoot(sc,'end'+str(i),d,scale=.342,size=(470,820))
  switch(True)
  for k,d in enumerate([(-.88,.42,.22),(1,0,0)]):shoot(sc,g+str(k+2),d,scale=.513,size=(1260,816))
  for obj in objects:bpy.data.objects.remove(obj,do_unlink=True)
