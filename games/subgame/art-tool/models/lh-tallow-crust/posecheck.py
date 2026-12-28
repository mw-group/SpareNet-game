import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from collections import Counter

def test(models,rig,sc):
    parts=[]; f=[];v0=[]
    for m in models.values():
        parts.extend(str(t) for t in m.part)
        f.extend(m.f+len(v0));v0.extend(m.v)
    f=np.array(f)
    _,mapped=np.unique(v0,return_inverse=True,axis=0)
    unique=[set(mapped[t]) for t in f]
    rig.data.pose_position='POSE'
    rig.animation_data.use_nla=False
    report={}
    for ac in bpy.data.actions:
        rig.animation_data.action=ac;rig.animation_data.action_slot=ac.slots[0]
        collisions=[]
        for fr in range(1,int(ac.frame_range[1])+1):
            sc.frame_set(fr)
            deps=bpy.context.evaluated_depsgraph_get()
            v=[p.co[:] for m in models.values() for p in m.obj.evaluated_get(deps).data.vertices]
            b=BVHTree.FromPolygons(v,f,all_triangles=True)
            hits=[(i,j) for i,j in b.overlap(b) if i<j and not unique[i].intersection(unique[j])]
            if hits:collisions.append(fr)
        print(ac.name,'frames with self contact',len(collisions),'/',fr)
        report[ac.name]=collisions
    rig.data.pose_position='REST'
    return report
