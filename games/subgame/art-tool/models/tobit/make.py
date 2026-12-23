"""Rebuild in this directory with node blender.mjs make.py
The two turnarounds are concept.png and concept-v2.png. The paint sources
are concept.png for the costume, portrait-paint.png for the front and
sides of the head, and locks.png for the hair on the back.
Blender imports the supplied rig, constructs a single connected skin,
bakes the paint, exports all three actions and reimports the GLB for the
contact sheet. A 'check' argument stops after topology and pose tests.
"""
import os,sys,bpy
sys.path[:0]=[os.getcwd(),os.path.abspath('refs')]
import atelier,checks,deliver,paint,plate,rig

def reference(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
    arm=next(x for x in sc.objects if x.type=='ARMATURE')
    rig.action(arm,None,1)
    return arm,next(x for x in sc.objects if x.type=='MESH')

for path in ('out','tmp'):
    os.makedirs(path,exist_ok=True)
arm,old=reference('refs/tobit.glb')
oldmesh=old.data
bpy.data.objects.remove(old,do_unlink=True)
bpy.data.meshes.remove(oldmesh)
o,names,n,coords=atelier.create(arm)
checks.check(o,names)
atelier.contacts(o,arm,names,n,True)
deliver.audit(o)
checks.motion_quality(o,arm)
if 'check' not in sys.argv:
    p=paint.canvas(o,names,n,coords,True)
    paint.texture(o,p)
    deliver.export(o,arm)
    deliver.inspect()
    arm,o=reference('out/tobit.glb')
    assert len(arm.data.bones)==18 and o.parent==arm and len(o.data.color_attributes)==0
    assert not o.data.shape_keys and len(o.data.uv_layers)==1
    assert set(a.name for a in bpy.data.actions)=={'idle','wave','talk'}
    assert max(len(v.groups) for v in o.data.vertices)<=4
    assert tuple(next(t.image for t in o.data.materials[0].node_tree.nodes if t.type=='TEX_IMAGE').size)==(1024,1024)
    atelier.preview(o,arm,True)
    proof='proof' in sys.argv
    if 'look' not in sys.argv:plate.page(o,arm,proof)
    tri,jpg,size=deliver.inspect()
    if not proof and 'look' not in sys.argv:
        with open('out/notes.md','w',encoding='utf-8') as f:
            f.write(f"""# Tobit the miller

{tri:,} triangles · 1 continuous closed shell · 0 loose parts · 1.79 m tall  
One 1024 × 1024 base colour JPEG ({jpg:,} bytes) · {size:,} bytes for the GLB  
35 UV islands with 10 px between them. The mesh and material are both named `body`.

All 18 bones, inverse binds and animation samples match the original. `idle` runs 4 s, `talk` 2.75 s and `wave` 1.25 s. The unlit sheet uses the exported model in idle for the turnaround.

**What I would refine**  
The curled fingertips and the lower edge of the beard still show a few flat planes in close-up.

Rebuild with `node blender.mjs make.py` in this folder.
""")
