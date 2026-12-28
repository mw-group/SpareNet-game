# Only the exported player model is used for the views below.
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(glb.P.resolve()),bone_heuristic='BLENDER')
sc=bpy.context.scene
ob=bpy.data.objects['soft']
rig=ob.parent
rig.animation_data.use_nla=False
sc.render.engine='BLENDER_WORKBENCH'
sc.view_settings.view_transform='Standard'
sc.render.resolution_percentage=100
sd=sc.display.shading;sd.light='FLAT';sd.color_type='TEXTURE'
sd.show_object_outline=False;sd.show_cavity=False;sd.show_shadows=False
sd.background_type='WORLD'
sc.world=bpy.data.worlds.new('Rice paper')
def srgb(hexcode):
    c=np.array([int(hexcode[j:j+2],16)/255 for j in range(0,6,2)])
    return tuple(np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4))
sc.world.color=srgb("fcf7ec")
tex=next(node for node in ob.data.materials[0].node_tree.nodes if node.type=='TEX_IMAGE')
ob.data.materials[0].node_tree.nodes.active=tex
ob.hide_render=rig.hide_render=True
def pose(act,frame):
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis=mathutils.Matrix.Identity(4)
    if act:
        rig.animation_data.action=bpy.data.actions[act]
        rig.data.pose_position='POSE'
        sc.frame_set(frame)
    else:rig.data.pose_position='REST'
    bpy.context.view_layer.update()
    d=bpy.context.evaluated_depsgraph_get()
    return bpy.data.meshes.new_from_object(ob.evaluated_get(d),depsgraph=d)
def place(name,frame,az,el,x,y,w,h,roll=0):
    m=pose(name,frame)
    obj=bpy.data.objects.new(name or 'rest',m)
    sc.collection.objects.link(obj)
    r=mathutils.Euler((math.radians(90-el),0,math.radians(az))).to_matrix().transposed()
    r=mathutils.Matrix.Rotation(math.radians(roll),3,'Z')@r
    verts=np.array([v.co[:] for v in m.vertices])@np.array(r).T
    center=(verts.max(0)+verts.min(0))/2
    size=np.ptp(verts,axis=0)
    scale=min(w/size[0],h/size[1])
    obj.rotation_euler=r.to_euler()
    obj.scale=(scale,)*3
    obj.location=Vector((x-W/2,H/2-y,0))-Vector(center)*scale
    print("place",name,frame,az,el,round(scale,1),np.round(size[:2]*scale))
    return obj
def flatcolor(obj,hexcode):
    mat=bpy.data.materials.new(hexcode)
    mat.diffuse_color=(*srgb(hexcode),1.)
    obj.data.materials.append(mat)
def shape(points,color,z=-1200):
    m=bpy.data.meshes.new('Inlay')
    m.from_pydata([(x-W/2,H/2-y,z) for x,y in points],[],[list(range(len(points)))])
    obj=bpy.data.objects.new('Paper',m)
    sc.collection.objects.link(obj)
    flatcolor(obj,color)
def label(title,x,y,sz,color='24334a',align='CENTER',space=1.24):
    c=bpy.data.curves.new('Type','FONT')
    c.body=title;c.size=sz;c.space_character=space;c.align_x=align;c.align_y='CENTER'
    c.resolution_u=12
    obj=bpy.data.objects.new('Caption',c)
    sc.collection.objects.link(obj)
    obj.location=(x-W/2,H/2-y,1300)
    flatcolor(obj,color)
def render(dst,scale=1):
    sc.render.resolution_x=W*scale;sc.render.resolution_y=H*scale
    sc.render.image_settings.color_mode='RGB'
    cam=camera(0,90,(0,0,0),max(W,H))
    cam.location=(0,0,5000)
    cam.data.clip_end=10000.
    sc.render.filepath=D+'/'+dst+'.png'
    bpy.ops.render.render(write_still=True)
    if scale>1:
        hi=bpy.data.images.load(sc.render.filepath)
        hi.scale(W,H)
        hi.filepath_raw=D+'/out/sheet.png'
        hi.file_format='PNG';hi.save()
if 'poses' in args:
    W,H=1800,1900
    for j,(act,frame,az,el) in enumerate([
        ("wait",24,48,15),("wait",17,40,8),
        ("wait",21,46,21),("wait",43,35,11),
        ("row",19,31,10),("wait",31,42,8),
        ("row",21,34,13),("glanceR",6,46,14),
        ("wait",34,47,17),("wait",29,44,14)]):
        x=j%2*900+450;y=j//2*380+183
        place(act,frame,az,el,x,y,850,342)
        label((act or 'rest')+' '+str(frame),x,y+180,18)
    render('tmp/poses')
else:
    W,H=1600,1690
    shape([(0,1098),(1600,1098),(1600,H),(0,H)],"dceeea")
    shape([(49,720),(1551,720),(1551,722),(49,722)],"e3dccc")
    shape([(49,47),(119,47),(105,63),(64,63)],"d9442c",1100)
    shape([(62,47),(80,47),(87,26)],"ffb74d",1100)
    shape([(80,47),(98,47),(87,26)],"f18039",1100)
    label("PAPERBOATS",139,45,27,align="LEFT",space=1.29)
    label("GARDEN SNAIL   /   CREW 1",1550,45,23,'456365','RIGHT',1.25)
    place('wait',26,44,9,800,381,1460,626)
    for az,x,w,caption in [(0,355,627,'FRONT'),(90,800,311,'PROFILE'),(180,1245,627,'BACK')]:
        place(None,0,az,2,x,883,w,264)
        label(caption,x,1050,21,'486669',space=1.32)
    for j,(act,frame,az,el) in enumerate([('row',7,149,40),('glanceL',15,-45,13),('left',6,175,22),('cheer',7,15,4),('hit',9,-22,32),('wait',58,137,28)]):
        x=j%3*520+280;y=j//3*291+1227
        place(act,frame,az,el,x,y,460,217)
        label(act,x,y+128,26,space=1.08)
    render("tmp/press",2)
if 'distance' in args:
    for m in list(sc.objects):
        if m!=ob and m!=rig:m.hide_render=True
    sc.world.color=srgb('9ecac4')
    # The game camera, with the actual GLB and meter units.
    dcam=camera(156,37,(0,0,0),1.)
    dcam.data.type='PERSP';dcam.data.angle=math.radians(61)
    dcam.location=(0,0,0)
    r=dcam.rotation_euler.to_matrix()
    sc.render.resolution_x=1440;sc.render.resolution_y=640
    for act,f,az,d,x,y in [('row',8,176,4,-.29,.103),('wait',43,145,4,.29,.103),('glanceL',11,196,8,-.434,-.144),('row',21,215,8,-.152,-.144),('left',5,156,8,.134,-.144),('row',17,180,8,.414,-.144)]:
        m=pose(act,f)
        new=bpy.data.objects.new('Test',m)
        sc.collection.objects.link(new)
        new.rotation_euler.z=math.radians(156-az)
        new.location=r@Vector((x*d,y*d,-d))-new.rotation_euler.to_matrix()@Vector((0,-.435,.37))
    sc.render.filepath=D+'/tmp/distance.png'
    bpy.ops.render.render(write_still=True)
