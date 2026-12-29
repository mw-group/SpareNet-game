import bpy, bmesh, numpy as np,os
from mathutils import Vector
from pathlib import Path
from ref import *
def mesh(name,v,faces,uv,orient=True):
 me=bpy.data.meshes.new(name)
 me.from_pydata(np.array(v)*.001,[],faces)
 lay=me.uv_layers.new()
 lay.data.foreach_set('uv',np.array(uv,dtype='f').ravel())
 if orient:
  bm=bmesh.new();bm.from_mesh(me)
  bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
  bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY')
  vol=bm.calc_volume(signed=True)
  name=name.split(".")[0]
  if name in ['gun-CH','lens','gun-objective']:
   target=Vector((0,-1 if name=='lens' else 1,0))
   flip=sum(f.normal.dot(target) for f in bm.faces)<0
  else:
   centers={'gun-optic':(0,0,.15),'gun-action':(0,0,.091),'gun-barrel':(0,0,.091),'gun-compensator':(0,0,.091),'gun-bolt':(0,0,.091),'gun-elevation':(0,.087,0),'gun-windage':(0,.087,.15)}
   if name in centers:
    axis=2 if name=='gun-elevation' else 0 if name=='gun-windage' else 1
    def radial(f):
     r=f.calc_center_median()-Vector(centers[name]);r[axis]=0
     return f.normal.dot(r)*f.calc_area()
    flip=sum(map(radial,bm.faces))<0
   else:flip=vol<0
  if flip:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
  bm.normal_update()
  for f in bm.faces:f.smooth=True
  for e in bm.edges:
   if e.is_manifold:e.smooth=e.calc_face_angle()<.91
  bm.to_mesh(me);bm.free()
 me.update();return me
def object_for(me,material):
 ob=bpy.data.objects.new(me.name,me);bpy.context.collection.objects.link(ob)
 me.materials.append(material);return ob
def material(path,name):
 m=bpy.data.materials.new(name);m.use_nodes=True
 tree=m.node_tree;tree.nodes.clear()
 texture=tree.nodes.new('ShaderNodeTexImage')
 texture.image=bpy.data.images.load(os.path.abspath(path),check_existing=True)
 emit=tree.nodes.new('ShaderNodeEmission');out=tree.nodes.new('ShaderNodeOutputMaterial')
 tree.links.new(texture.outputs[0],emit.inputs[0]);tree.links.new(emit.outputs[0],out.inputs[0])
 tree.nodes.active=texture
 return m
def weapon(parts,mat):
 obs=[]
 for p in parts:
  uv=np.concatenate(p.uv)*[1/4096,-1/4096]+[0,1]
  name='gun-'+p.name if p.name!='lens' else 'lens'
  ob=object_for(mesh(name,p.v,p.f,uv),mat);ob['bone']=p.bone;obs.append(ob)
 return obs
def start():
 global scene,cam
 bpy.ops.wm.read_factory_settings(use_empty=True)
 scene=bpy.context.scene;scene.view_settings.view_transform='Standard'
 scene.render.engine='BLENDER_WORKBENCH'
 sh=scene.display.shading;sh.light='FLAT';sh.color_type='TEXTURE'
 sh.show_backface_culling=True;sh.show_shadows=False;sh.show_cavity=False;sh.show_specular_highlight=False;sh.show_object_outline=False
 scene.display.render_aa='8'
 scene.render.film_transparent=True;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.render.image_settings.compression=15
 data=bpy.data.cameras.new("Survey");cam=bpy.data.objects.new("Survey",data)
 bpy.context.collection.objects.link(cam);scene.camera=cam;data.clip_start=.006;data.clip_end=20
 return scene
def render(name,w,h,eye,target,span=None):
 cam.data.type='ORTHO' if span else 'PERSP'
 if span:cam.data.sensor_fit="AUTO";cam.data.ortho_scale=span
 else:
  cam.data.sensor_fit='VERTICAL';cam.data.angle=np.deg2rad(65)
  cam.data.lens=cam.data.sensor_height/(2*np.tan(np.deg2rad(32.5)))
 cam.location=Vector(eye);cam.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
 scene.render.resolution_x=w;scene.render.resolution_y=h
 scene.render.filepath=os.path.abspath('tmp/'+name+'.png')
 bpy.ops.render.render(write_still=True)
