"""Build the boar from the painted turnaround and the original motion rig.
Optional flags after -- include proof, clay, poses, check, page and distance.
"""
import os,sys,bpy
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
sys.path[:0]=[os.path.abspath('.'),os.path.abspath('refs')]
import rig
if 'page' in sys.argv or 'distance' in sys.argv:
    import deliver,gallery
    body,crest,arm=deliver.reopen()
    if 'distance' in sys.argv:gallery.distances(body,crest,arm)
    else:gallery.page(body,crest,arm,proof='proof' in sys.argv)
    sys.exit(0)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=24
bpy.ops.import_scene.gltf(filepath=os.path.abspath('refs/m4-boar.glb'))
arm=next(o for o in sc.objects if o.type=='ARMATURE')
for o in list(sc.objects):
    if o.type=='MESH':bpy.data.objects.remove(o,do_unlink=True)
for m in list(bpy.data.materials):bpy.data.materials.remove(m)
for m in list(bpy.data.meshes):bpy.data.meshes.remove(m)
import sculpture as S, craft, gallery
rig.action(arm,None,1)
S.sculpt()
obs=[craft.build(arm,i) for i in (False,True)]
bpy.context.view_layer.update()
for data in obs:craft.test(data)
if 'clay' in sys.argv:gallery.contact(obs,arm,True)
if 'check' in sys.argv or 'proof' not in sys.argv:
    import motion
    motion.analyze(obs,arm)
    if 'check' in sys.argv:sys.exit(0)
craft.unwrap(obs)
import pigment
paint=pigment.render(obs,2048 if 'proof' not in sys.argv else 1024)
pigment.bind(obs,paint)
gallery.contact(obs,arm,False)
if 'poses' in sys.argv:gallery.gestures(obs,arm)
if 'proof' not in sys.argv:
    import deliver
    deliver.export(obs,arm)
    body,crest,arm=deliver.reopen()
    print('GLB reimport passed')
    gallery.page(body,crest,arm)
    deliver.notes()
