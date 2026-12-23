from mathutils.bvhtree import BVHTree
def collisions(verts,faces):
    tree=BVHTree.FromPolygons(verts,faces,all_triangles=True)
    return [(i,j) for i,j in tree.overlap(tree) if i<j and not set(faces[i]).intersection(faces[j])]
bad=collisions(V,F)
print('collisions',len(bad))
for i,j in bad:print(i,j,charts[i][0],charts[j][0],np.round(np.mean([V[x] for x in F[i]],axis=0),2),np.round(np.mean([V[x] for x in F[j]],axis=0),2))
assert not bad
def unlit():
    em=nodes.new('ShaderNodeEmission')
    connect(basecolor.outputs['Color'],em.inputs['Color'])
    connect(em.outputs['Emission'],nodes.get('Material Output').inputs['Surface'])
def srgb(val):
    return tuple(((f/255+.055)/1.055)**2.4 for f in val)+(1,)
def setup():
    scene.world=bpy.data.worlds.new('Paper')
    scene.world.use_nodes=True
    scene.world.node_tree.nodes.get("Background").inputs[0].default_value=srgb([163,159,150])
    scene.render.engine='CYCLES'
    scene.cycles.samples=4
    scene.cycles.use_denoising=False
    scene.cycles.max_bounces=0
    scene.cycles.device='CPU'
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.resolution_percentage=100
    scene.render.film_transparent=False
    scene.render.filter_size=1.1
    camdata=bpy.data.cameras.new('Elevation')
    camdata.type='ORTHO'
    cam=bpy.data.objects.new('Elevation',camdata)
    scene.collection.objects.link(cam)
    scene.camera=cam
    cam.rotation_euler=(pi/2,0,0)
    cam.location=(0,-6,0)
    body.hide_render=True
def shoot(path,w,h,width,n,poses,focus=.87):
    scene.camera.data.ortho_scale=width
    scene.camera.location.z=focus
    scene.render.resolution_x=w; scene.render.resolution_y=h
    scene.render.filepath=str(base/path)
    objs=[]
    for j,(angle,ob,z) in enumerate(poses):
        copy=bpy.data.objects.new("Look",ob)
        scene.collection.objects.link(copy)
        copy.location=((j%n-(n-1)*.5)*width/n,0,z)
        copy.rotation_euler=(0,0,radians(angle))
        objs.append(copy)
    bpy.ops.render.render(write_still=True)
    for ob in objs:bpy.data.objects.remove(ob,do_unlink=True)
unlit();setup()
if 'test' in args:
    shoot('tmp/front.png',2100,1090,3.75,5,[(i,mesh,0) for i in [0,-45,-90,135,180]])
    shoot('tmp/head.png',1700,680,1.58,4,[(i,mesh,0) for i in [0,45,90,160]],1.49)
    shoot('tmp/glove.png',1780,720,2.95,4,[(i,mesh,0) for i in [0,-55,90,146]],.757)
    shoot('tmp/boot.png',1780,600,2.85,4,[(i,mesh,0) for i in [0,-42,90,164]],.17)
if 'test' not in args:
    shoot('tmp/acting.png',1920,920,4.2,5,[(angle,capture(action,frame),0) for angle,action,frame in [
        (0,'stand',60),(-60,'walk',20),(-90,'bow',38),(0,'turn',90),(-150,'turn',90)]])
    shoot('tmp/strides.png',2050,1030,4.16,5,[(-90,capture('walk',i),0) for i in [0,5,10,15,20]])
    for name,count in lengths.items():
        issues=[]
        for i in range(count+1):
            perform(name,i)
            obj=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
            ps=[v.co[:] for v in obj.data.vertices]
            bad=collisions(ps,F)
            if bad:issues.append((i,len(bad),bad[:2]))
        print('action',name,'frames with collisions',len(issues),issues[::max(1,len(issues)//10)])
        assert not issues
tree=BVHTree.FromPolygons([p.co for p in mesh.vertices],[p.vertices[:] for p in mesh.polygons],all_triangles=True)
near=[]
for v in mesh.vertices:
    for loc,n,f,d in tree.find_nearest_range(v.co,.004):
        if v.index in mesh.polygons[f].vertices:continue
        delta=v.co-loc
        if d<.004 and abs(n.dot(delta.normalized()))>.52 and v.normal.dot(n)>.55:near.append((v.index,f,round(d*1000,2),charts[f][0]))
print('tight pairs',len(near))
assert not near
if 'test' not in args and 'draft' not in args:
    include('proof.py')
    include('sheet.py')
    (base/'out/notes.md').write_text("""# The Night Porter

- 3,500 triangles, one closed shell with no detached pieces. Height 1.74 m.
- One embedded 1024 × 1024 JPEG base colour texture. UV coverage is 89.4%.
- 19 bones. All four clips run at 30 fps. Loop `stand` and `walk`. Play `bow` and `turn` once and hold the last pose of `turn`.
- One walk cycle covers 1.067 m in 40 frames. Move the character at 0.8 m/s.

The curled gloves still look a little mitten-like head-on. Their finger separations are painted. The outer curls of his hair show some facets in close profile.
""")
