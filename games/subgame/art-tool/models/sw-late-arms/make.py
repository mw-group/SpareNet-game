"""Rebuild: node blender.mjs make.py
Then python3 sheet.py to pose the supplied character and render the final GLBs.
"""
import bpy,sys,os,math
from pathlib import Path
import numpy as np
from mathutils import Vector,Matrix
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
sys.path.insert(0,str(ROOT))
import workshop,validate
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.view_settings.view_transform='Standard'
scene.render.image_settings.file_format='JPEG'
scene.render.image_settings.quality=96
scene.render.image_settings.color_mode='RGB'
tmp=ROOT/'tmp'
tmp.mkdir(exist_ok=True)
(ROOT/'out').mkdir(exist_ok=True)
def texture(name,arr):
 # Blender non-float buffers store sRGB
 file=str(tmp/(name+'.jpg'))
 im=bpy.data.images.new(name,512,512,alpha=False,float_buffer=False)
 a=np.ones((512,512,4),dtype='f')
 a[:,:,:3]=arr.astype('f')/255
 im.pixels.foreach_set(a.ravel());im.update()
 im.save_render(filepath=file,scene=scene)
 bpy.data.images.remove(im)
 im=bpy.data.images.load(file)
 mat=bpy.data.materials.new('Washi_'+name)
 mat.use_nodes=True;mat.use_backface_culling=True
 tree=mat.node_tree
 tex=tree.nodes.new('ShaderNodeTexImage');tex.image=im
 shader=tree.nodes.get('Principled BSDF')
 shader.inputs['Roughness'].default_value=1
 tree.links.new(tex.outputs[0],shader.inputs['Base Color'])
 return mat,tex
def obj(m,mat):
 data=bpy.data.meshes.new(m.name)
 data.from_pydata([(x,-z,y) for x,y,z in m.v],[],[q for q,uv in m.faces])
 data.update()
 data.uv_layers.new()
 data.uv_layers.active.data.foreach_set('uv',np.array([uv for q,uv in m.faces],'f').ravel())
 data.materials.append(mat)
 assert not data.validate(verbose=True)
 ob=bpy.data.objects.new(m.name,data)
 scene.collection.objects.link(ob)
 return ob
concept=bpy.data.images.load(str(ROOT/'concept.png'))
a=np.empty(np.prod(concept.size)*4,'f')
concept.pixels.foreach_get(a)
src=(a.reshape(1024,1536,4)[::-1,:,:3]@np.array([.299,.587,.114],'f'))*255
print('Concept',src.min(),src.max(),src.mean())
groups={}
for i,key in enumerate(workshop.models):
 ms,atlas=workshop.build(key,src)
 assert sum(len(m.faces) for m in ms)<=workshop.limits[i]
 v=[];f=[]
 for m in ms:
  f.extend(np.array([q for q,u in m.faces])+len(v));v.extend(m.v)
 assert not len(validate.crossings(np.array(v),np.array(f))[0])
 mat,tex=texture(key,atlas.data)
 bpy.ops.object.select_all(action='DESELECT')
 obs=[obj(m,mat) for m in ms]
 groups[key]=obs
 for ob in obs:ob.select_set(True)
 bpy.context.view_layer.objects.active=obs[0]
 bpy.ops.export_scene.gltf(filepath=str(ROOT/'out'/('sw-'+key+'.glb')),export_format='GLB',export_image_format='AUTO',export_yup=True,use_selection=True,export_animations=False,export_texcoords=True,export_normals=True,export_cameras=False,export_lights=False)
 # render with a direct emission connection, after saving the game's Base Color
 tree=mat.node_tree
 emit=tree.nodes.new('ShaderNodeEmission')
 tree.links.new(tex.outputs[0],emit.inputs[0])
 tree.links.new(emit.outputs[0],tree.nodes['Material Output'].inputs['Surface'])
 for ob in obs:ob.hide_render=True
# One large contact print of all rotations on a middle grey ground
scene.world=bpy.data.worlds.new('Grey')
scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.226,.215,.198,1)
camera=bpy.data.cameras.new('Contact')
camera.type='ORTHO';camera.ortho_scale=7.05
cam=bpy.data.objects.new('Print',camera)
scene.collection.objects.link(cam)
cam.location=(0,-8,0);cam.rotation_euler=(math.pi/2,0,0)
scene.camera=cam
def rot(a,k):return Matrix.Rotation(math.radians(a),4,k)
for col,key in enumerate(groups):
 obs=groups[key]
 for row,(angle,tilt) in enumerate([(0,9),(45,11),(90,0),(135,-12),(180,8),(240,36),(315,-36)]):
  phi=0 if key in ('pushboard','quilt') else 90
  if key=='pushboard' and row in [0,4]:tilt=48 if row==0 else -48
  mat=rot(tilt,'X')@rot(phi+angle,'Z')
  pts=np.array([mat@v.co for ob in obs for v in ob.data.vertices])
  s=.917/max(np.ptp(pts,axis=0)[[0,2]])
  c=.5*(pts.max(0)+pts.min(0))
  offset=Vector((col-2.5,0,3-row))-Vector(c)*s
  for ob in obs:
   cop=bpy.data.objects.new('Check',ob.data)
   scene.collection.objects.link(cop)
   cop.matrix_world=Matrix.Translation(offset)@Matrix.Scale(s,4)@mat
scene.render.engine='CYCLES';scene.cycles.device='CPU'
scene.cycles.samples=3;scene.cycles.use_denoising=False
scene.cycles.max_bounces=0
scene.render.resolution_percentage=100
scene.render.resolution_x=2040;scene.render.resolution_y=2380
scene.render.image_settings.file_format='PNG';scene.render.filepath=str(tmp/'turn.png')
bpy.ops.render.render(write_still=True)
