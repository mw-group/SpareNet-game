"""Rebuild from the two local paintings and the reference rig.
Run with node blender.mjs make.py from the Orlo directory.
"""
import bpy, os, sys

base = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [base, base + '/refs']
import rig, checks
import form, paint, gallery, deliver, test

os.makedirs('tmp', exist_ok=True)
os.makedirs('out', exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps = 24
bpy.ops.import_scene.gltf(filepath=base + '/refs/m2-orlo.glb')
arm = bpy.data.objects['m2-orlo']
bpy.data.objects.remove(bpy.data.objects['body'], do_unlink=True)
rig.action(arm, None, 1)

neck = form.head()
form.body(neck)
form.lamp()
obj = form.sculpt(arm)
test.contacts(obj, form.boxes, arm, full=True)
test.stretch(obj, arm, form.boxes)
test.edges_and_folds(obj, form.boxes)
if 'mesh' in sys.argv:
    checks.motion_quality(obj, arm)
    test.triangles(obj)
    raise SystemExit(0)
paint.material(obj, form.boxes)
checks.check(obj, form.boxes)
test.margins(obj)
test.triangles(obj)
checks.motion_quality(obj, arm)

# All presentation views use the actual embedded JPEG and reimported skin.
obj, arm = deliver.export(obj, arm)
cam = gallery.setup(obj)
gallery.lineup(cam, arm)
plain = gallery.off_axis(obj)
obj.hide_render=True;plain.hide_render=False
gallery.proof(cam, arm)
gallery.portrait_detail(cam, arm)
obj.hide_render=False;plain.hide_render=True
gallery.details(cam,arm)
gallery.distances(cam, obj, plain, arm)
gallery.page(cam, obj, plain, arm)
deliver.notes()
