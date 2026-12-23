"""Rebuild the rigged thornling, verify it, and render the presentation sheet.

Run with node blender.mjs make.py
Optional inspection passes: audit, turn, head, roots, poses, choices, distance, night, proof.
"""
import os,sys,bpy
sys.path.insert(0,os.path.abspath('refs'))
sys.path.insert(0,os.path.abspath('.'))
import rig,checks,deliver
args=set(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
for folder in ('out','tmp'):os.makedirs(folder,exist_ok=True)

# Keep the authoring armature and action slots. Discard all old mesh data.
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps=24
bpy.ops.import_scene.gltf(filepath=os.path.abspath(deliver.original))
arm=bpy.data.objects['thornling']
rig.action(arm,None,1)
bpy.data.objects.remove(bpy.data.objects['seed'],do_unlink=True)
for collection in (bpy.data.materials,bpy.data.meshes):
    for block in list(collection):collection.remove(block)

import sprig,surface,skin
skin.fit(arm)
obj=surface.build()
rig.bind(obj,arm)
coverage=surface.audit(obj,'verbose' in args)
islands,gap=surface.clear(obj)
checks.check(obj,sprig.boxes)
if 'verbose' in args:surface.pinches(obj)
if not args or 'motion' in args or 'audit' in args or 'export' in args:
    checks.motion_quality(obj,arm)
    assert surface.collisions(obj,arm)==0

if 'audit' not in args:
    import paint,look
    paint.material(obj,paint.bake(obj,'fast' in args))
    production=not args or bool(args & {'export','sheet','proof'})
    if production:
        deliver.export(obj,arm)
        obj,arm=deliver.reopen()
    if 'turn' in args:look.review(obj,arm)
    if 'roots' in args:look.boots(obj,arm)
    if 'head' in args:look.head(obj,arm)
    if 'poses' in args:look.poses(obj,arm)
    if 'choices' in args:look.choices(obj,arm)
    if 'night' in args:look.mask(obj,arm)
    if 'distance' in args or not args:look.distance(obj,arm)
    if not args or args & {'proof','sheet'}:
        look.sheet(obj,arm,'proof' in args)
    if production:
        deliver.verify()
        deliver.notes(islands,gap,coverage)
