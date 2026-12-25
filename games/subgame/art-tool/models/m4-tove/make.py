"""Run with node blender.mjs make.py to build all three deliverables.
Use face, detail, rest, moves, walk or proof for unlit studies in tmp.
The three paintings (concept.png, portrait.png and concept-v2.png) are source art.
"""
import bpy, sys, os
sys.path[:0]=[os.getcwd(),os.path.abspath('refs')]
import rig,checks,shape,fitting,verify,paint,preview,publish
from layout import layout
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
os.makedirs("out",exist_ok=True)
os.makedirs("tmp",exist_ok=True)
def start(src):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(src))
    arm=next(o for o in bpy.data.objects if o.type=='ARMATURE')
    o=next(o for o in bpy.data.objects if o.type=='MESH')
    rig.action(arm,None,1)
    return arm,o
def make():
    arm,old=start(publish.SOURCE)
    olddata=old.data
    bpy.data.objects.remove(old,do_unlink=True)
    bpy.data.meshes.remove(olddata)
    shape.body()
    obj,uvbox=shape.build(arm,layout)
    for side in 'LR':fitting.fit(obj,arm,layout,side)
    checks.check(obj,layout)
    checks.charts(obj,layout)
    verify.atlas(obj,layout)
    verify.test(obj,arm,layout,True,True)
    checks.motion_quality(obj,arm)
    rig.action(arm,None,1)
    paint.material(obj,paint.bake_atlas(obj,uvbox))
    publish.export(obj,arm)
    rest,frames=verify.record(obj,arm)
    verify.compare(*reload(),rest,frames)
def reload():
    arm,obj=start(publish.DEST)
    assert len(arm.data.bones)==18 and len(obj.data.polygons)<=3500
    assert len(obj.data.uv_layers)==1 and len(obj.data.color_attributes)==0 and not obj.data.shape_keys
    assert max(len(v.groups) for v in obj.data.vertices)<=4
    assert all(abs(sum(g.weight for g in v.groups)-1)<.00001 for v in obj.data.vertices)
    im=next(n.image for n in obj.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    assert tuple(im.size)==(1024,1024)
    assert obj.parent==arm
    assert {a.name for a in bpy.data.actions}=={'idle','talk','wave'}
    return obj,arm
if 'reload' not in args:make()
if any(k in args for k in ['face','rest','moves','detail']):preview.inspect(*reload(),args)
if 'walk' in args or not args:preview.walk(*reload())
if "choices" in args:preview.select_pose(*reload())
if 'proof' in args:preview.page(*reload(),True)
if 'sheet' in args or not args:preview.page(*reload())
if "sheet" in args or not args:publish.notes()
else:publish.validate()
