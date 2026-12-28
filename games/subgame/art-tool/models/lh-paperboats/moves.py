import bpy,numpy as np,math
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
def pose(rig,name,frame):
    rig.data.pose_position='POSE' if name else 'REST'
    if not name:
        bpy.context.view_layer.update()
        return
    a=rig.animation_data
    a.use_nla=False
    if not a.action or a.action.name!=name:
        a.action=None
        for p in rig.pose.bones:p.matrix_basis=Matrix.Identity(4)
        a.action=bpy.data.actions[name]
        a.action_slot=a.action.slots[0]
    bpy.context.scene.frame_set(int(frame),subframe=frame-int(frame))
    bpy.context.view_layer.update()
def test(rig,soft):
    dg=bpy.context.evaluated_depsgraph_get()
    mesh=soft.data
    f=[list(p.vertices) for p in mesh.polygons]
    faces=np.array(f)
    def positions(data):
        a=np.empty(3*len(data.vertices),'f');data.vertices.foreach_get('co',a)
        return a.reshape(-1,3)
    def area(p):
        a=p[faces]
        return np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1)
    rest=positions(mesh);baseline=area(rest)
    print('rest area min',baseline.min(), 'shortest edge',np.linalg.norm(rest[faces]-rest[np.roll(faces,1,axis=1)],axis=2).min())
    # weld exported UV seams for the intersection check
    keys={};remap=[keys.setdefault(tuple(v),i) for i,v in enumerate(rest)]
    topo=np.array(remap)[faces].tolist()
    issues=0
    checks=0
    for action in list(bpy.data.actions):
        worst=(1,0,0);most=(0,)
        for frame in np.arange(round(action.frame_range[0]),round(action.frame_range[1])+.1,.5):
            checks+=1
            pose(rig,action.name,frame)
            p=positions(soft.evaluated_get(dg).data)
            ratio=area(p)/baseline
            if ratio.min()<worst[0]:worst=(float(ratio.min()),frame,int(ratio.argmin()))
            tree=BVHTree.FromPolygons(p.tolist(),topo,all_triangles=True)
            hits=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(topo[a]).intersection(topo[b])]
            if len(hits)>most[0]:most=(len(hits),frame,hits)
        a=worst[2]
        print('motion',action.name,'min area scale %.3f frame %s tri %s'%worst,np.round(rest[faces[a]].mean(0)*1000),'intersections',most[:2])
        if most[0]:
            issues+=1
            for i,j in most[2][:4]:print(i,j,'at',np.round(rest[faces[i]].mean(0)*1000),np.round(rest[faces[j]].mean(0)*1000))
    print(checks,"poses checked")
    return issues
def gallery(rig,soft,scene,cam,base):
    cam.location=(0,-8,0)
    cam.rotation_euler.x=math.pi/2
    cam.data.ortho_scale=4.35
    soft.hide_render=True
    dg=bpy.context.evaluated_depsgraph_get()
    for n,(name,fr,az,el) in enumerate([('row',1,-40,18),('row',13,160,35),('glanceR',13,0,0),('glanceL',13,50,5),('cheer',1,0,7),('cheer',19,52,30),('hit',7,0,2),('hit',14,60,25),('cold',30,33,22),('left',5,-60,22),('right',20,150,50),('wait',56,-10,20)]):
        pose(rig,name,fr)
        m=bpy.data.meshes.new_from_object(soft.evaluated_get(dg))
        ob=bpy.data.objects.new('view',m)
        scene.collection.objects.link(ob)
        import bmesh
        bm=bmesh.new();bm.from_mesh(m)
        bmesh.ops.delete(bm,geom=[v for v,s in zip(bm.verts,soft.data.vertices) if abs(s.co.x)>.492],context='VERTS')
        bm.to_mesh(m);bm.free()
        ma=Matrix.Rotation(math.radians(el),4,'X')@Matrix.Rotation(math.radians(az),4,'Z')
        c=np.array([ma@v.co for v in m.vertices]);center=(c.min(0)+c.max(0))/2
        px,pz=n%4,n//4
        ob.matrix_world=Matrix.Translation(Vector(((px-1.5)*1.05,0,(1-pz)*1.04))-Vector(center))@ma
    scene.render.resolution_x,scene.render.resolution_y=1820,1340
    scene.render.filepath=base+'/poses.png'
    bpy.ops.render.render(write_still=True)
