def views(ref=True):
    s.render.engine='BLENDER_WORKBENCH'
    s.display.shading.light='FLAT'
    s.display.shading.color_type='VERTEX' if ref else 'TEXTURE'
    s.view_settings.view_transform='Standard'
    s.world=bpy.data.worlds.new('world')
    s.world.color=(.17,.2,.24)
    cam=bpy.data.objects.new('camera',bpy.data.cameras.new('camera'))
    s.collection.objects.link(cam)
    s.camera=cam
    cam.data.type='ORTHO'
    cam.data.ortho_scale=2.86
    w,h=900,380
    s.render.resolution_x=w
    s.render.resolution_y=h
    result=np.zeros((h*3,w*2,4),np.float32)
    for i,(az,el) in enumerate([(0,0),(180,0),(90,0),(-90,0),(38,18),(145,42)]):
        cam.rotation_euler=(math.radians(90-el),0,math.radians(az))
        cam.location=Vector((0,-.39,.39))+cam.rotation_euler.to_matrix()@Vector((0,0,6))
        s.render.filepath=os.path.abspath('tmp/view.png')
        bpy.ops.render.render(write_still=True)
        pic=bpy.data.images.load(s.render.filepath,check_existing=False)
        y,x=2-i//2,i%2
        result[y*h:y*h+h,x*w:x*w+w]=np.asarray(pic.pixels[:]).reshape(h,w,4)
        bpy.data.images.remove(pic)
    pic=bpy.data.images.new('views',width=w*2,height=h*3)
    pic.pixels.foreach_set(result.ravel())
    pic.filepath_raw=os.path.abspath('reference.png' if ref else 'draft.png')
    pic.save()
