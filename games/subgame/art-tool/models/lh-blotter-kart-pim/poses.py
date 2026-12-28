import bpy,numpy as np
from mathutils.bvhtree import BVHTree
import build
from collections import Counter
def sample(rig,ob,clip,frame):
    rig.data.pose_position='POSE'
    ad=rig.animation_data
    ad.use_nla=False
    ad.action=None
    for b in rig.pose.bones:b.matrix_basis.identity()
    for b in rig.pose.bones:
        b.location=(0,0,0);b.rotation_quaternion=(1,0,0,0);b.scale=(1,1,1)
    ad.action=bpy.data.actions[clip]
    ad.action_slot=ad.action.slots[0]
    bpy.context.scene.frame_set(frame)
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    return ob.evaluated_get(dg)
def freeze(rig,ob,clip,frame):
    evaluated=sample(rig,ob,clip,frame)
    return bpy.data.meshes.new_from_object(evaluated)
def inspect(rig,ob,collisions=True):
    if collisions:
        data=np.load('tmp/cage.npz')
        tri=data['tri'];tags=data['tags']
        faces=tri.tolist()
        old=data['pts'][tri]
        area=lambda p:np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)
        for action in bpy.data.actions:
            cnt=Counter()
            low=10
            for frame in range(int(action.frame_range[0]),int(action.frame_range[1])+1):
                e=sample(rig,ob,action.name,frame)
                a=np.zeros(len(e.data.vertices)*3,np.float32)
                e.data.vertices.foreach_get('co',a)
                points=a.reshape(-1,3)
                tree=BVHTree.FromPolygons(points.tolist(),faces,all_triangles=True)
                hits=[(i,j) for i,j in tree.overlap(tree) if i<j and set(faces[i]).isdisjoint(faces[j])]
                cnt.update(set(str(tags[i])+' / '+str(tags[j]) for i,j in hits))
                ratios=area(points[tri])/area(old)
                if ratios.min()<low:low=ratios.min();where=(frame,ratios.argmin(),tags[ratios.argmin()])
            assert low>.15, (action.name,where)
            print('POSE',action.name,'min area',round(low,3),where,'contact frames',cnt)
    poses=[('idle',2,0,0),('air',5,34,15),('cheer',10,17,10),('cheer',24,130,21),('hit',7,-21,9),('hit',20,72,15),('lean',1,-35,13),('lean',31,140,16)]
    build.render([(y,t,freeze(rig,ob,c,f)) for c,f,y,t in poses],'moving',455,455,4,2.22,True)
# Frame numbers are the original sample times, at 24 fps.
moments=[('idle',21,158,23),('lean',1,-26,12),('air',5,-55,16),('hit',7,7,8),('lean',31,133,15),('cheer',17,31,12)]
def sheet(file):
    import json,os
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(file))
    rig=next(o for o in sc.objects if o.type=='ARMATURE')
    ob=next(o for o in sc.objects if o.type=='MESH')
    nodes=ob.data.materials[0].node_tree.nodes
    nodes.active=next(n for n in nodes if n.type=='TEX_IMAGE')
    rig.data.pose_position='REST'
    bpy.context.view_layer.update()
    build.render([(0,0),(90,0),(180,0),(-36,13)],'turn',1220,1220,2,2.16,True)
    build.render([(y,t,freeze(rig,ob,c,f)) for c,f,y,t in moments],'motions',760,760,3,2.38,True)
    json.dump(moments,open('tmp/moments.json','w'))
    chase(rig,ob)
def chase(rig,ob):
    # Three genuine perspective camera distances at a constant vertical FOV.
    from math import radians
    from mathutils import Vector
    sc=bpy.context.scene
    sc.render.resolution_x=576;sc.render.resolution_y=416
    sc.render.film_transparent=False
    sc.world=bpy.data.worlds.new('Neutral surround')
    sc.world.color=(.09,.145,.22)
    bpy.ops.object.camera_add()
    cam=bpy.context.object
    sc.camera=cam
    cam.data.sensor_fit='VERTICAL'
    cam.data.angle=radians(46)
    sample(rig,ob,'idle',21)
    for d in (3,4,5):
        target=Vector((0.,0.,.90))
        cam.location=target+Vector((0,1,.32)).normalized()*d
        cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=__import__('os').path.abspath('tmp/chase'+str(d)+'.png')
        bpy.ops.render.render(write_still=True)
