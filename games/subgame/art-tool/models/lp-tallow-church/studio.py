from mathutils import Vector
from math import *
from pathlib import Path
import bpy
# Render the exported scene again in Blender, with a direct image to emission connection.
from shots import shots
def render_pair(name):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(Path('out/p-'+name+'.glb').absolute()))
 sc=bpy.context.scene
 points=[ob.matrix_world @ v.co for ob in sc.objects if ob.type=='MESH' for v in ob.data.vertices]
 for mat in bpy.data.materials:
  tree=mat.node_tree
  tex=next(node for node in tree.nodes if node.type=='TEX_IMAGE')
  e=tree.nodes.new('ShaderNodeEmission')
  out=next(node for node in tree.nodes if node.type=='OUTPUT_MATERIAL')
  tree.links.new(tex.outputs[0],e.inputs['Color'])
  tree.links.new(e.outputs[0],out.inputs['Surface'])
  mat.cycles.emission_sampling='NONE'
 cam=bpy.data.cameras.new('inspection')
 camera=bpy.data.objects.new('inspection',cam)
 sc.collection.objects.link(camera)
 sc.camera=camera;cam.type='ORTHO'
 sc.render.engine='CYCLES';sc.cycles.device='CPU'
 sc.cycles.samples=3;sc.cycles.use_denoising=False;sc.cycles.max_bounces=0
 sc.render.film_transparent=True
 sc.view_settings.view_transform='Standard'
 sc.render.resolution_percentage=100
 sc.render.image_settings.file_format='PNG'
 sc.render.image_settings.color_mode='RGBA'
 sc.render.resolution_x=1180;sc.render.resolution_y=960
 for j,(a,e) in enumerate(shots[name]):
  a=radians(a);e=radians(e)
  direction=Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))
  r=(-direction).to_track_quat('-Z','Y')
  camera.rotation_euler=r.to_euler()
  p=[r.inverted()@v for v in points]
  left=Vector(map(min,zip(*p)));right=Vector(map(max,zip(*p)))
  camera.location=r@((left+right)*.5)+direction*8
  size=right-left
  cam.ortho_scale=max(size.x,size.y*1180/960)*1.04
  sc.render.filepath=str(Path('tmp/%s-%d.png'%(name,j)).absolute())
  bpy.ops.render.render(write_still=True)
def distances():
 # Gameplay checks use the same emission pass with a 65 degree perspective lens.
 sc=bpy.context.scene
 camera=sc.camera;cam=camera.data
 name=Path(sc.render.filepath).name.split('-')[0]
 focus={'stone':(0,-.12,.726),'pew':(-.38,.18,.72),'altar':(.16,-.685,.68),'tomb':(.05,-.026,1.024),'great':(0,-.58,1.65),'candle':(0,-.32,.758),'candles':(.69,-.75,.20),'bell':(0,-.52,2.252)}
 cam.type='PERSP';cam.lens=28;cam.clip_start=.007
 for i,distance in enumerate([.4,20.0]):
  a,e=map(radians,shots[name][0])
  if i==0 and name=='tomb':e=1.12
  source=Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))
  center=Vector(focus[name])
  if i:
   p=[ob.matrix_world@v.co for ob in sc.objects if ob.type=='MESH' for v in ob.data.vertices]
   center=(Vector(map(min,zip(*p)))+Vector(map(max,zip(*p))))*.5
  camera.location=center+source*distance
  camera.rotation_euler=(-source).to_track_quat('-Z','Y').to_euler()
  sc.render.resolution_x=1280 if i else 480
  sc.render.resolution_y=720 if i else 344
  sc.render.filepath=str(Path('tmp/check-%s-%d.png'%(name,i)).absolute())
  bpy.ops.render.render(write_still=True)
