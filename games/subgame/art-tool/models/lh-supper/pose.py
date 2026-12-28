import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from collections import Counter
def action(rig,name,frame):
    rig.data.pose_position='POSE'
    ad=rig.animation_data
    for t in ad.nla_tracks:t.mute=True
    ad.action=None
    for b in rig.pose.bones:
        b.matrix_basis.identity()
        b.rotation_quaternion=(1,0,0,0);b.location=(0,0,0);b.scale=(1,1,1)
    ad.action=bpy.data.actions[name]
    ad.action_slot=ad.action.slots[0]
    bpy.context.scene.frame_set(frame)
    bpy.context.view_layer.update()
def test(rig,mesh,info,keys):
    scene=bpy.context.scene
    faces=[list(t.vertices) for t in mesh.data.loop_triangles]
    sets=[set(f) for f in faces]
    parts=[info[t.polygon_index][3] for t in mesh.data.loop_triangles]
    names=[keys[t.polygon_index] for t in mesh.data.loop_triangles]
    report=[]
    for a in bpy.data.actions:
        action(rig,a.name,1)
        hit=Counter();worst=0
        for frame in range(1,round(a.frame_range[1])+1):
            scene.frame_set(frame)
            geo=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
            xyz=[v.co[:] for v in geo.vertices]
            tree=BVHTree.FromPolygons(xyz,faces,all_triangles=True)
            overlaps=[(i,j) for i,j in tree.overlap(tree) if i<j and not sets[i]&sets[j]]
            if len(overlaps)>worst:worst=len(overlaps);sample=frame
            for i,j in overlaps:
                hit[tuple(sorted([parts[i],parts[j]]))]+=1
                report.append(str((a.name,frame,names[i],names[j]))+'\n')
        print('test',a.name,'max collision pairs',worst, 'at',sample if worst else None, hit)
    open('tmp/hits.txt','w').writelines(report)
def motionproof(a,cam,shot,save):
    stack=[]
    for act in bpy.data.actions:
        n=act.name
        strip=[]
        for t,v in zip([.03,.2,.35,.5,.75,.94],[0,65,-30,0,-122,141]):
            f=1+round(t*(act.frame_range[1]-1))
            action(a,n,f)
            strip.append(shot(cam,v,19 if v!=0 else 0,(0,0,.6),1.5,243,300))
        stack.append(np.hstack(strip))
    save('tmp/motion.png',np.vstack(stack))
