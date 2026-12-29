from shared import *
import bpy
from mathutils import Vector, Matrix
from form import *
path=lambda s:os.path.abspath(s)
def savepix(file,rgb):
 h,w=rgb.shape[:2]
 img=bpy.data.images.new('Film',width=w,height=h,alpha=False,float_buffer=False)
 a=np.ones((h,w,4),np.float32);a[:,:,:3]=np.clip(rgb[::-1,:,:3]/255,0,1)
 img.pixels.foreach_set(a.ravel());img.update()
 img.filepath_raw=path(file);img.file_format='JPEG' if file.endswith('jpg') else 'PNG'
 if file.endswith('jpg'):
  scene=bpy.context.scene
  scene.render.image_settings.file_format='JPEG'
  scene.render.image_settings.quality=95
  scene.view_settings.view_transform="Standard"
  scene.render.image_settings.color_mode="RGB"
  img.save_render(path(file),scene=scene)
  scene.render.image_settings.file_format='PNG'
 else:img.save()
 bpy.data.images.remove(img)
def pixels(file):
 im=bpy.data.images.load(path(file),check_existing=False)
 buf=np.zeros((im.size[1],im.size[0],4),np.float32)
 im.pixels.foreach_get(buf.ravel());bpy.data.images.remove(im)
 return buf[::-1]*255
def material(file):
 m=bpy.data.materials.new('Blue phosphate')
 m.use_nodes=True
 t=m.node_tree;t.nodes.clear()
 tex=t.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(path(file))
 node=t.nodes.new('ShaderNodeEmission');t.links.new(tex.outputs[0],node.inputs[0])
 t.links.new(node.outputs[0],t.nodes.new('ShaderNodeOutputMaterial').inputs[0])
 return m
scene=bpy.context.scene
def setup(hi,lo,texture):
 global camera,armsobjs,surfaces
 surfaces=[]
 riglight()
 scene.render.engine='CYCLES';scene.cycles.samples=3;scene.cycles.use_denoising=False
 scene.cycles.device='CPU';scene.cycles.max_bounces=0;scene.render.threads_mode='FIXED';scene.render.threads=4
 scene.render.film_transparent=True
 scene.render.resolution_percentage=100
 scene.view_settings.view_transform='Standard'
 scene.render.image_settings.color_mode='RGBA'
 scene.render.filter_size=.85
 if texture is not None:savepix('tmp/coating.jpg',texture)
 scene.render.image_settings.color_mode='RGBA'
 mat=material('tmp/coating.jpg');lit=surface(['coating','normal','orm'])
 for m in hi+lo:
  ob=m.obj;ob.data.materials.append(mat);ob.hide_render=True;surfaces.append((ob,mat,lit))
  ob.data.vertices.foreach_set('co',(handspace(m.verts)/1000).astype(np.float32).ravel())
  ob.data.update()
  ob.data.normals_split_custom_set((m.normal.reshape(-1,3)*[1,-1,-1]).tolist())
 bpy.ops.object.camera_add();camera=scene.camera=bpy.context.object
 camera.data.clip_start=.006;camera.data.clip_end=20
 camera.data.sensor_fit='HORIZONTAL'
 open('tmp/kit.jpg','wb').write(armtex(0))
 armsobjs=[]
 for i in (1,2):open('tmp/kit'+str(i)+'.jpg','wb').write(armtex(i))
 arm_mat=material('tmp/kit.jpg')
 arm_lit=surface(['kit','kit1','kit2'])
 for mesh in arms['meshes']:
  a=mesh['primitives'][0]
  d={k:readarms(v) for k,v in a['attributes'].items()}
  p=d['POSITION']@root*1000
  f=readarms(a['indices']).astype(int).reshape(-1,3)
  me=bpy.data.meshes.new(mesh['name'])
  me.from_pydata(p/1000,[],f)
  uv=me.uv_layers.new()
  uv.data.foreach_set('uv',(d['TEXCOORD_0'][f.ravel()]*[1,-1]+[0,1]).astype(np.float32).ravel())
  o=bpy.data.objects.new(mesh['name'],me);bpy.context.collection.objects.link(o)
  me.materials.append(arm_mat);o.hide_render=True;surfaces.append((o,arm_mat,arm_lit))
  me.polygons.foreach_set("use_smooth",np.ones(len(me.polygons),bool))
  armsobjs.append((o,p,d['JOINTS_0'].astype(int),d['WEIGHTS_0'],d['NORMAL']@root))
 lighting(False)
def stage(which,pose=None):
 for ob in scene.objects:
  if ob.type=='MESH':ob.hide_render=True
 for m in which:
  m.obj.hide_render=False
  a=np.eye(4) if pose is None else pose[m.bone].copy()
  a[:3,3]*=.001
  m.obj.matrix_world=Matrix(a.tolist())
 if pose is not None:
  skin=np.array([pose[k]@inv(rest[k]) for k in names])
  for ob,p,j,w,n in armsobjs:
   T=np.sum(skin[j]*w[:,:,None,None],axis=1)
   v=np.einsum('ijk,ik->ij',T[:,:3,:3],p)+T[:,:3,3]
   ob.data.vertices.foreach_set('co',(v*.001).astype(np.float32).ravel());ob.data.update()
   if scene.cycles.max_bounces>0:
    sn=np.einsum('ijk,ik->ij',T[:,:3,:3],n)
    sn=sn/np.maximum(1.e-10,np.linalg.norm(sn,axis=1,keepdims=True))
    ob.data.normals_split_custom_set_from_vertices(sn.tolist())
   ob.hide_render=False
