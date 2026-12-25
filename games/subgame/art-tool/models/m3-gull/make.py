"""From this directory run node blender.mjs make.py
Optional arguments: check, proof, detail, extra, range, audit."""
from pathlib import Path
import os,sys
import bpy
os.chdir(Path(__file__).resolve().parent)
sys.path[:0]=[os.getcwd(),os.path.abspath('refs')]
for directory in ('tmp','out'):
    Path(directory).mkdir(exist_ok=True)
from rig import action,bind
import checks,atelier,sculpt,pigment,studio,deliver,audit

def build(args):
    if 'audit' in args:
        deliver.verify()
        audit.audit(deliver.DEST)
        return
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(deliver.SOURCE))
    arm=next(o for o in sc.objects if o.type=='ARMATURE')
    action(arm,None,1)
    for obj in list(sc.objects):
        if obj.type=='MESH':bpy.data.objects.remove(obj,do_unlink=True)
    for mesh in list(bpy.data.meshes):bpy.data.meshes.remove(mesh)
    for mat in list(bpy.data.materials):bpy.data.materials.remove(mat)

    obj=sculpt.model()
    bind(obj,arm)
    checks.motion_quality(obj,arm)
    atelier.diagnostics(obj)
    uvs=atelier.layout(obj)
    checks.check(obj,sculpt.charts)
    checks.charts(obj,sculpt.charts)
    if 'check' in args:return
    art=pigment.paint(obj,uvs,32 if args else 120)
    atelier.material(obj,art)
    if not args:
        deliver.export(obj,arm)
        audit.audit(deliver.DEST)
        obj,arm=deliver.reimport()
    if 'detail' in args:studio.details(obj,arm)
    else:studio.page(obj,arm,proof=bool(args),extras='extra' in args,far='range' in args)
    if not args:
        tris,jpg,size=deliver.verify()
        Path('out/notes.md').write_text(f"""# The letter gull

{tris:,} triangles in one skinned mesh. Two closed shells before UV splits, the bird and its open satchel. The stitched strap is painted onto the plumage.

One 1024 × 1024 base colour JPEG ({jpg:,} bytes). The GLB is {size:,} bytes. Wingspan is 3.465 m.

All nine action names, durations, bind matrices and sampled keys match the original. Checked all 289 frames. The sheet shows wind-dive at frame 25, dive at frame 8 and hit at frame 7.

**What I’d refine**  
The folded tips look thin from directly behind. The writing turns into short ink marks at game distance, and the ankles stretch when the feet tuck back.

Rebuild with `node blender.mjs make.py`. The wing and satchel paint use the original turnaround in `design.png`.
""",encoding='utf-8')

build(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
