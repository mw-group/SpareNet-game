"""Build with node blender.mjs make.py. Optional check and proof modes leave out/ intact."""
import os,sys,bpy
sys.path[:0]=[os.getcwd(),os.path.abspath('refs')]
import rig
for folder in ('out','tmp'):os.makedirs(folder,exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=24
bpy.ops.import_scene.gltf(filepath=os.path.abspath('refs/m4-signe.glb'))
arm=next(o for o in sc.objects if o.type=='ARMATURE')
for o in list(sc.objects):
    if o!=arm:bpy.data.objects.remove(o,do_unlink=True)
for b in [bpy.data.meshes,bpy.data.materials]:
    for d in list(b):b.remove(d)
rig.action(arm,None,1)
import sculpt as s
s.body();s.skull()
for sg in (-1,1):s.sleeve(sg)
s.footwear()
import accessories as acc
acc.bow();acc.clothends();acc.spoon()
body=s.model(arm)
import verify
verify.audit(body,arm)
if 'check' not in args:
    import paint,studio,deliver
    proof='proof' in args
    paint.bake_body(body,proof)
    if not proof:
        body,arm=deliver.import_final(deliver.export(body,arm))
    studio.preview(body,arm)
    studio.distance(body,arm)
    studio.page(body,arm,proof)
    if not proof:deliver.notes()
