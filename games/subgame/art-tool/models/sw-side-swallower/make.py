"""node blender.mjs make.py [proof | audit | sheet]
Default builds the GLB, checks it and generates the report and sheet. Adding
proof also renders full-size 12-frame reference strips for each motion.
"""
import bpy,sys,os
sys.dont_write_bytecode=True
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0]=[os.getcwd(),os.path.abspath('refs')]
from library import File, Mesh, DEST, bones
from animate import bake_frames, clips
from quality import audit, report
from proof import plate, proof

def roundtrip():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(DEST))
    arm=bpy.data.objects['sw-glutton']
    assert set(arm.data.bones.keys())==set(bones)
    actions={a.name:a.frame_range[:] for a in bpy.data.actions}
    print("Blender import",actions,len(arm.data.bones),'bones')
    assert set(actions)==set(clips)
    for n,N in clips.items():
        assert abs(actions[n][0])<.0001 and abs(actions[n][1]-N)<.0001

def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for d in ('tmp','out'):os.makedirs(d,exist_ok=True)
    bpy.context.scene.render.fps=30
    frames=bake_frames()
    File().bake(frames)
    playback=File(DEST)
    mesh=Mesh(playback)
    if 'sheet' not in sys.argv:
        stats,release=audit(playback,mesh,frames)
        report(playback,mesh,stats,release)
    if 'proof' in sys.argv:
        for n in clips:proof(playback,mesh,n,playback.tracks(n),'final-')
    if 'audit' not in sys.argv:plate(playback,mesh)
    roundtrip()
main()
