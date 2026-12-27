"""Run via node blender.mjs make.py, or select 'bake', 'check', 'proof', 'sheet'."""
import os,sys
from pathlib import Path
here=Path(__file__).resolve().parent
os.chdir(here)
sys.path[:0]=[str(here),str(here/'refs')]
sys.dont_write_bytecode=True
import bpy
from asset import Asset,SRC,OUT
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
args=[a for a in args if a!='--']
for d in ('tmp','out'):Path(d).mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps=30
if not args:args=['bake','check','proof','sheet','import']
if 'bake' in args:
    from export_clips import bake
    bake()
if 'check' in args or 'test' in args:
    from checks import check
    check(Asset(OUT),'test' in args)
if 'reference' in args or 'proof' in args or 'sheet' in args:
    import studio
    ref='reference' in args
    a=Asset(SRC if ref else OUT)
    studio.setup(a)
    if ref:studio.reference(a)
    if 'proof' in args:studio.proof(a)
    if 'sheet' in args:studio.sheet(a)
if 'import' in args:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(Path(OUT).absolute()))
    obj=bpy.data.objects['sw-shutin']
    a=Asset(OUT)
    assert set(obj.data.bones.keys())==set(a.names)
    print('Blender readback:',len(obj.data.bones),'bones',[(ac.name,tuple(ac.frame_range)) for ac in bpy.data.actions])
    assert {ac.name:tuple(ac.frame_range) for ac in bpy.data.actions}=={n:(0.,39.) for n in a.clips}
    # The importer also creates a temporary bone widget in glTF_not_exported.
    assert sum(len(bpy.data.objects[m['name']].data.polygons) for m in a.meshes)==2790
    import numpy as np
    body=bpy.data.objects['body']
    for n in a.clips:
        obj.animation_data.action=bpy.data.actions[n]
        obj.animation_data.action_slot=bpy.data.actions[n].slots[0]
        err=[]
        for t in range(40):
            bpy.context.scene.frame_set(t)
            ev=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
            xyz=np.empty(3*len(ev.data.vertices),'f')
            ev.data.vertices.foreach_get('co',xyz)
            actual=xyz.reshape(-1,3)
            ref=a.sample(n,t)[0]
            err.append([actual[:,2].min(),np.linalg.norm(np.max(actual,axis=0)-np.max(ref,axis=0)),np.linalg.norm(np.min(actual,axis=0)-np.min(ref,axis=0))])
        err=np.array(err)
        print(n, 'Blender floor range',err[:,0].min(),err[:,0].max(), 'bounds discrepancy',err[:,1:].max())
        assert err[:,0].min()>=0 and err[:,1:].max()<.00001
