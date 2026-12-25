scene=bpy.context.scene
scene.render.engine='BLENDER_WORKBENCH'
scene.display.shading.light='FLAT';scene.display.shading.color_type='TEXTURE'
scene.display.shading.show_specular_highlight=False
scene.display.shading.show_object_outline=False
scene.display.render_aa='8'
scene.render.film_transparent=True
scene.view_settings.view_transform='Standard'
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGBA'
scene.render.resolution_percentage=100
cam=bpy.data.objects.new('preview',bpy.data.cameras.new('preview'))
bpy.context.collection.objects.link(cam)
scene.camera=cam;cam.data.type='ORTHO'
def render(w,h,angle,elev,distance,ctr=(0,0,.9),fit=False):
    direction=Vector((sin(radians(angle))*cos(radians(elev)),-cos(radians(angle))*cos(radians(elev)),sin(radians(elev))))
    cam.location=Vector(ctr)+direction*5
    cam.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=distance*max(w,h)/h
    scene.render.resolution_x=w;scene.render.resolution_y=h
    scene.render.filepath=os.path.abspath('tmp/view.png')
    bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(scene.render.filepath)
    ar=np.empty(w*h*4,'f');im.pixels.foreach_get(ar)
    bpy.data.images.remove(im)
    return ar.reshape(h,w,4)[::-1]
def sheet(w,h):return np.zeros((h,w,3))+v(144,142,139)
def paste(sheet,im,x,y,bg=None):
    h,w=im.shape[:2];s=sheet[y:y+h,x:x+w]
    s[:]=mix(s if bg is None else np.array(bg),im[:,:,:3]*255,im[:,:,3:])
def output(sheet,file):
    h,w=sheet.shape[:2];img=bpy.data.images.new('plate',w,h,alpha=False)
    img.pixels.foreach_set(np.dstack([sheet[::-1]/255,np.ones((h,w))]).astype('f').ravel())
    img.file_format='PNG';img.filepath_raw=os.path.abspath(file);img.save();bpy.data.images.remove(img)
if 'test' in args:
    a=sheet(1600,1200)
    for i,ang in enumerate([0,90,180,-42]):
        paste(a,render(400,718,ang,3,1.95),i*400,0)
    for i,ang in enumerate([0,65,175]):paste(a,render(530,482,ang,6,.505,(0,0,1.573)),i*530,718)
    output(a,'tmp/test.png')
def fitpose(w,h,angle,elev,margin=1.1,include=None):
    d=Vector((sin(radians(angle))*cos(radians(elev)),-cos(radians(angle))*cos(radians(elev)),sin(radians(elev))))
    rot=np.array((-d).to_track_quat('-Z','Y').to_matrix())
    pts=[]
    dg=bpy.context.evaluated_depsgraph_get()
    for m in models.values():
        if m.obj.hide_render or (include and m.name not in include):continue
        obj=m.obj.evaluated_get(dg)
        p=np.empty(len(obj.data.vertices)*3,'f');obj.data.vertices.foreach_get('co',p)
        pts.extend(p.reshape(-1,3))
    xy=np.array(pts)@rot
    lo=xy.min(0);hi=xy.max(0);width,height,_=hi-lo
    return render(w,h,angle,elev,max(width*h/w,height)*margin,rot@((lo+hi)/2))
stress=[('ready',19),('run',7.4),('roll',10.25),('light',14.5),('heavy',18),('hurt',4)]
if 'motion' in args:
    a=sheet(1600,1800)
    for j,(name,t) in enumerate(stress):
        pose(name,t)
        for i,ang in enumerate([0,90,180,270]):
            paste(a,fitpose(400,300,ang,5,1.09,['head','body','hands','legs']),i*400,j*300)
    output(a,'tmp/motion.png')
