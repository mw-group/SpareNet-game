scene.render.engine='CYCLES'
scene.cycles.samples=2
scene.cycles.use_denoising=False
scene.cycles.max_bounces=0
scene.render.film_transparent=True
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGBA'
em=nodes.new('ShaderNodeEmission')
link(img.outputs[0],em.inputs[0]);link(em.outputs[0],nodes.get('Material Output').inputs[0])
camdata=bpy.data.cameras.new('Proof')
cam=bpy.data.objects.new('Proof',camdata)
scene.collection.objects.link(cam)
scene.camera=cam
camdata.type='ORTHO'
def render(name,angle,height,z,w,h,el=0,center=(0,0)):
    a=math.radians(angle)
    d=Vector((sin(a),-cos(a),el)).normalized()
    cam.location=Vector((*center,z))+d*4.
    cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    camdata.ortho_scale=height*max(1,w/h)
    scene.render.resolution_x=w;scene.render.resolution_y=h
    scene.render.resolution_percentage=100
    scene.render.filepath=str(root/'tmp'/name)+'.png'
    bpy.ops.render.render(write_still=True)
def joinpics(names,out):
    a=[]
    for nm in names:
        im=bpy.data.images.load(str(root/('tmp/'+nm+'.png')),check_existing=False)
        p=np.empty(4*im.size[0]*im.size[1],np.float32);im.pixels.foreach_get(p)
        p=p.reshape(im.size[1],im.size[0],4)[::-1]
        a.append(mix(np.array([76,87,92]),p[:,:,:3]*255,p[:,:,3]))
    savepix('tmp/'+out+'.png',np.hstack(a))
render('front',0,1.83,.857,428,920)
render('side',90,1.83,.857,410,920)
render('back',180,1.83,.857,428,920)
render('three',-39,1.83,.857,422,920)
joinpics(['front','side','back','three'],'proof')
for j,angle in enumerate([0,38,90,-90,144]):
    render('head'+str(j),angle,.41,1.54,430,526)
joinpics(['head'+str(j) for j in range(5)],'portrait')
if 'preview' in args:
    names=[]
    for j,(act,fr,angle) in enumerate([('stand',60,-11),('walk',0,79),('walk',9,79),('walk',18,79),('turn',90,0),('bow',37,-64)]):
        activate(act,fr)
        names.append('move'+str(j))
        render(names[-1],angle,1.84,.858,322,704)
    joinpics(names,'actions')
    names=[]
    for j,(act,fr,angle) in enumerate([('turn',45,0),('turn',90,-124),('turn',90,122),('bow',38,-26)]):
        activate(act,fr)
        names.append('test'+str(j))
        render(names[-1],angle,.649,1.422,517,642,.15)
    joinpics(names,'neck_test')
    activate('stand',0)
    names=[]
    for j,angle in enumerate([48,-80,112,-148]):
        names.append('check'+str(j))
        render(names[-1],angle,1.05,1.207,490,790,.17)
    joinpics(names,'arms')
def distance():
    activate('stand',0)
    camdata.type='PERSP';camdata.lens=39
    names=[]
    for j,(angle,distance,focus) in enumerate([(20,1.5,1.2),(-146,1.5,1.22),(30,4,.97),(168,14,1.0)]):
        a=math.radians(angle)
        cam.location=(sin(a)*distance,-cos(a)*distance,1.58)
        cam.rotation_euler=(Vector((0,0,focus))-cam.location).to_track_quat('-Z','Y').to_euler()
        w,h=430,660
        scene.render.resolution_x=w;scene.render.resolution_y=h
        scene.cycles.samples=5
        names.append('player'+str(j))
        scene.render.filepath=str(root/'tmp'/names[-1])+'.png'
        bpy.ops.render.render(write_still=True)
    joinpics(names,'distance')
    camdata.type='ORTHO'
if 'preview' in args:distance()
if 'preview' not in args:module('sheet')
if 'hands' in args:
    activate('stand',0)
    names=[]
    for j,(side,a) in enumerate([(1,10),(1,72),(1,126),(-1,-64),(-1,-23)]):
        names.append('hand'+str(j))
        render(names[-1],a,.269,.862,298,532,0,(side*.194,-.082))
    joinpics(names,'fingers')
