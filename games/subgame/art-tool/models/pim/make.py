"""Run from this directory with node blender.mjs make.py.
The only art input besides the original rig is pim-concept.png.
"""
import os
import sys
import bpy
sys.path[:0]=[os.getcwd(),os.path.abspath('refs')]
import rig, checks, sculpt, paint, verify, review, presentation

def getarm():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('refs/pim.glb'))
    arm=bpy.data.objects['pim']
    bpy.data.objects.remove(bpy.data.objects['body'],do_unlink=True)
    for collection in [bpy.data.meshes,bpy.data.materials]:
        for m in list(collection):collection.remove(m)
    rig.action(arm,None,1)
    return arm

def main():
    os.makedirs('tmp',exist_ok=True)
    os.makedirs('out',exist_ok=True)
    arm=getarm()
    body,info=sculpt.build(arm)
    rig.bind(body,arm)
    paint.apply(body,paint.paint(body,info))
    sculpt.attitude(body)
    checks.check(body,sculpt.charts)
    verify.motion(body,arm)
    stats=verify.export(body,arm)
    body,arm=verify.reload()
    review.look(body,arm,True)
    proof='proof' in sys.argv
    presentation.page(body,arm,proof)
    if not proof:
        verify.finish(*stats)

main()
