"""Build from the three referenced GLBs and the original IK rig.
Use node blender.mjs make.py for the complete build.
Optional arguments: ref, review, quality, sheet, strips, or bake.
"""
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode=True
sys.path[:0]=[os.getcwd(),os.path.abspath('refs')]
for path in ('tmp','out'):os.makedirs(path,exist_ok=True)
import bpy
from playback import originals,dest
import boards,staging,checks,sheet

def test_import():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    # The glTF importer normally creates an extra icosphere for its bone widget.
    importer=bpy.ops.import_scene.gltf
    opts={'disable_bone_shape':True} if 'disable_bone_shape' in importer.get_rna_type().properties else {}
    assert importer(filepath=os.path.abspath(dest),**opts)=={'FINISHED'}
    assert {o.name for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups}=={'heavy','light'}
    arm,=bpy.data.armatures
    assert len(arm.bones)==35
    actions={ac.name:tuple(ac.frame_range) for ac in bpy.data.actions}
    assert actions=={'bellyfall':(0.,105.),'light-drop':(0.,117.)}
    print('GLB readback',actions)

def main():
    options=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    bpy.context.scene.render.fps=30
    if 'ref' in options:
        boards.study(originals,'ref')
        return
    acts=staging.build()
    if 'readback' in options:test_import()
    if not options or 'quality' in options:
        checks.report(acts)
        test_import()
    if 'review' in options:
        boards.study(acts,'review')
        boards.details(acts,'review')
    if not options or 'strips' in options:
        boards.arc_check(acts)
        boards.rushes(acts)
    if not options or 'sheet' in options:sheet.make(acts)

if __name__=='__main__':main()
