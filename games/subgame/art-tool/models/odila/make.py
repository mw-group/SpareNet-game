import sys,os,bpy,numpy as np
sys.path[:0]=[os.getcwd(),os.path.abspath('refs')]
os.makedirs("tmp",exist_ok=True)
os.makedirs("out",exist_ok=True)
import rig
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=24
bpy.ops.import_scene.gltf(filepath=os.path.abspath("refs/odila.glb"))
arm=bpy.data.objects['odila']
import sculpt,pigments,checks
rig.action(arm,None,1)
old=bpy.data.objects['body'];m=old.data
bpy.data.objects.remove(old,do_unlink=True)
bpy.data.meshes.remove(m)
for mat in list(bpy.data.materials):bpy.data.materials.remove(mat)
o=sculpt.build(arm)
checks.check(o,sculpt.boxes)
import metrics;metrics.intersect(o,arm,True)
metrics.frame_distance(o)
if "form" in sys.argv:sys.exit(0)
metrics.intersect(o,arm);checks.motion_quality(o,arm)
metrics.strain(o,arm)
pigments.material(o)
import gallery
if 'portrait' in sys.argv:
    gallery.review(o,arm)
    gallery.eyebrow(o,arm)
    gallery.fitting(o,arm)
    gallery.mip(o,arm)
    gallery.test(o,arm)
    sys.exit(0)
import package;package.export(o,arm)
o,arm=package.reimport()
gallery.review(o,arm)
gallery.mip(o,arm)
gallery.test(o,arm)
gallery.distances(o,arm)
gallery.details(o,arm)
import page
page.page(o,arm,pigments.savepic,'proof' in sys.argv)

import validation
shells,charts,gap,coverage=validation.surface()
tri,nbytes,total=package.check()
if 'proof' not in sys.argv:
    with open('out/notes.md','w') as f:
        f.write(f"""# Odila

{tri:,} triangles, {shells} closed shells. The figure is continuous and the spectacles form one separate piece. Height 1.64 m. One mesh and one material, both named `body`.

The embedded 1024 × 1024 base colour JPEG uses {nbytes:,} bytes. The {charts} UV islands cover {coverage:.1%} of the atlas with {gap:.0f} px minimum spacing. The GLB is {total:,} bytes.

All 18 bones, inverse binds and original motion samples match the reference. Idle lasts 4 s, talk 2.75 s and wave 1.25 s.

The round frames still show slight facets in close-up. The gold studs are painted and look narrower from the front.

Rebuild with `node blender.mjs make.py`. The bake uses `concept.png` and `head-study.png`.
""")