def shots(obs,prefix,full=False):
 for ob in obs:ob.hide_render=False
 render(prefix+'-side',1900,452,(-2,.29,.06),(0,.29,.06),1.298)
 render(prefix+'-right',1870,490,(2,-.25,.39),(0,.29,.06),1.28)
 if full:
  render(prefix+'-hero',2800,980,(2,-.675,.514),(0,.299,.06),1.21)
  render(prefix+'-rear',1440,960,(.46,-.94,.41),(0,.29,.058),.93)
  render(prefix+'-front',1440,960,(-.53,1.68,.42),(0,.29,.053),.93)
  render(prefix+'-ends',500,700,(0,-2,.06),(0,.1,.06),.285)
  render(prefix+'-nose',500,700,(0,2,.06),(0,.1,.06),.285)
 for ob in obs:ob.hide_render=True
def sleeves():
 img=arms.j['bufferViews'][arms.j['images'][0]['bufferView']];a=img.get('byteOffset',0)
 Path('tmp/arms.jpg').write_bytes(arms.b[a:a+img['byteLength']])
 mt=material('tmp/arms.jpg','Issued')
 return [object_for(mesh(n,v,f,uv[f].reshape(-1,2)*[1,-1]+[0,1],False),mt) for n,v,f,uv in geos(arms,bind)]
def preview(obs,armobs,m,name,w=1280):
 from mathutils import Matrix
 for ob in obs:
  k=ob['bone'];T=m[k]@inv[k]@bind[38]
  T[:3,3]*=.001
  ob.matrix_world=Matrix(T);ob.hide_render=False
 for ob,(n,v,f,u) in zip(armobs,geos(arms,m)):
  ob.data.vertices.foreach_set('co',np.array(v*.001,'f').ravel());ob.data.update()
 render(name,w,w*9//16,(0,0,0),(0,1,0))
def shaders(mat,normal,orm):
 tree=mat.node_tree
 tex=tree.nodes.active
 bs=tree.nodes.new('ShaderNodeBsdfPrincipled')
 def link(a,b):tree.links.new(a,b)
 def node(p):
  nod=tree.nodes.new('ShaderNodeTexImage')
  nod.image=bpy.data.images.load(os.path.abspath(p),check_existing=True)
  nod.image.colorspace_settings.name='Non-Color'
  return nod
 norm=node(normal);pack=node(orm)
 sep=tree.nodes.new('ShaderNodeSeparateColor');link(pack.outputs[0],sep.inputs[0])
 link(sep.outputs[1],bs.inputs['Roughness']);link(sep.outputs[2],bs.inputs['Metallic'])
 bump=tree.nodes.new('ShaderNodeNormalMap')
 link(norm.outputs[0],bump.inputs['Color']);link(bump.outputs[0],bs.inputs['Normal'])
 tint=tree.nodes.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=.47
 link(sep.outputs[0],tint.inputs[2]);link(tex.outputs[0],tint.inputs[1])
 link(tint.outputs[0],bs.inputs['Base Color'])
 out=next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL')
 link(bs.outputs[0],out.inputs[0])
 tree.nodes.active=tex
def lighting():
 scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=10
 scene.cycles.max_bounces=2;scene.cycles.use_denoising=True
 scene.render.threads_mode='FIXED';scene.render.threads=7
 scene.render.use_persistent_data=True
 scene.world=bpy.data.worlds.new('Studio')
 scene.world.color=(.43,.48,.56)
 def box(name,loc,color,power,w,h):
  data=bpy.data.lights.new(name,'AREA')
  data.energy=power;data.color=color;data.shape='RECTANGLE';data.size=w;data.size_y=h
  ob=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(ob)
  ob.location=loc;ob.rotation_euler=(Vector((0,.28,0))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
  return ob
 box('North',(-.9,.04,1.45),(.91,.94,1),47,1.6,.74)
 box('East',(.94,.45,.61),(1,.89,.77),42,1.85,.85)
 box('Floor',(-.1,.25,-1.05),(.7,.77,1),9,1.5,.34)
 box('Edge',(.16,1.32,1.1),(1,.74,.49),34,.9,.37)
def uniform(obs):
 for k,name in [(1,'arms-normal'),(2,'arms-orm')]:
  img=arms.j['bufferViews'][arms.j['images'][k]['bufferView']];i=img.get('byteOffset',0)
  Path('tmp/'+name+'.jpg').write_bytes(arms.b[i:i+img['byteLength']])
 shaders(obs[0].data.materials[0],'tmp/arms-normal.jpg','tmp/arms-orm.jpg')
 for ob in obs:ob.data.polygons.foreach_set('use_smooth',np.ones(len(ob.data.polygons),bool))
