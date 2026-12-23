import bpy,os,sys
import numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.getcwd())
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=24
bpy.ops.import_scene.gltf(filepath=os.path.abspath('refs/hero.glb'))
arm=next(o for o in sc.objects if o.type=='ARMATURE')
for o in sc.objects:print(o.name,o.type,o.matrix_world)
for bone in arm.data.bones:print(bone.name,*[tuple(round(v,4) for v in a) for a in (bone.head_local,bone.tail_local)])
print([(a.name,tuple(a.frame_range)) for a in bpy.data.actions])
for o in [bpy.data.objects['body'],bpy.data.objects['opener']]:
 for group in o.vertex_groups:
  p=np.array([v.co[:] for v in o.data.vertices if any(i.group==group.index and i.weight>.5 for i in v.groups)])
  if len(p):print(o.name,group.name,len(p),p.min(0),p.max(0))