def render(w,h,eye=None,tar=(0,.048,.015),size=.216):
 if eye is not None:
  camera.data.type='ORTHO';camera.data.ortho_scale=size
  camera.location=Vector(tar)+Vector(eye)
  camera.rotation_euler=(-Vector(eye)).to_track_quat('-Z','Y').to_euler()
 else:
  camera.data.type='PERSP';camera.data.angle=2*math.atan(math.tan(radians(32.5))*w/h)
  camera.location=(0,0,0);camera.rotation_euler=(pi/2,0,0)
 scene.render.resolution_x=w;scene.render.resolution_y=h
 scene.render.filepath=path('tmp/raw.png')
 bpy.ops.render.render(write_still=True)
 return pixels('tmp/raw.png')
def over(a,b=(207,205,194)):
 return a[:,:,:3]*(a[:,:,3:]/255)+np.asarray(b)*(1-a[:,:,3:]/255)
def check(which,name):
 stage(which)
 rows=[np.hstack([over(render(750,524,d,size=.222)) for d in ds]) for ds in [[(-1,0,0),(1,-.28,.27)],[(-.52,-1,.41),(.85,.84,.12)]]]
 rows.append(np.hstack([over(render(375,475,d,size=.128)) for d in [(0,-1,0),(0,1,0),(-.08,-1,.24),(.1,1,-.45)]]))
 savepix('tmp/'+name+'.png',np.vstack(rows))
def checkhands(parts,pose):
 stage(parts,pose)
 G=pose['gun']
 grid=[]
 for eyes in [[(-1,.1,.19),(1,.04,.15)],[(0,1,-.1),(-.65,-.9,.5)]]:
  grid.append(np.hstack([over(render(760,510,rot(G)@e,point(G,[0,23,-2])/1000,.282)) for e in eyes]))
 savepix('tmp/testhands.png',np.vstack(grid))
def shots(parts,poses,name='test'):
 pic=[]
 for P in poses:
  stage(parts,P)
  pic.append(over(render(800,450),[151,147,140]))
 savepix('tmp/'+name+'.png',np.vstack([np.hstack(pic[i:i+2]) for i in range(0,len(pic),2)]))

def surface(files):
 m=bpy.data.materials.new('Field finish');m.use_nodes=True
 tree=m.node_tree;tree.nodes.clear()
 new=tree.nodes.new;link=tree.links.new
 nodes=[]
 for i,file in enumerate(files):
  tex=new('ShaderNodeTexImage');tex.image=bpy.data.images.load(path('tmp/'+file+'.jpg'))
  if i:tex.image.colorspace_settings.name='Non-Color'
  nodes.append(tex.outputs[0])
 p=new('ShaderNodeBsdfPrincipled')
 sep=new('ShaderNodeSeparateColor')
 link(nodes[2],sep.inputs[0])
 mul=new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=.55
 link(sep.outputs[0],mul.inputs[2]);link(nodes[0],mul.inputs[1])
 link(mul.outputs[0],p.inputs['Base Color'])
 link(sep.outputs[1],p.inputs['Roughness']);link(sep.outputs[2],p.inputs['Metallic'])
 n=new('ShaderNodeNormalMap');link(nodes[1],n.inputs['Color']);link(n.outputs[0],p.inputs['Normal'])
 link(p.outputs[0],new('ShaderNodeOutputMaterial').inputs[0])
 return m
def lighting(on):
 for ob,flat,real in surfaces:
  ob.data.materials[0]=real if on else flat
 for lamp in lamps:lamp.hide_render=not on
 scene.cycles.samples=11 if on else 4
 scene.cycles.max_bounces=1 if on else 0
 scene.cycles.use_denoising=on
 scene.cycles.denoising_input_passes="RGB_ALBEDO_NORMAL"
 scene.cycles.use_adaptive_sampling=False
def area(loc,w,h,power,color):
 data=bpy.data.lights.new('Strip','AREA')
 data.shape='RECTANGLE';data.size=w;data.size_y=h;data.energy=power;data.color=color
 ob=bpy.data.objects.new('Strip',data)
 scene.collection.objects.link(ob);ob.location=loc
 ob.rotation_euler=(Vector((0,.11,0))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
 lamps.append(ob)
def riglight():
 global lamps
 lamps=[]
 scene.world=bpy.data.worlds.new('Sky')
 scene.world.color=(.54,.58,.63)
 area((-.38,.17,.36),.58,.29,4.6,(1.,.879,.739))
 area((.34,-.17,.26),.43,.18,3.65,(.76,.86,1))
 area((.12,.52,.17),.28,.35,2.43,(1,.80,.61))
 area((-.03,-.37,-.13),.24,.14,1.35,(.77,.88,1.))
