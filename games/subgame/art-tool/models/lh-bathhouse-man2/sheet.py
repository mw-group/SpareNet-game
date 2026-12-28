# Render the model re-imported from the shipping binary, using only its decoded base colour.
bpy.ops.wm.read_factory_settings(use_empty=True)
C=bpy.context
scene=C.scene
scene.render.fps=24
rig,obj=load(str(dest))
mat=obj.data.materials[0]
im=next(n.image for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
assert list(im.size)==[1024,1024] and len(bpy.data.actions)==12
print('Read back',obj.name,len(obj.data.polygons),rig.name,im.size[:],mat.name)
material(mat,im)
obj.hide_render=True
def place(name,frame,ang,xc,baseline,scale,pitch=0,maxwidth=400,maxheight=640):
    o=drawpose(name,frame,ang,0,0)
    rot=mu.Matrix.Rotation(radians(pitch),3,'X')@mu.Matrix.Rotation(-radians(ang),3,'Z')
    o.rotation_mode='QUATERNION'
    o.rotation_quaternion=rot.to_quaternion()
    coords=np.empty((len(o.data.vertices),3),'f')
    o.data.vertices.foreach_get('co',coords.ravel())
    co=coords@np.array(rot).T
    low=co.min(0);high=co.max(0)
    scale=min(scale,maxwidth/(high[0]-low[0]),maxheight/(high[2]-low[2]))
    o.scale=(scale/400,)*3
    cx=(high[0]+low[0])*.5 if name else 0
    o.location=((xc-800-cx*scale)/400,0,(635-baseline-low[2]*scale)/400)
    return o
def render_board():
    allposes=[]
    for ang,xc,pitch in zip([0,90,180,35],[227,587,940,1353],[0,0,0,5]):
        allposes.append(place(None,1,ang,xc,725,438,pitch))
    choices=[('ready',14,-20),('serve',5,18),('fore',12,47),('back',12,-140),('smash',10,-13),('cheer',15,4)]
    centers=[145,407,668,930,1192,1454]
    for (name,frame,ang),cx in zip(choices,centers):
        allposes.append(place(name,frame,ang,cx,1180,242,4,245,333))
    # A small typographic hierarchy matching the companion sheet
    def label(msg,x,y,size,align='CENTER',tracking=1):
        data=bpy.data.curves.new('letterpress',type='FONT')
        data.body=msg;data.size=size/400
        data.align_x=align;data.align_y='CENTER'
        data.space_character=tracking
        data.resolution_u=8
        data.materials.append(ink)
        ob=bpy.data.objects.new('type',data)
        scene.collection.objects.link(ob)
        ob.rotation_euler=(pi/2,0,0)
        ob.location=((x-800)/400,-2,(635-y)/400)
    ink=bpy.data.materials.new('Indigo');ink.use_nodes=True
    ink.node_tree.nodes.clear()
    inkem=ink.node_tree.nodes.new('ShaderNodeEmission')
    inkem.inputs[0].default_value=(*linear(np.array([46,64,92])).tolist(),1)
    ink.node_tree.links.new(inkem.outputs[0],ink.node_tree.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    label("Bathhouse Guest",106,52,48,'LEFT',1.01)
    label("TABLE TENNIS     /     CHARACTER STUDY",1550,54,20,'RIGHT',1.2)
    for name,cx in zip(['Front','Profile','Back','Three-quarter'],[227,587,940,1353]):
        label(name,cx,768,25,tracking=1.07)
    for (name,frame,ang),cx in zip(choices,centers):
        label(name.upper(),cx,1229,19,tracking=1.29)
    render('tmp/plate',3200,2540,4,(0,0,0),6,alpha=True)
    raw=readpng('tmp/plate.png')
    y,x=np.ogrid[:1270,:1600]
    ground=np.zeros((1270,1600,3),'f')
    ground[:]=rgb(249,245,234);ground[806:]=rgb(226,237,235)
    ground[805:808]=rgb(201,215,212)
    ground[:10]=rgb(41,58,84);ground[10:14]=rgb(221,90,40)
    ground[87:89,47:1553]=rgb(230,222,201)
    for cx in (408,761,1149):
        ground[766:769,cx-11:cx+11]=rgb(218,100,53)
    # Red water-drop insignia
    top=ground[22:82,38:98];dy=58-y[22:82];dx=x[:,38:98]-68
    droplet=sqrt(dx**2+mn(dy,0)**2)-16+mx(dy,0)**1.54*.092
    top[:]=mix(top,rgb(213,58,33),1-edge(droplet,0,.8))
    top[:]=mix(top,rgb(255,243,203),1-edge(sqrt((dx+8-dy*.32)**2+((dy-3)*.42)**2),1.64,.5))
    def shadow(xc,yc,w,h,opacity):
        x0=max(0,int(xc-2*w));x1=min(1600,int(xc+2*w))
        y0=int(yc-3*h);y1=int(yc+3*h)
        spot=gauss(x[:,x0:x1]-xc,w)*gauss(y[y0:y1]-yc,h)
        q=ground[y0:y1,x0:x1]
        q[:]=mix(q,rgb(62,43,39),opacity*spot)
    for j,cx in enumerate((227,587,940,1353)):
        shadow(cx,725,131,12,.165)
        if j==1:shadow(cx-14,725,54,4,.24)
        else:
            for s in [-1,1]:shadow(cx+s*(50 if j<3 else 42),725,37,4,.26)
    for cx in centers:
        shadow(cx,1184,83,10,.16)
    # downsample premultiplied for clean fine edges
    layer=(raw[:,:,:3]*raw[:,:,3:4]).reshape(1270,2,1600,2,3).mean(axis=(1,3))
    alpha=raw[:,:,3].reshape(1270,2,1600,2).mean(axis=(1,3))
    finish=ground*(1-alpha[...,None])+layer
    saveimg(finish,'out/sheet.png')
    clean(allposes)
    for ob in list(scene.objects):
        if ob.type=='FONT':bpy.data.objects.remove(ob,do_unlink=True)
def distance():
    obj.hide_render=False
    for n,fr,front in [('ready',16,True),('ready',16,False)]:
        setpose(n,fr)
        camera=bpy.data.cameras.new("player")
        cam=bpy.data.objects.new("player",camera)
        scene.collection.objects.link(cam)
        scene.camera=cam
        cam.location=(0,-4 if front else 2.5,1.34 if front else 1.56)
        cam.rotation_euler=(mu.Vector((0,0,.71))-cam.location).to_track_quat('-Z','Y').to_euler()
        camera.lens=32
        scene.render.film_transparent=True
        scene.render.engine='CYCLES';scene.cycles.samples=5;scene.cycles.use_denoising=False
        scene.render.resolution_x=860;scene.render.resolution_y=540;scene.render.resolution_percentage=100
        scene.view_settings.view_transform='Standard'
        scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
        scene.render.filepath=os.path.abspath('tmp/'+('front4' if front else 'back25')+'.png')
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam,do_unlink=True)
    print('distance views saved')
if 'distance' not in argv:render_board()
distance()
