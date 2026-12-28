import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import numpy as np,os
def pose(arm,name,frame):
    arm.data.pose_position='POSE'
    arm.animation_data.use_nla=False
    arm.animation_data.action=bpy.data.actions[name]
    bpy.context.scene.frame_set(frame)
    bpy.context.view_layer.update()
def posed(body):
    return body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
def inspect_motion(body,arm,draw=None,labels=False):
    tris=[tuple(p.vertices) for p in body.data.polygons]
    orig=np.array([v.co for v in body.data.vertices])*1e3
    counts={}
    for a in bpy.data.actions:
        name=a.name
        end=int(a.frame_range[1])
        worst=0; counters=[]; examples=None
        for j in range(0,end+1):
            pose(arm,name,j)
            geo=posed(body)
            verts=[v.co.copy() for v in geo.vertices]
            bvh=BVHTree.FromPolygons(verts,tris,all_triangles=True)
            pairs=[(f,g) for f,g in bvh.overlap(bvh) if f<g and not set(tris[f]).intersection(tris[g])]
            if len(pairs)>worst:
                worst=len(pairs);worstframe=j
                examples=np.array([(orig[list(tris[f])].mean(0),orig[list(tris[g])].mean(0)) for f,g in pairs]).round().astype(int)
            counters.append(len(pairs))
            if draw and j in (int(end*.15),int(end*.38),int(end*.57),int(end*.76),int(end*.95)):
                number=[int(end*f) for f in [.15,.38,.57,.76,.95]].index(j)
                bound=np.array(verts)
                mid=(bound.max(0)+bound.min(0))*.5
                draw('act'+name+str(number),35,12,focus=mid,width=310,height=320,span=2.08)
        print(name,counters)
        if examples is not None:
            print('  worst @',worstframe,examples[::max(1,len(examples)//5)].tolist()[:6])
            counts[name]=examples.tolist()
    import json
    json.dump(counts,open('tmp/pairs.json','w'))
    arm.data.pose_position='REST'
def inspect_joints(body,arm):
    for name,frame in [('idle',1),('sad',2),('cheer',14),('kick',5),('slide',10),('sprint',1),('fall',21)]:
        pose(arm,name,frame)
        print(name,frame)
        for bone in arm.pose.bones:
            if bone.name in ('armR','armL','legL','legR','shinL','shinR','foreR','foreL'):
                a=bone.parent.matrix@bone.parent.bone.matrix_local.inverted()
                b=bone.matrix@bone.bone.matrix_local.inverted()
                c=a.inverted()@b
                print(bone.name,'tail',np.round(1e3*np.array(a.inverted()@bone.tail)).astype(int),'rel euler',np.round(57.296*np.array(c.to_euler())).astype(int))
