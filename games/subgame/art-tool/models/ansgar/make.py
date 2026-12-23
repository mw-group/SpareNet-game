"""Rebuild Ansgar. Use node blender.mjs make.py from the project directory.
Optional flags after -- include test (geometry), head (portrait checks),
study (distance checks), proof (draft sheet) and layout (rerender existing GLB).
"""
import bpy,os,sys
sys.path[:0]=[os.getcwd(), os.path.abspath('refs')]
from rig import action
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=24
bpy.ops.import_scene.gltf(filepath=os.path.abspath('refs/ansgar.glb'))
arm=bpy.data.objects["ansgar"]
action(arm,None,1)
if "layout" in sys.argv:
    import view,deliver,layout
    o,arm=deliver.reopen()
    layout.page(o,arm,view.savepic,"proof" in sys.argv)
    sys.exit(0)
old=bpy.data.objects["body"]
me=old.data
bpy.data.objects.remove(old,do_unlink=True)
bpy.data.meshes.remove(me)
for mat in list(bpy.data.materials):bpy.data.materials.remove(mat)
import loft,head,paint,view,checks
from math import pi,sin,cos
jaw=head.sculpt()
neck=[loft.vtx((92*sin(i*pi/8),-22-82*cos(i*pi/8),1260),loft.mixw('head','neck',.38)) for i in range(16)]
head.chin(jaw,neck)
import suit,verify
suit.shirt(neck)
loft.finish()
loft.even_edges()
loft.diffuse()
o,coords=loft.build(arm)
checks.check(o,loft.charts)
verify.atlas(o)
verify.angles(o)
verify.inspect(o,True)
verify.poses(o,arm)

if "test" in sys.argv:sys.exit(0)
p=paint.bake(o,coords,2)
view.texture(o,p,92)
if "head" in sys.argv:
    view.preview(o,arm,True)
    sys.exit(0)
if "study" in sys.argv:
    view.preview(o,arm,False,True)
    sys.exit(0)
import deliver
deliver.export(o,arm)
o,arm=deliver.reopen()
view.preview(o,arm,False,True)
import layout
o,arm=deliver.reopen()
layout.page(o,arm,view.savepic,"proof" in sys.argv)

if "proof" not in sys.argv:
    deliver.notes()
