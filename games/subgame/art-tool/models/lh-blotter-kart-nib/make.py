"""Run 'node blender.mjs make.py' to rebuild the GLB, notes and display sheet.
Optional stages after -- are ref (source views), grey (clay), uv (packing),
ao (bake), view (paint review) and motion (skin review). All intermediate
files are disposable and live in tmp/. No source mesh triangles are retained.
"""
import os, sys, bpy, math, numpy as np
from mathutils import Vector
root=os.path.dirname(os.path.realpath(__file__))
os.chdir(root)
os.makedirs("tmp",exist_ok=True);os.makedirs("out",exist_ok=True)
sys.path.insert(0,root)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=24
bpy.ops.import_scene.gltf(filepath=os.path.abspath('refs/kart-nib.glb'))
rig=next(ob for ob in sc.objects if ob.type=='ARMATURE')
orig=next(ob for ob in sc.objects if ob.type=='MESH')
def cam():
 c=bpy.data.objects.new('view',bpy.data.cameras.new('cam'))
 sc.collection.objects.link(c)
 sc.camera=c
 c.data.type='ORTHO'
 sc.render.engine='BLENDER_WORKBENCH'
 sc.display.shading.light='FLAT'
 sc.display.shading.color_type='VERTEX'
 sc.display.render_aa='8'
 sc.view_settings.view_transform='Standard'
 sc.render.resolution_percentage=100
 sc.render.film_transparent=True
 return c
def shot(c,ang,el,scale,w,h,ctr=(0,.02,.86),file='tmp/view.png'):
 a,b=map(math.radians,(ang,el))
 d=Vector((math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b)))
 c.location=Vector(ctr)+d*(scale if c.data.type=="PERSP" else 5)
 c.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
 c.data.ortho_scale=scale
 sc.render.resolution_x=w; sc.render.resolution_y=h
 sc.render.filepath=os.path.abspath(file)
 bpy.ops.render.render(write_still=True)
 return file
if 'ref' in args:
 print(args,rig,rig.matrix_world,orig,orig.matrix_world)
 for b in rig.data.bones: print(b.name,b.head_local[:],b.tail_local[:])
 print([(a.name,a.frame_range[:]) for a in bpy.data.actions],[(t.name,t.mute) for t in rig.animation_data.nla_tracks])
 print(orig.data.color_attributes[:],orig.data.materials[:])
 rig.data.pose_position='REST'
 c=cam()
 for i,(a,e) in enumerate([(0,3),(90,2),(180,3),(-90,2),(-35,19),(142,25),(0,90),(0,-90)]):
  shot(c,a,e,2.02,550,550,file='tmp/ref%d.png'%i)
else:
 import model
 model.build(rig,orig,args,cam,shot)
