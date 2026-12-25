"""Build Femke from the two paint sources and the original animation rig.
Run with node blender.mjs make.py. The optional -- preview stops before
export and -- verify only checks and renders the finished asset.
"""
import os,sys
sys.path[:0]=[os.getcwd(),os.path.abspath('refs')]
import bpy,rig
for path in ('tmp','out'):os.makedirs(path,exist_ok=True)
if 'verify' in sys.argv:
    import deliver,studio
    deliver.verify()
    obj,arm=deliver.reopen()
    deliver.playback(obj,arm)
    studio.inspect(obj,arm)
    deliver.notes()
    sys.exit(0)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.fps=24
bpy.ops.import_scene.gltf(filepath=os.path.abspath('refs/m3-femke.glb'))
arm=next(o for o in sc.objects if o.type=='ARMATURE')
for ob in list(sc.objects):
    if ob.type=='MESH':
        me=ob.data;bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(me)
rig.action(arm,None,1)
import form as f
import checks
neck=f.neckbase()
f.hat(f.portrait(neck))
f.dress(neck)
f.tackle()
f.extras()
obj=f.mesh()
f.refine(obj)
rig.bind(obj,arm)
f.tailor(obj,arm)
checks.check(obj,f.box)
checks.charts(obj,f.box)
f.crosses(obj,True)
f.audit(obj)
f.gaps(obj)
import paint,studio
paint.bake(obj,f.box)
studio.preview(obj,arm)
studio.full(obj,arm)
d=bpy.context.evaluated_depsgraph_get()
for n,i in [('idle',1),('talk',6),('talk',46),('wave',8)]:
    rig.action(arm,n,i)
    print(n,i)
    f.crosses(obj.evaluated_get(d),True)
checks.motion_quality(obj,arm)
studio.close(obj,arm)
studio.detail(obj,arm)
import deliver
deliver.stress(obj,arm)
if 'preview' not in sys.argv:
    deliver.export(obj,arm)
    obj,arm=deliver.reopen()
    deliver.playback(obj,arm)
    studio.inspect(obj,arm)
    studio.sheet(obj,arm,'proof' in sys.argv)
    if 'proof' not in sys.argv:deliver.notes()
