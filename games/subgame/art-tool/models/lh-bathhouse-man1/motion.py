import bpy, numpy as np, os
from mathutils.bvhtree import BVHTree
from collections import Counter
import shape
sc=bpy.context.scene
def prepare(arm):
    arm.data.pose_position='POSE'
    arm.animation_data.use_nla=False
    for t in arm.animation_data.nla_tracks:t.mute=True
def pose(arm,name,f):
    a=bpy.data.actions[name]
    arm.animation_data.action=a
    arm.animation_data.action_slot=a.slots[0]
    f=a.frame_range[0]+(a.frame_range[1]-a.frame_range[0])*f
    sc.frame_set(int(f),subframe=f-int(f))
    bpy.context.view_layer.update()
def assess(arm,ob,render,skipshots=False):
    prepare(arm)
    dg=bpy.context.evaluated_depsgraph_get()
    me=ob.data
    me.calc_loop_triangles()
    triangles=[tri.vertices[:] for tri in me.loop_triangles]
    neigh=[set(t) for t in triangles]
    tags=[shape.tags[t.polygon_index] for t in me.loop_triangles]
    for a in bpy.data.actions:
        d=Counter();peak=0;worst=0;hi=Counter()
        # Test every source sample with two sub-frame checks in each interval.
        frames=round((a.frame_range[1]-a.frame_range[0])*12/sc.render.fps)*3
        for i,t in enumerate(np.linspace(0,1,frames+1)):
            pose(arm,a.name,t)
            obj=ob.evaluated_get(dg)
            tree=BVHTree.FromPolygons([v.co for v in obj.data.vertices],triangles,all_triangles=True)
            col=Counter(tuple(sorted((tags[i],tags[j]))) for i,j in tree.overlap(tree) if i<j and neigh[i].isdisjoint(neigh[j]))
            d.update(col)
            if sum(col.values())>peak:
                peak=sum(col.values());worst=t;hi=col
            if not skipshots and i in (0,frames//4,frames//2,3*frames//4,frames):
                render('act_'+a.name+str(round(i/frames*4)),-18,2.15,365,430,(0,0,.83),6)
        print(a.name,'peak',peak,round(worst,2),'mean',[(k,round(n/(frames+1),1)) for k,n in d.most_common(9)],flush=True)
    arm.data.pose_position='REST'
