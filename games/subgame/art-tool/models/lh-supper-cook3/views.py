def render_clay():
    cam=bpy.data.cameras.new('ortho');cam.type='ORTHO';cam.ortho_scale=4
    sc.camera=bpy.data.objects.new('view',cam);sc.collection.objects.link(sc.camera)
    sc.camera.location=(0,-4,.56);sc.camera.rotation_euler=(pi/2,0,0)
    for i,a in enumerate([0,-90,180,90,-38]):
        o=ob.copy();o.modifiers.clear();o.parent=None
        sc.collection.objects.link(o);o.location.x=(i-2)*.8;o.rotation_mode='XYZ';o.rotation_euler.z=radians(a)
    ob.hide_render=True
    sc.render.engine='BLENDER_WORKBENCH'
    sh=sc.display.shading;sh.light='STUDIO';sh.color_type='SINGLE';sh.show_cavity=True;sh.cavity_type='BOTH'
    if mode=="paint":sh.color_type="TEXTURE";sh.light="FLAT";sh.show_cavity=False
    sc.view_settings.view_transform='Standard'
    sc.world=bpy.data.worlds.new('sky');sc.world.color=(.45,.58,.64)
    sc.render.resolution_x=2200;sc.render.resolution_y=690;sc.render.resolution_percentage=100
    sc.render.filepath=os.path.join(root,mode+'.png')
    bpy.ops.render.render(write_still=True)
if mode in ['clay','paint']:render_clay()
def preview(filename,width,height,actors,bg,borders=[]):
    # Orthographic unlit colour at double resolution, then downsample the flat game colours
    ob.hide_render=True
    cam=bpy.data.cameras.new('orthographic');cam.type='ORTHO';cam.ortho_scale=width/500
    sc.camera=bpy.data.objects.new('cam',cam);sc.collection.objects.link(sc.camera)
    sc.camera.location=(0,-10,0);sc.camera.rotation_euler=(pi/2,0,0)
    sc.render.engine='BLENDER_WORKBENCH'
    sh=sc.display.shading;sh.light='FLAT';sh.color_type='TEXTURE';sh.show_cavity=False;sh.show_shadows=False;sh.show_specular_highlight=False
    sc.view_settings.view_transform='Standard';sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    sc.render.resolution_x=width*2;sc.render.resolution_y=height*2;sc.render.resolution_percentage=100
    sc.world=bpy.data.worlds.new('air')
    dupes=[]
    yy,xx=np.mgrid[0:height,0:width]
    canvas=np.zeros((height,width,3),np.float32)+bg
    for y,C in borders:
        canvas[y:]=C
    for i,(left,floor,scale,az,el,act,t) in enumerate(actors):
        pts=np.array([p[:] for p in pose(act,t)])
        rot=Matrix.Rotation(radians(el),3,'X')@Matrix.Rotation(radians(-az),3,'Z')
        pts=pts@np.array(rot).T*scale/1000
        pts[:,0]+=left-width*.5
        pts[:,2]+=height*.5-floor
        m=mesh.copy()
        m.vertices.foreach_set('co',np.ascontiguousarray(pts/500,dtype=np.float32).ravel());m.update()
        o=bpy.data.objects.new('turn',m);sc.collection.objects.link(o)
        dupes.append(o)
        dist=G((xx-left)/(.263*scale))*G((yy-floor)/(.025*scale+.065*scale*sin(radians(el))))
        canvas*=1-(dist*.156)[:,:,None]
    path=os.path.abspath('tmp/stage.png')
    sc.render.filepath=path
    bpy.ops.render.render(write_still=True)
    temp=bpy.data.images.load(path)
    rgba=np.empty(width*height*16,np.float32);temp.pixels.foreach_get(rgba)
    rgba=rgba.reshape(height*2,width*2,4)[::-1]
    c=np.clip(rgba[:,:,:3]*255,0,255);alpha=rgba[:,:,3:4]
    ink=(c*alpha).reshape(height,2,width,2,3).mean((1,3))
    b=alpha.reshape(height,2,width,2,1).mean((1,3))
    saveim(filename,(ink+canvas*(1-b))[::-1])
    for o in dupes:bpy.data.objects.remove(o,do_unlink=True)
    bpy.data.objects.remove(sc.camera,do_unlink=True)
    bpy.data.images.remove(temp)
    pose('',0);ob.hide_render=False
if mode=='motion':
    preview('motion.png',1840,1200,[(190+i%5*365,520+595*(i//5),385,a,e,n,f) for i,(a,e,n,f) in enumerate([
    (20,16,'chop',0),(-45,25,'chop',.47),(55,17,'haul',.43),(10,0,'glad',.3),(80,10,'glad',.7),
    (0,0,'hold',0),(36,32,'scrub',.2),(-36,35,'idle',.25),(105,10,'walk',.3),(210,23,'walk',.82)])],[213,234,233])
if mode=='glad':
    preview('lift.png',1600,600,[(203+399*i,535,418,a,e,'glad',t) for i,(a,e,t) in enumerate([(0,0,.79),(80,6,.79),(0,0,.05),(-53,39,.31)])],[211,233,236])
