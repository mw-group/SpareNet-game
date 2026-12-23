def emission(name,img):
    m=bpy.data.materials.new(name);m.use_nodes=True
    t=m.node_tree;t.nodes.clear()
    output=t.nodes.new('ShaderNodeOutputMaterial')
    e=t.nodes.new('ShaderNodeEmission');a=t.nodes.new('ShaderNodeTexImage')
    a.image=img;t.links.new(a.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],output.inputs[0])
    return m
image=bpy.data.images.load(os.path.abspath('tmp/paint.jpg'))
mat=emission('set',image);litmat=emission('lit_shine',image)
cam=bpy.data.objects.new('Review',bpy.data.cameras.new('Review'))
sc.collection.objects.link(cam);sc.camera=cam
cam.data.type='ORTHO'
def view(name,tag,angle,elev,w,h,scale,center,clip=True,samples=3):
    me=models[name]
    if not me.materials:me.materials.append(mat);me.materials.append(litmat)
    ob=bpy.data.objects.new(name,me);sc.collection.objects.link(ob)
    v=Vector((sin(radians(angle))*cos(radians(elev)),-cos(radians(angle))*cos(radians(elev)),sin(radians(elev))))
    cam.location=Vector(center)+v*30
    cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO'
    cam.data.ortho_scale=scale
    if tag.startswith("sixty"):
        cam.data.type='PERSP'
        cam.location=Vector(center)+v*60
        cam.data.lens=36*60/scale
    if tag.startswith("walk"):
        cam.data.type='PERSP'
        cam.location=Vector(center)+v*scale*.9
        cam.data.lens=32.4
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.cycles.samples=samples
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    path='tmp/'+tag+'.png'
    sc.render.filepath=os.path.abspath(path)
    if clip:
        temp=bmesh.new();temp.from_mesh(me)
        bmesh.ops.bisect_plane(temp,geom=list(temp.verts)+list(temp.edges)+list(temp.faces),dist=.00001,plane_co=(0,0,0),plane_no=(0,0,1),clear_inner=True)
        copy=me.copy();temp.to_mesh(copy);temp.free()
        ob.data=copy
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(ob,do_unlink=True)
    if clip:bpy.data.meshes.remove(copy)
    return load(path,True)
def show(tag,a):
    save('tmp/'+tag+'.jpg',mix(np.array([253.,244.,224.]),a[:,:,:3],a[:,:,3]/255))
if 'look' in args or 'distant' in args:
    for j,n in enumerate(names):
        if n not in models:continue
        for a in [0,32]:
            tag=n+str(a)
            show(tag,view(n,tag,a,13 if a else 0,880,700,[11,12.9,13.35,8,5][j],(0,0,[3.65,2.65,3.01,2.,1.35][j])))
if 'sides' in args:
    for j,n in enumerate(names):
        q=[]
        for a in [90,180,270,212]:
            tag=n+str(a)
            q.append(view(n,tag,a,19 if a==212 else 0,600,420,[11.8,12.12,12.41,7.9,5.52][j],(0,0,[3.65,2.65,3.01,2.,1.35][j])))
        show(n+'-views',np.concatenate([np.concatenate(q[:2],1),np.concatenate(q[2:],1)],0))
