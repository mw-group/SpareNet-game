# Re-import the actual binary for the final distance and playback review.
def check_engine():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scn=bpy.context.scene
    scn.render.fps=30
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/sp-horse.glb'),bone_heuristic='BLENDER')
    arm=next(o for o in scn.objects if o.type=='ARMATURE')
    print("Scene",[(o.name,o.type) for o in scn.objects])
    for tr in arm.animation_data.nla_tracks:tr.mute=True
    scn.render.engine='CYCLES';scn.cycles.device='CPU';scn.cycles.samples=5
    scn.cycles.max_bounces=0;scn.cycles.use_denoising=False
    scn.render.film_transparent=True
    scn.view_settings.view_transform='Standard'
    scn.render.image_settings.file_format='PNG';scn.render.image_settings.color_mode='RGBA'
    cam=bpy.data.objects.new('Game',bpy.data.cameras.new('Game'))
    scn.collection.objects.link(cam);scn.camera=cam
    cam.data.lens=42
    scn.render.resolution_percentage=100
    shots=[]
    for i,(n,f,az,dist,elev) in enumerate([('idle',3,0,2,1),('knead',14,154,5,32),('carry-run',9,180,6,40),('throw',8,204,7,38),('glad',2,15,2.3,5)]):
        for p in arm.pose.bones:p.matrix_basis=Matrix.Identity(4)
        arm.animation_data.action=bpy.data.actions[n];scn.frame_set(f)
        a=math.radians(az);e=math.radians(elev)
        d=Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))
        cam.location=Vector((0,0,.68))+d*dist;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
        scn.render.resolution_x=400;scn.render.resolution_y=446
        path=os.path.abspath('tmp/game%d.png'%i)
        scn.render.filepath=path;bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(path,check_existing=False)
        pix=np.array(im.pixels[:]).reshape(446,400,4)[::-1]
        shots.append(blend([249,216,187],pix[:,:,:3]*255,pix[:,:,3]))
    srgb_image('Game view',np.hstack(shots),'tmp/play.png')
check_engine()
