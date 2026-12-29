import os,sys,bpy,pickle,mathutils,numpy as np
from mathutils import Vector
scene=bpy.context.scene
def add(name,data):
 o=bpy.data.objects.new(name,data);scene.collection.objects.link(o);return o
cam=add('Viewer',bpy.data.cameras.new('view'));scene.camera=cam
def point(o,pos,at):
 o.location=pos;o.rotation_euler=(Vector(at)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
def light(pos,size,power,color):
 L=bpy.data.lights.new('panel','AREA');L.energy=power;L.shape='DISK';L.size=size;L.color=color
 obj=add('soft',L);point(obj,pos,(0,0,0))
def setup():
 for o in list(scene.objects):
  if o.type=='LIGHT':bpy.data.objects.remove(o,do_unlink=True)
 scene.render.engine='CYCLES'
 scene.cycles.samples=5;scene.cycles.use_denoising=True;scene.cycles.max_bounces=2
 scene.render.film_transparent=True;scene.render.image_settings.file_format='PNG'
 scene.render.resolution_percentage=100
 scene.world=bpy.data.worlds.new('studio');scene.world.use_nodes=True
 scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.42,.46,.51,1)
 light((-.5,.45,.8),.8,24,(1,.91,.79));light((.5,0,.44),.52,25,(.73,.83,1))
 light((-.55,-.6,.15),.5,10,(.75,.86,1))
 scene.view_settings.view_transform='AgX'
def render(name,w,h,pos=None,at=(0,.085,.014),width=.83):
 if pos:
  cam.data.type='ORTHO';point(cam,pos,at);cam.data.ortho_scale=width
 else:
  cam.data.type='PERSP';cam.data.sensor_fit='VERTICAL';cam.data.lens=cam.data.sensor_height/(2*np.tan(np.deg2rad(32.5)))
  point(cam,(0,0,0),(0,1,0))
 cam.data.clip_start=.001;cam.data.clip_end=100
 scene.render.resolution_x=w;scene.render.resolution_y=h;scene.render.filepath=os.path.abspath('tmp/'+name+'.png');bpy.ops.render.render(write_still=True)
def mesh(name,v,f,n=None,uv=None):
 m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update()
 m.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
 if n is not None:m.normals_split_custom_set_from_vertices(n)
 if uv is not None:m.uv_layers.new().data.foreach_set('uv',uv[f].flatten().astype('f'))
 return add(name,m)
def clay():
 setup()
 for name,b,a,idx in pickle.load(open('tmp/meshes','rb'))[1]:
  o=mesh(name,a[:,:3]*.001,idx,a[:,3:6])
  mat=bpy.data.materials.new(name);mat.use_nodes=True;bs=mat.node_tree.nodes.get('Principled BSDF')
  bs.inputs[0].default_value=(.156,.19,.139,1) if name in ('gun-housing','gun-forestock') else ((.22,.09,.06,1) if name=='lens' else (.075,.088,.1,1))
  bs.inputs['Metallic'].default_value=.37;bs.inputs['Roughness'].default_value=.48
  o.data.materials.append(mat)
 render('clay',1450,680,(-1,.08,.014))
 render('clay2',1450,680,(.83,-.49,.37))
 render('clay3',1300,700,(-.38,-.85,.36),at=(0,0,.098),width=.4)
