"""Rebuild Hanne with node blender.mjs make.py.
The only painted inputs are concept.png and face.png. The stylised turnaround
and the portrait studies were made with the prompts in concept-prompt.txt.
The new hairstyle and ears follow turnaround.png (turnaround-prompt.txt).
Append -- proof to render a quick sheet in tmp/ plus camera tests at
1.7 metres with 1024 and 512 px textures and views at 2, 6 and 20 metres.
"""
import bpy,sys,os,numpy as np
sys.path[:0]=[os.getcwd(),os.path.abspath('refs')]
import rig
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=24
bpy.ops.import_scene.gltf(filepath=os.path.abspath('refs/hanne.glb'))
arm=bpy.data.objects['hanne']
old=bpy.data.objects['body']
bpy.data.objects.remove(old,do_unlink=True)
for m in list(bpy.data.meshes):bpy.data.meshes.remove(m)
for m in list(bpy.data.materials):bpy.data.materials.remove(m)
rig.action(arm,None,1)
import sculpt, checks
body=sculpt.mesh(arm)
checks.check(body,sculpt.boxes)
checks.charts(body,sculpt.boxes)
checks.motion_quality(body,arm)
import quality
quality.quality(body,arm,True)
import paint,display
paint.material(body)
import package
package.export(body,arm)
body,arm=package.reopen()
display.page(body,arm,paint.savepic,proof='proof' in sys.argv)
package.report()
