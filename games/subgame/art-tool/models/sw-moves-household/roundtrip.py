"""Blender importer cross-check for the delivered file."""
from ledger import *
import bpy,os
from mathutils import Vector
def run():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=30
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(dst))
    arm=next(o for o in sc.objects if o.type=='ARMATURE')
    assert len(arm.data.bones)==35
    for tr in arm.animation_data.nla_tracks:tr.mute=True
    p=Player()
    results={}
    for a in bpy.data.actions:
        n=a.name.split('|')[0]
        assert n in duration,(a.name,list(duration))
        arm.animation_data.action=a
        arm.animation_data.action_slot=a.slots[0]
        assert abs(a.frame_range[1]-duration[n])<.001
        times=np.arange(duration[n]+1,dtype=float)
        m,h=p.evaluate(n,times)
        err=0
        for j,t in enumerate(times):
            sc.frame_set(int(t),subframe=t%1)
            for pb in arm.pose.bones:
                err=max(err,np.linalg.norm(np.array(pb.head)-h[j,p.id[pb.name],:3,3]))
        results[n]=err
        print('Imported',n,tuple(a.frame_range), 'max head delta',err)
    assert len(bpy.data.actions)==17
    json.dump(results,open('tmp/import.json','w'))