if any(a in args for a in ('fast','audit')) or not args:run('audit.py')
def stand():
    from rig import Frame,lean,pitch,yaw,axes,I
    f=Frame();f.trunk(v(0,0,.957),I,I,I,I,pitch(2))
    for k,s in sides.items():
        f.leg(k,v(s*.139,.022 if s<0 else -.035,.08),yaw(12*s),v(.25*s,1,0))
        f.attached('shoulder'+k)
        a='arm'+k;fore='fore'+k;hand='hand'+k
        f.attached(a,lean(32*s)@pitch(5))
        f.attached(fore,yaw(-s*6 if s>0 else 4)@lean(36*s)@pitch(-6))
        if k=='L':
            bdir=unit(bones[fore][2]-bones[fore][1])
            f.attached(fore,f.rot(fore)@np.array(Matrix.Rotation(radians(-10),3,Vector(bdir))))
        grip=yaw(15)@pitch(28)@lean(43)
        D=grip@rest['gripR'][1][:,0]
        turn=np.array(Matrix.Rotation(radians(-57),3,Vector(D)))
        f.attached(hand,turn@grip if k=='R' else f.rot(fore))
        for name in ('fingers','grip'):f.attached(name+k)
    arm.data.pose_position='POSE'
    for k in bones:
        w=np.eye(4)
        w[:3,:3]=MIR@f.rot(k)@MIR
        w[:3,3]=MIR@(f.pos(k)-f.rot(k)@bones[k][1])
        arm.pose.bones[k].matrix=Matrix(w)@arm.data.bones[k].matrix_local
        bpy.context.view_layer.update()
    for k in cloth:
        arm.pose.bones[k].matrix_basis=Matrix.Identity(4)
    bpy.context.view_layer.update()
if 'stand' in args:
    stand()
    a=sheet(1600,1540)
    for i,ang in enumerate([0,90,180,-48]):
        paste(a,render(400,740,ang,2,1.985),i*400,0)
    for i,ang in enumerate([0,90,180,-48]):
        paste(a,fitpose(400,410,ang,5),i*400,740)
    pose('ready',0)
    for i,ang in enumerate([0,90,180,-48]):
        paste(a,fitpose(400,390,ang,15),i*400,1150)
    output(a,'tmp/stand.png')
if 'close' in args:
    stand()
    a=sheet(1520,1090)
    for j,n in enumerate(['gripR','gripL']):
        ctr=arm.pose.bones[n].head
        for i,ang in enumerate([0,90,180,270]):
            paste(a,render(380,310,ang,4,.33,ctr),380*i,j*310)
    for i,ang in enumerate([0,90,180,36]):
        paste(a,render(380,470,ang,2,2.02),i*380,620)
    output(a,'tmp/close.png')
def loadprop(path):
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/'+path+'.glb'))
    prop=bpy.context.selected_objects[0]
    tex=next(t for t in prop.data.materials[0].node_tree.nodes if t.type=='TEX_IMAGE')
    prop.data.materials[0].node_tree.nodes.active=tex
    return prop
if 'sheet' in args or not args:run('presentation.py')
if 'props' in args or not args:
    for m in models.values():m.obj.hide_render=True
    panel=sheet(1600,680)
    for path in ('sw-lid','sw-sword'):
        prop=loadprop(path)
        print('prop',prop.name,len(prop.data.polygons),list(prop.dimensions),list(prop.data.materials[0].node_tree.nodes.active.image.size))
        if path=='sw-lid':
            for i,angle in enumerate([0,115,180]):
                paste(panel,render(460,640,angle,6,.86,(0,-.06,0)),i*460,20)
        else:
            paste(panel,render(220,680,0,0,1.17,(0,0,.415)),1380,0)
        bpy.data.objects.remove(prop,do_unlink=True)
    output(panel,'tmp/props.png')
    for m in models.values():m.obj.hide_render=False
if 'drape' in args:
    stand()
    a=sheet(1600,1450)
    for i,ang in enumerate((0,180,86,142)):
        paste(a,render(800,725,ang,4,.795,(0,0,1.28)),800*(i%2),725*(i//2))
    output(a,'tmp/drape.png')
