# Import the files themselves and view the pieces together in perspective.
for ob in list(scene.objects):
    if ob!=cam:bpy.data.objects.remove(ob,do_unlink=True)
loaded={}
for key,group in models.items():
    before=set(scene.objects)
    path=ROOT/('out/np-'+key+'.glb')
    bpy.ops.import_scene.gltf(filepath=str(path))
    current=list(set(scene.objects)-before)
    assert len(current)==(2 if key in ['piano','entrance','lift'] else 1)
    if key in ['piano','entrance','lift']:
        assert {'piano':'lid','entrance':'bolt','lift':'shade'}[key] in [o.name for o in current]
    for o in current:
        o.hide_render=True
        print('Round trip',o.name,tuple(o.location),len(o.data.polygons))
        assert o.data.uv_layers.active is not None and not o.data.color_attributes
        assert o.type=='MESH'
    loaded[key]=current
stage=[]
def display(name,x,y,z=0,angle=0,fold=1):
    world=Matrix.Translation((x,y,z))@Matrix.Rotation(angle*pi/180,4,'Z')@Matrix.Diagonal((fold,1,1,1))
    for o in loaded[name]:
        obj=place(bpy.data.objects.new(name,o.data))
        obj.matrix_world=world@o.matrix_world
def photo(camera,target,file,lens):
    camdata.type='PERSP';camdata.lens=lens
    cam.location=camera
    cam.rotation_euler=(Vector(target)-Vector(camera)).to_track_quat('-Z','Y').to_euler()
    draw(file)
layout(1500,1000)
scene.cycles.samples=5
display('dine',0,0)
display('setting',0,-.31,.76)
display('candle',0,.035,.76)
display('diner',-.075,.858)
display('diner',.868,.04, -0.0,-90)
display('piano',-1.01,1.96,0,12)
display('stool',-.883,1.24)
display('side',1.01,2.36)
photo((-.57,-1.16,1.47),(0,.32,.79),'tmp/dining',37)
layout(1500,1000)
display('lift',0,0)
display('gate',-.75,-.856,.063,0,.2)
display('cart',-1.42,-.865,0,-21)
display('easel',1.403,-.843,0,12)
display('door2',1.986,-.12)
photo((.53,-3.5,1.52),(.033,-.1,1.26),'tmp/landing',29)
