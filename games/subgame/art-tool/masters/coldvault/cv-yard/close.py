"""Close-range review. Place the perspective camera one metre along its
optical axis from the first visible surface, measured on the game mesh."""
def close_views():
    setup(True)
    for obj in list(scene.objects):
        if obj.type=='LIGHT':bpy.data.objects.remove(obj,do_unlink=True)
    scene.render.resolution_percentage=100
    scene.render.resolution_x=1152;scene.render.resolution_y=768
    scene.render.film_transparent=False;scene.cycles.max_bounces=3
    scene.cycles.samples=14;scene.cycles.use_denoising=True
    scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.065
    if 'testclose' in args:
        scene.cycles.samples=5
        scene.render.resolution_percentage=75
    scene.world.color=(.39,.449,.54)
    bpy.ops.mesh.primitive_plane_add(size=170,location=(0,0,-.002))
    floor=bpy.context.object
    mat=bpy.data.materials.new('Buff');mat.diffuse_color=(.23,.183,.145,1);mat.roughness=.96
    floor.data.materials.append(mat)
    for vec,col,power,r in [((-2.2,-4,3.1),(1,.761,.55),3.76,.29),((2,3,2.1),(.68,.811,1),2.47,.62),((3,-1,3),(.85,.89,1),.74,.8)]:
        light=bpy.data.lights.new('Canyon','SUN');light.angle=r;light.energy=power;light.color=col
        ob=bpy.data.objects.new('Bounce',light);scene.collection.objects.link(ob)
        ob.rotation_euler=(-Vector(vec)).to_track_quat('-Z','Y').to_euler()
    cam.data.type='PERSP';cam.data.sensor_width=36
    shots=[
        ('van-police',(-.86,-1.30,1.15),(-1,-.69,.18),27),
        ('truck-robbers',(-.98,.72,1.535),(-1,.71,.32),29),
        ('car-wreck',(-.78,-1.008,.555),(-1,-.77,.21),30),
        ('booth',(-.48,-.75,1.31),(-.51,-1,.16),34),
        ('rock-a',(-.255,-.74,1.02),(-.25,-1,.34),34),
        ('rock-b',(.24,-.53,.55),(.45,-1,.53),33)]
    meta={}
    for nm,aim,axis,lens in shots:
        if nm not in objs:continue
        obj=objs[nm];obj.hide_render=False
        me=obj.data;tree=BVHTree.FromPolygons([v.co[:] for v in me.vertices],[p.vertices[:] for p in me.polygons],all_triangles=True)
        d=Vector(axis).normalized();hit,_,_,_=tree.ray_cast(Vector(aim)+4*d,-d)
        assert hit is not None
        cam.location=hit+d;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
        meta[nm]=[list(cam.location),list(hit),lens]
        if 'fleet' in args and nm not in ('truck-robbers','car-wreck'):
            obj.hide_render=True;continue
        scene.render.filepath=str(root/('tmp/close-'+nm+'.png'));bpy.ops.render.render(write_still=True)
        obj.hide_render=True
    if len(meta)==6:json.dump(meta,open('tmp/cameras.json','w'))
close_views()
