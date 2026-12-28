import bpy,mathutils
import numpy as np
def allposes(rig,sc):
    rig.data.pose_position='POSE'
    rig.animation_data.use_nla=False
    acts=list(bpy.data.actions)
    for act in acts:
        rig.animation_data.action=None
        for b in rig.pose.bones:b.matrix_basis=mathutils.Matrix.Identity(4)
        rig.animation_data.action=act
        for f in range(int(act.frame_range[0]),int(act.frame_range[1])+1):
            sc.frame_set(f)
            yield act.name,f,{b.name:np.array(b.matrix@b.bone.matrix_local.inverted()) for b in rig.pose.bones}
def probe(rig,sc):
    p=list(allposes(rig,sc))
    for a in bpy.data.actions:
        print('Motion',a.name)
        sel=[v for n,f,v in p if n==a.name]
        for name,ref,at in [('shell','low',(0,-300,500)),('body','low',(0,-600,360)),('head','low',(0,-700,450)),('oarR','low',(300,-460,460))]:
            m=np.array([np.linalg.inv(v[ref])@v[name] for v in sel])
            pts=m[:,:3,:3]@at+m[:,:3,3]*1000
            ang=np.arccos(np.clip((np.trace(m[:,:3,:3],axis1=1,axis2=2)-1)/2,-1,1))*57.29
            print(name,'angle',ang.max().round(1),'center',pts.min(0).round(1),pts.max(0).round(1),'vector',(m[:,:3,:3]@[88,3,-47]).min(0).round(),(m[:,:3,:3]@[88,3,-47]).max(0).round())
