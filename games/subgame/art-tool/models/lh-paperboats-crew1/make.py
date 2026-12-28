"""Rebuild the garden snail and proof sheet with node blender.mjs make.py.
Optional passes include ref, clay, preview, poses and distance.
"""
import os,sys,bpy,math,mathutils,numpy as np
from mathutils import Vector
D=os.path.dirname(os.path.abspath(__file__))
os.chdir(D)
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
sys.path.insert(0,D)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=D+'/refs/crew1.glb',bone_heuristic='BLENDER')
ob=bpy.data.objects['soft']
rig=ob.parent
sc=bpy.context.scene

for bone in rig.data.bones:print(bone.name,bone.head_local[:],bone.tail_local[:])
for a in bpy.data.actions: print(a.name,a.frame_range[:])

rig.data.pose_position='REST'
bpy.context.view_layer.update()
def camera(ang,tilt,center,scale):
    cam=bpy.data.cameras.new("View")
    o=bpy.data.objects.new("View",cam)
    sc.collection.objects.link(o)
    cam.type='ORTHO'
    cam.ortho_scale=scale
    o.rotation_euler=(math.radians(90-tilt),0,math.radians(ang))
    o.location=Vector(center)+o.rotation_euler.to_matrix()@Vector((0,0,6))
    sc.camera=o
    return o
def original():
    sc.render.engine='BLENDER_WORKBENCH'
    s=sc.display.shading
    s.light='FLAT'
    s.color_type='VERTEX'
    sc.view_settings.view_transform='Standard'
    sc.world=bpy.data.worlds.new('Grey')
    sc.world.color=(.21,.26,.31)
    s.background_type='WORLD'
    sc.render.resolution_percentage=100
    sc.render.resolution_x=1800
    sc.render.resolution_y=825
    co=np.array([v.co[:] for v in ob.data.vertices])
    print(co.min(0),co.max(0))
    for g in ob.vertex_groups:
        pts=np.array([v.co[:] for v in ob.data.vertices if any(w.group==g.index and w.weight>.49 for w in v.groups)])
        if len(pts): print(g.name,len(pts),pts.min(0),pts.max(0))
    center=(co.min(0)+co.max(0))/2
    for i,(az,el) in enumerate([(0,0),(90,0),(180,0),(270,0),(142,42),(30,22)]):
        r=mathutils.Euler((math.radians(90-el),0,math.radians(az))).to_matrix()
        new=ob if not i else ob.copy()
        if i: sc.collection.objects.link(new)
        new.parent=None
        new.modifiers.clear()
        new.rotation_mode="XYZ";new.rotation_euler=r.transposed().to_euler()
        new.location=Vector(((i%3-1)*2.75,(.5-i//3)*1.9,0))-r.transposed()@Vector(center)
    rig.hide_render=True
    camera(0,90,(0,0,0),8.25)
    sc.render.filepath=D+'/tmp/original.png'
    bpy.ops.render.render(write_still=True)
args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
if "ref" in args:original()
elif "probe" in args:exec(open("motion.py").read());probe(rig,sc)
else:
    import sculpt as s,bmesh
    from motion import allposes
    old=ob.data
    mesh=bpy.data.meshes.new("Saffron")
    ob.data=mesh
    mesh.from_pydata(np.array(s.V)/1000,[],[f for f,_,_ in s.F])
    mesh.update()
    bpy.data.meshes.remove(old);mesh.name='soft'
    for b in rig.data.bones:ob.vertex_groups.new(name=b.name)
    for i,weights in enumerate(s.W):
        for key,amt in weights.items():ob.vertex_groups[key].add([i],amt,'REPLACE')
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    print("shape",len(bm.verts),len(bm.faces),bm.calc_volume(signed=True),sum(not e.is_manifold for e in bm.edges))
    assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
    bm.to_mesh(mesh);bm.free()
    for p in mesh.polygons:p.use_smooth=True
    mesh.update()
    sc.render.engine='BLENDER_WORKBENCH'
    sc.view_settings.view_transform='Standard'
    sc.world=bpy.data.worlds.new('Grey');sc.world.color=(.64,.72,.76)
    sd=sc.display.shading;sd.background_type='WORLD'
    rig.hide_render=True
    sc.render.resolution_percentage=100
    sc.render.image_settings.color_mode='RGB'
    def stage(name,views,cols,w,h,scale,ctr):
        sc.render.resolution_x=w;sc.render.resolution_y=h
        rr=[]
        for i,(az,el,*adjust) in enumerate(views):
            r=mathutils.Euler((math.radians(90-el),0,math.radians(az))).to_matrix()
            new=ob.copy();sc.collection.objects.link(new)
            new.parent=None
            new.modifiers.clear()
            new.rotation_mode="XYZ";new.rotation_euler=r.transposed().to_euler()
            new.location=Vector(((i%cols+.5)*scale/cols-scale/2,(h/w*.5-(i//cols+.5)/cols*h*cols/(w*math.ceil(len(views)/cols)))*scale,0))-r.transposed()@Vector(adjust[0] if adjust else ctr)
            rr.append(new)
        ob.hide_render=True
        camera(0,90,(0,0,0),scale)
        sc.render.filepath=D+'/tmp/'+name+'.png'
        bpy.ops.render.render(write_still=True)
        for new in rr:bpy.data.objects.remove(new,do_unlink=True)
        ob.hide_render=False
    def check():
        from mathutils.bvhtree import BVHTree
        from collections import Counter
        faces=[tuple(p.vertices) for p in mesh.polygons]
        face_sets=[set(f) for f in faces]
        def collision(co):
            tree=BVHTree.FromPolygons(co,faces,all_triangles=True)
            return [(i,j) for i,j in tree.overlap(tree) if i<j and not face_sets[i].intersection(face_sets[j])]
        assert not collision([v.co[:] for v in mesh.vertices]), 'Rest intersections'
        bad={};worst={}
        samples=0
        for name,f,pose in allposes(rig,sc):
            samples+=1
            o=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
            pairs=collision([v.co[:] for v in o.data.vertices])
            if pairs:
                bad.setdefault(name,Counter()).update([tuple(sorted([s.F[i][1],s.F[j][1]])) for i,j in pairs])
                if len(pairs)>len(worst.get(name,(None,[]))[1]):worst[name]=(f,pairs)

        for name in bad:
            print(name,bad[name],worst[name][0],worst[name][1][:10])
        assert not bad, 'Pose intersections'
        print('Intersection tests passed on the rest mesh and',samples,'animation frames')
        rig.data.pose_position='REST';bpy.context.view_layer.update()
    if 'check' in args or not args:check()
    if 'clay' in args:
        sd.light='STUDIO';sd.color_type='SINGLE';sd.single_color=(.85,.68,.47)
        sd.show_cavity=True;sd.cavity_type='BOTH'
        stage("clay",[(0,4),(90,0),(180,20),(-135,42),(45,9),(0,90)],2,1840,1670,3.24,(0,-.434,.42))
    elif 'check' not in args or len(args)>1:
        exec(open('finish.py').read())
