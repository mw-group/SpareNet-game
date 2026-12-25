"""Rebuild the model, verify the reimport, and render the studio plate.
Run with node blender.mjs make.py from this directory. Optional modes:
survey (inspect the original), mesh (topology), review (turntable and poses),
views (512px game-distance check using the export), sheet (render the export).
"""
import os,sys
sys.path[:0]=[os.getcwd(),os.path.abspath('refs')]
import bpy,rig,numpy as np
from inspectglb import read
from math import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def load(path='refs/m5-arm.glb'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=30
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
    arm=bpy.data.objects['m5-arm']
    body=bpy.data.objects['arm']
    for a in bpy.data.actions:a.use_fake_user=True
    for t in arm.animation_data.nla_tracks:t.mute=True
    rig.action(arm,None,0)
    return body,arm
def readpose(o):
    eo=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    v=np.empty(len(o.data.vertices)*3,'f')
    eo.data.vertices.foreach_get('co',v)
    return v.reshape(-1,3)
def survey(body,arm):
    g,b=read('refs/m5-arm.glb')
    print('ARGS',args,arm.matrix_world,body.matrix_world, g['skins'], g['meshes'],g['materials'])
    print([(a.name,list(a.frame_range)) for a in bpy.data.actions])
    print([(b.name,tuple(round(c,3) for c in b.head_local),tuple(round(c,3) for c in b.tail_local)) for b in arm.data.bones])
    np.set_printoptions(precision=2,suppress=True)
    for a in bpy.data.actions:
        ma=np.zeros(8);s=np.ones(8)*100
        for k in range(round(a.frame_range[0]),round(a.frame_range[1])+1):
            rig.action(arm,a.name,k)
            p=readpose(body)
            bones=[arm.pose.bones['b'+str(i)] for i in range(8)]
            ma=np.maximum(ma,[2*acos(min(1,abs(bb.rotation_quaternion.w)))*180/pi for bb in bones])
            s=np.minimum(s,[min(bb.scale) for bb in bones])
            if k in [1,round(a.frame_range[1]/2),round(a.frame_range[1])]:
                print(a.name,k,p.min(0),p.max(0),'size',np.ptp(p,axis=0),'root',tuple(round(c,2) for c in bones[0].head),'end',tuple(round(c,2) for c in bones[-1].tail))
                if k==1 and a.name in ['idle','lie']:
                    print('bones',np.array([b.head[:] for b in bones]+[bones[-1].tail[:]]))
        print('bend',ma.round(1),'min scales',s)
    rig.action(arm,None,0)
    print('rest',readpose(body).min(0),readpose(body).max(0))
if __name__=='__main__':
    os.makedirs("tmp",exist_ok=True)
    os.makedirs("out",exist_ok=True)
    if "frames" in args:
        import display
        body,arm=load("out/m5-arm.glb");display.auditions(body,arm)
        sys.exit(0)
    if "sheet" in args:
        import display
        body,arm=load("out/m5-arm.glb");display.plate(body,arm,"proof" in args)
        sys.exit(0)
    if "views" in args:
        import display
        body,arm=load("out/m5-arm.glb");display.variations(body,arm)
        body,arm=load("out/m5-arm.glb");display.distances(body,arm)
        sys.exit(0)
    body,arm=load()
    if 'survey' in args:survey(body,arm)
    else:
        import sculpt
        old=body.data
        bpy.data.objects.remove(body,do_unlink=True)
        bpy.data.meshes.remove(old)
        body=sculpt.model()
        rig.bind(body,arm)
        import inspectmesh
        inspectmesh.inspect(body,arm,'full' in args)
        assert inspectmesh.uvcheck(body)>=8
        if "bounds" in args:inspectmesh.position(body,arm)
        if 'mesh' not in args:
            import colour
            colour.paint(body)
            if "review" not in args or "export" in args:
                import deliver
                deliver.export(body,arm)
                body,arm=load("out/m5-arm.glb")
                deliver.bound_check(body,arm)
            import display
            if 'review' in args:
                display.review(body,arm)
            else:
                display.plate(body,arm)
                deliver.verify("out/m5-arm.glb")
                deliver.notes()
