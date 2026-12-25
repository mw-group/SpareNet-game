"""Run with node blender.mjs make.py. The only paint source is concept.png.
Rebuild the mesh, bake, bind, export and reopen the actual GLB for the sheet.
"""
import os
import sys
import bpy
sys.path[:0]=[os.getcwd(),os.path.abspath("refs")]
import rig,checks,form,paint,deliver,studio,check_motion

def startup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(deliver.source))
    arm=next(o for o in sc.objects if o.type=='ARMATURE')
    for o in list(sc.objects):
        if o.type=='MESH':
            m=o.data
            bpy.data.objects.remove(o,do_unlink=True)
            bpy.data.meshes.remove(m)
    rig.action(arm,None,1)
    return arm

def main():
    for name in ('tmp','out'):os.makedirs(name,exist_ok=True)
    arm=startup()
    body=form.build()
    rig.bind(body,arm)
    checks.check(body,form.charts)
    checks.charts(body,form.charts)
    checks.motion_quality(body,arm)
    assert not check_motion.allposes(body,arm)
    gap=check_motion.spacing(body)
    if 'test' in sys.argv:return
    paint.material(body)
    quality=deliver.build(body,arm)
    body,arm=deliver.reopen()
    st=studio.Studio(body,arm,6)
    st.proof()
    st.details()
    st.distances()
    st.sc.cycles.samples=14
    st.page()
    deliver.notes(quality,gap)
    deliver.verify()

if __name__=='__main__':main()
