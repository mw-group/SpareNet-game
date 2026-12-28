import bpy,os,numpy as np
from rig import *
from model import *
from mathutils.bvhtree import BVHTree
from audit import hits
# A fresh Blender import of the shipped binary
assert len(hits(V))==0,'Rest intersection'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps=30
bpy.ops.import_scene.gltf(disable_bone_shape=True,filepath=os.path.abspath('out/sp-mouse.glb'))
assert {o.name for o in bpy.context.scene.objects if o.type=='MESH'}=={'body','team'}
assert {a.name for a in bpy.data.actions}==set(anims)
assert {b.name for b in bpy.data.objects['Snowball'].data.bones}=={names[i] for i in j['skins'][0]['joints']}
for ob in bpy.context.scene.objects:
 if ob.type=='MESH':
  assert ob.data.uv_layers.active is not None
  print('Reloaded',ob.name,len(ob.data.polygons),ob.data.materials[0].name,'influences',max(len(v.groups) for v in ob.data.vertices))
  assert max(len(v.groups) for v in ob.data.vertices)<=4
  assert len(ob.data.color_attributes)==0
print('Reimport passed')
