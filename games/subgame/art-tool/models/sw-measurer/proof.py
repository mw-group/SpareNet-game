from mathutils import Vector
def player(path,distance=2.5,angle=0):
    objects=[]
    for m in allm[:3]:
        me=m.me.copy()
        p=moving(m,anim('talk',0))
        me.vertices.foreach_set('co',(p*[.001,-.001,.001]).astype('f').ravel())
        me.update()
        ob=bpy.data.objects.new('meeting',me)
        scene.collection.objects.link(ob)
        objects.append(ob)
    cam=scene.camera
    cam.location=(sin(angle)*distance,-cos(angle)*distance,1.6)
    cam.rotation_euler=(Vector((0,-.28,.46))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.type='PERSP';cam.data.lens=60
    scene.render.resolution_x=1080;scene.render.resolution_y=1248
    scene.cycles.samples=5
    scene.render.filepath=os.path.abspath('tmp/'+path+'.png')
    bpy.ops.render.render(write_still=True)
    for ob in objects:bpy.data.objects.remove(ob,do_unlink=True)
    cam.data.type='ORTHO';cam.location=(0,-8,0);cam.rotation_euler=(pi/2,0,0)
def proof():
    player('player')
    player('far',5.)
    player('away',5.,-.92)
    # Render separately for close crops, together for the animation strips.
    for tag,a,e,size,c in [('hero',-13,11,986,v(-18,179,465)),('turn',-76,13,1370,v(0,250,486)),('back',-171,9,1030,v(-5,160,520))]:
        mosaic(tag,[('talk',0,a,e,size,c)],1,1250,1530,0,5)
    mosaic('portrait',[('talk',0,-11,15,340,v(30,307,897))],1,1140,1024,0,6)
    mosaic('sight',[('pull',31,-27,12,1130,v(0,210,459))],1,795,878,0,4)
    mosaic('packet',[('talk',0,-27,18,480,v(-63,207,500))],1,867,706,0,4)
    mosaic('yarn',[('talk',0,90,90,2050,v(0,1000,30),1),('talk',0,-90,9,2050,v(0,1000,34),1)],1,2240,120,0,6)
    mosaic('knot',[('talk',0,-90,29,242,v(0,1000,36),1)],1,796,396,0,6)
    mosaic('press',[('stay',42,32,24,345,v(0,410,113))],1,780,660,0,5)
    seq=dict(stay=[3,21,32,45,76,100,125,151],talk=[0,16,32,52,62,72,88,103],pull=[0,10,16,21,29,39,49,59],flinch=[0,4,7,11,16,21,27,32])
    for n,ts in seq.items():
        a,e={'stay':(-25,22),'talk':(8,11),'pull':(-30,15),'flinch':(22,9)}[n]
        mosaic(n,[(n,t,a,e,1180,v(0,180,452)) for t in ts],8,400,500,0,4)
    import json
    json.dump(seq,open('tmp/frames.json','w'))
    external('sheet.py',str(sum(len(m.faces) for m in allm[:3])))
proof()
