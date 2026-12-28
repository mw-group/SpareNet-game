"""Recreate Nagi and the unlit sheet with node blender.mjs make.py.
Use -- ref for the six reference angles. Working renders go into tmp/.
"""
import bpy,os,sys, math, mathutils
import numpy as np
from mathutils import Vector
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
sys.path.insert(0,root)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.fps=24
bpy.ops.import_scene.gltf(filepath=root+'/refs/rider-nagi.glb',bone_heuristic='BLENDER')
rig=next(o for o in s.objects if o.type=='ARMATURE')
rig.data.pose_position='REST'
for b in rig.data.bones:print(b.name, b.head_local,b.tail_local)
for a in bpy.data.actions:print(a.name,a.frame_range)
print(os.getcwd(),args,rig.matrix_world)
def setup():
 s.render.engine='CYCLES'
 s.cycles.samples=3
 s.cycles.max_bounces=0
 s.cycles.use_denoising=False
 s.render.film_transparent=True
 s.render.image_settings.file_format='PNG'
 s.render.resolution_percentage=100
 s.view_settings.view_transform='Standard'
 c=bpy.data.cameras.new("studio")
 cam=bpy.data.objects.new('studio',c)
 s.collection.objects.link(cam)
 s.camera=cam
 for m in bpy.data.materials:
  if not m.node_tree:continue
  nt=m.node_tree
  col=next((n for n in nt.nodes if n.type in ('TEX_IMAGE','VERTEX_COLOR','ATTRIBUTE')),None)
  print(m.name,col)
  if not col:continue
  em=nt.nodes.new('ShaderNodeEmission')
  nt.links.new(col.outputs[0],em.inputs[0])
  nt.links.new(em.outputs[0],nt.nodes.get('Material Output').inputs[0])
def shot(name,ang=0,elev=2,w=480,h=480,span=2.35,target=(0,0,1.03)):
 cam=s.camera
 cam.data.type='ORTHO'
 cam.data.ortho_scale=span
 a,e=map(math.radians,(ang,elev))
 d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
 distance=7
 if name=='chase':
  cam.data.type='PERSP'
  cam.data.lens=36
  distance=4
 cam.location=Vector(target)+d*distance
 cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
 s.render.resolution_x=w
 s.render.resolution_y=h
 s.render.filepath=root+'/tmp/'+name+'.png'
 bpy.ops.render.render(write_still=True)
if 'ref' in args:
 setup()
 for i,a in enumerate([0,90,180,270,42,135]):
  shot('ref'+str(i),a,1 if i<4 else 17)
else:
 exec(open('build.py').read())
