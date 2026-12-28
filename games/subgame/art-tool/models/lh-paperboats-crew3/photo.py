def initrender():
    s.render.engine='BLENDER_WORKBENCH'
    s.display.shading.light='FLAT'
    s.display.shading.color_type='TEXTURE'
    s.display.render_aa='32'
    s.view_settings.view_transform='Standard'
    s.world=bpy.data.worlds.new('world')
    s.world.color=(.93,.9,.815)
    s.render.film_transparent=True
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGBA'
    cam=bpy.data.objects.new('camera',bpy.data.cameras.new('camera'))
    s.collection.objects.link(cam)
    s.camera=cam
    cam.data.type='ORTHO'
    return cam
def shoot(w,h,az,el,scale=None,center=None,pose=None,margin=.95,distance=6):
    if pose:
        motion(bpy.data.actions[pose[0]],pose[1])
    else:
        rig.data.pose_position='REST'
    bpy.context.view_layer.update()
    ev=soft.evaluated_get(bpy.context.evaluated_depsgraph_get())
    cam.rotation_euler=(math.radians(90-el),0,math.radians(az))
    m=cam.rotation_euler.to_matrix()
    pts=np.array([v.co[:] for v in ev.data.vertices])@np.array(m)
    diff=np.ptp(pts,axis=0)
    if center is None:center=m@Vector(.5*(pts.max(0)+pts.min(0)))
    if scale is None:scale=max(diff[0]/w,diff[1]/h)*max(w,h)/margin
    cam.data.ortho_scale=scale
    cam.location=Vector(center)+m@Vector((0,0,distance))
    s.render.resolution_x=w
    s.render.resolution_y=h
    s.render.filepath=os.path.abspath('tmp/view.png')
    bpy.ops.render.render(write_still=True)
    pic=bpy.data.images.load(s.render.filepath,check_existing=False)
    part=np.empty(w*h*4,dtype='f')
    pic.pixels.foreach_get(part)
    bpy.data.images.remove(pic)
    return part.reshape(h,w,4)[::-1]
def thumb(img):return img[:,:,:3]*img[:,:,3:]+np.array([.97,.95,.90])*(1-img[:,:,3:])
def savepic(img,path):
    h,w=img.shape[:2]
    pic=bpy.data.images.new('print',width=w,height=h,alpha=False)
    rgba=np.ones((h,w,4),dtype='f')
    rgba[:,:,:3]=img[::-1,:,:3]
    pic.pixels.foreach_set(rgba.ravel())
    pic.filepath_raw=os.path.abspath(path)
    pic.file_format='PNG'
    pic.save()
    bpy.data.images.remove(pic)
def close():
    frames=[]
    for v in [(0,0,.80,(0,-.53,.495)),(41,12,.874,(0,-.54,.49)),(95,7,1.11,(0,-.46,.44)),(158,37,1.07,(0,-.43,.436))]:
        frames.append(thumb(shoot(860,690,*v)))
    savepic(np.vstack([np.hstack(frames[:2]),np.hstack(frames[2:])]),'close.png')
def samples():
    frames=[]
    for name,f,az,el in [('glanceR',17,0,6),('glanceL',19,-85,7),('row',14,0,4),('wait',9,157,45),('hit',12,33,19),('cheer',12,-18,10)]:
        frames.append(thumb(shoot(730,490,az,el,1.24,(0,-.456,.485),(name,f))))
    savepic(np.vstack([np.hstack(frames[i:i+2]) for i in (0,2,4)]),'samples.png')
cam=initrender()
