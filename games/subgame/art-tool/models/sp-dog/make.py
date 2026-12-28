"""Build with python3 make.py. Blender itself is launched only by the job wrapper."""
import os,sys
from pathlib import Path
base=Path(__file__).resolve().parent
os.chdir(base)
sys.path.insert(0,str(base))
(base/'out').mkdir(exist_ok=True)
(base/'tmp').mkdir(exist_ok=True)
try:
    import bpy
except ModuleNotFoundError:
    from subprocess import run
    run(['node','blender.mjs','make.py','--','scan','depth','relax'],check=True)
    from report import summary
    summary()
    from layout import sheet
    sheet()
    raise SystemExit(0)
# A bare Blender job and the outer sheet build use identical settings.
if not any(flag in sys.argv for flag in ['raw','cache','proof','scanonly','scan']):
    sys.argv.extend(['scan','depth','relax'])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps=30
bpy.ops.import_scene.gltf(filepath=str(base/'refs/sp-moves.glb'))
rig=next(ob for ob in bpy.context.scene.objects if ob.type=='ARMATURE')
for ob in list(bpy.context.scene.objects):
    if ob.type=='MESH': bpy.data.objects.remove(ob,do_unlink=True)
from skin import Surface
import json
if "cache" in sys.argv: cached=json.load(open("tmp/groups.json"))
m=Surface()
if "cache" in sys.argv:
    m.weights=cached
    json.dump(m.weights,open("tmp/groups.json","w"))
elif "raw" not in sys.argv:
    from fit import fit
    fit(m)
    import json
    json.dump(m.weights,open("tmp/groups.json","w"))
if 'scan' in sys.argv:
    from checks import scan
    scan(m)
    for _ in range(2 if "relax" in sys.argv else 0):
        from depth import penetration
        from relax import relax
        penetration(m)
        relax(m)
        json.dump(m.weights,open("tmp/groups.json","w"))
        scan(m)
if "depth" in sys.argv:
    from depth import penetration
    penetration(m,step=1)
if 'scanonly' in sys.argv or 'raw' in sys.argv:
    pass
else:
    import numpy as np
    from paint import paint
    from atlas import bake
    scene=bpy.context.scene
    scene.view_settings.view_transform='Standard'
    scene.view_settings.look='None'
    scene.render.image_settings.file_format='JPEG'
    scene.render.image_settings.quality=99
    jpg=str(base/'tmp/biscuit.jpg')
    pixels=bake(m,paint,1 if 'proof' in sys.argv else 2)/255.
    img=bpy.data.images.new('Biscuit',width=1024,height=1024,alpha=False)
    img.colorspace_settings.name='sRGB'
    rgba=np.ones((1024,1024,4),'f');rgba[:,:,:3]=pixels
    img.pixels.foreach_set(rgba.ravel())
    img.update()
    img.save_render(jpg,scene=scene)
    img=bpy.data.images.load(jpg)
    m.build_objects(bpy,rig,img)
    m.write('out/sp-dog.glb',jpg)
    print('Wrote dog',len(m.tris),len(m.weights))
    from studio import render
    render(base)
