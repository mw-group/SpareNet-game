import bpy,math
import verify
from mathutils import Matrix
def sample(scene,arm,ob,name,t):
    arm.data.pose_position='POSE'
    a=arm.animation_data
    for track in a.nla_tracks:track.mute=True
    a.action=None
    for p in arm.pose.bones:
        p.matrix_basis=Matrix.Identity(4)
    action=bpy.data.actions[name]
    a.action=action
    a.action_slot=action.slots[0]
    f0,f1=action.frame_range
    f=f0+(f1-f0)*t
    scene.frame_set(math.floor(f),subframe=f%1)
    dg=bpy.context.evaluated_depsgraph_get()
    return bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
def test(scene,arm,ob):
    for a in bpy.data.actions:
        res=[]
        for t in (0,.25,.5,.75,1):
            me=sample(scene,arm,ob,a.name,t)
            res.append(verify.clashes(me,debug=2 if t==.5 else 0))
            bpy.data.meshes.remove(me)
        print(a.name,res)
def sweep(scene,arm,ob):
    import numpy as np
    for act in bpy.data.actions:
        results=[]
        for k in range(2*round(act.frame_range[1]-act.frame_range[0])+1):
            m=sample(scene,arm,ob,act.name,.5*k/(act.frame_range[1]-act.frame_range[0]))
            n=verify.clashes(m,debug=0)
            if n:results.append((k,n))
            bpy.data.meshes.remove(m)
        print(act.name,results)
