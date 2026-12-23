"""Rebuild Maren in Blender from the authored sections, paintings and original rig.
Optional modes after -- are shape, review (distances and portraits), and proof.
"""
import bpy,sys,os
here=os.path.dirname(os.path.abspath(__file__))
os.chdir(here)
for path in ('tmp','out'):os.makedirs(path,exist_ok=True)
sys.path[:0]=[here,here+'/refs']
import rig,checks
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def startup(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
    arm=next(o for o in sc.objects if o.type=='ARMATURE')
    rig.action(arm,None,1)
    return arm,next(o for o in sc.objects if o.type=='MESH')
arm,old=startup('refs/maren.glb')
oldmesh=old.data
bpy.data.objects.remove(old,do_unlink=True)
bpy.data.meshes.remove(oldmesh)
import form,atelier
form.make()
o=atelier.model(arm)
checks.check(o,atelier.boxes)
checks.charts(o,atelier.boxes)
import tests
tests.topology(o,atelier.boxes)
atelier.hits(o,arm)
checks.motion_quality(o,arm)
atelier.strain(o,arm)
if "shape" in args:sys.exit(0)
import pigment
pigment.texture(o)
import finish
finish.export(o,arm,"tmp/sampled.glb")
dest='tmp/test.glb' if set(args)&{'review','proof'} else 'out/maren.glb'
finish.deliver('tmp/sampled.glb',dest)
arm,o=startup(dest)
tests.reimport(o,arm)
import studio
S=studio.Studio(o,arm,0 if "proof" in args else 2)
if "review" in args:
    S.scale=1
    S.portrait()
    S.game()
    S.proof()
    sys.exit(0)
if "proof" in args:
    S.layout('tmp/variant.png',True)
    S.layout('tmp/basic.png',False)
    S.game()
    S.detail()
else:
    S.layout('out/sheet.png')
    tris,jpg,size=finish.verify('out/maren.glb')
    with open('out/notes.md','w') as notes:
        notes.write(f"""# Maren · Lighthouse keeper

{tris:,} triangles · 1 connected shell · 1.67 m  
One embedded 1024 × 1024 JPEG ({jpg:,} bytes). The GLB is {size:,} bytes.  
{len(atelier.boxes)} UV islands with a minimum gap of 9.4 pixels.

The unlit sheet uses the reimported GLB and frame 1 of idle for the turnaround. All 18 bones, inverse binds and motion samples match the original. Idle runs 4 s, talk 2.75 s and wave 1.25 s.

The curl over the ear still looks a little angular in profile. The fingers share a painted shape and stay together in the wave.

Rebuild with `node blender.mjs make.py` in the project folder.
""")
