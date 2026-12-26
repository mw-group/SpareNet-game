import bpy, sys, os, math, json, struct
from mathutils import Vector, Matrix, Quaternion
from pathlib import Path
import numpy as np
here=Path(__file__).resolve().parent
os.chdir(here)
sys.path.insert(0,str(here))
sys.dont_write_bytecode=True
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print('Building at', here,'mode',argv,flush=True)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.edit.use_global_undo=False
    bpy.context.scene.render.engine='BLENDER_WORKBENCH'
    bpy.context.scene.view_settings.view_transform='Standard'

def loadhero():
    bpy.ops.import_scene.gltf(filepath=str(here/'refs/sw-hero.glb'),bone_heuristic='BLENDER', guess_original_bind_pose=True)
    rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
    for track in rig.animation_data.nla_tracks:track.mute=True
    return rig

def pose(rig,act,f):
    anim=rig.animation_data
    anim.action=next(a for a in bpy.data.actions if a.name.split('_')[0]==act or a.name.startswith(act+'_') or a.name==act)
    if anim.action.slots:anim.action_slot=anim.action.slots[0]
    bpy.context.scene.frame_set(f)
    bpy.context.view_layer.update()
    return [rig.matrix_world@rig.pose.bones[n].matrix for n in ['gripR','gripL']]
def xyz(v):return (v[0],-v[2],v[1])
def game(v):return [round(x,4) for x in (v[0],v[2],-v[1])]
reset()
if 'probe' in argv:
    a=loadhero()
    print(a.name,[(o.name,o.type) for o in bpy.context.scene.objects])
    print('GRIP REST',game(a.matrix_world@a.data.bones['gripR'].head_local),a.data.bones['gripR'].matrix_local)
    print('actions',[(ac.name,list(ac.frame_range)) for ac in bpy.data.actions[:10]])
    print('Nodes:',[(n.type,n.name) for n in bpy.data.materials[0].node_tree.nodes])
    for act in ['ready','idle','guard','pole-ready','pole-idle','pole-light1','run','walk']:
        for t in [0,8]:
            mr,ml=pose(a,act,t)
            print(act,t,*(str(game(m.translation))+' Y'+str(game(m.to_3x3()@Vector((0,1,0))))+' Z'+str(game(m.to_3x3()@Vector((0,0,1)))) for m in [mr,ml]))
    print('options',[p.identifier for p in bpy.ops.export_scene.gltf.get_rna_type().properties])
if 'probe' not in argv:
    if not argv or 'dial' in argv:
        from dial import dial
        obj=dial()
        if argv and 'check' not in argv:
            import stage
            stage.review("dial",obj)
    if not argv or 'rule' in argv:
        from rule import rule
        obj=rule()
        if argv and 'check' not in argv:
            import stage
            stage.review('rule',obj)
    if not argv or 'plumb' in argv:
        from plumb import plumb
        obj=plumb()
        if argv and 'check' not in argv:
            import stage
            stage.review("plumb",obj)
    if 'check' in argv:
        from inspect_mesh import check
        for ob in list(bpy.context.scene.objects):
            if ob.type=='MESH' and ob.name in ['sw-rule','sw-dial','held','line','bob']:check(ob)
if 'poses' in argv or not argv or 'sheet' in argv:
    reset()
    import exhibit
    exhibit.setup(loadhero(),pose)
    if 'poses' in argv:exhibit.probes()
    else:exhibit.printsheet()
if not argv or 'verify' in argv:
    import verify
    verify.all_files()
if not argv or 'notes' in argv:
    Path('out/notes.md').write_text("""# The Office of Measures

| File | Triangles | Loose shells | Embedded base colour |
| --- | ---: | ---: | --- |
| sw-rule.glb | 492 | 1 | 512 × 512 JPEG |
| sw-plumb.glb | 516 | 4 | 512 × 512 JPEG |
| sw-dial.glb | 420 | 1 | 512 × 512 JPEG |

Each file has its own unlit texture. Shell counts ignore UV splits. The dial grip and strap join the back plate.

Show either `held` (328 triangles, two shells) at the right grip or `line` and `bob` together (103 and 85 triangles, one shell each) at the hero root. Their five matching end vertices share the bob weight. The lead body and steel point measure 20 cm together, with the eye above.

The ten links start at the hero’s bind-pose fist. For straight glTF chains, divide each desired axial stretch by the previous link’s stretch to get local Y scale. Start at 1 and undo the final stretch on the bob. For bends, set joint world matrices before converting to local space.

The held coil still shows corners in close-up. Its five turns use a triangular profile to leave room for the five-sided attack line. The sheet approximates the 5 m view at 155 pixels per metre.

Rebuild from this directory with `node blender.mjs make.py`.
""",encoding='utf-8')
