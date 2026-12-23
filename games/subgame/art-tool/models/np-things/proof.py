# Unlit proofs. Rotate instances into the orthographic camera's image plane.
for obj in list(scene.objects): obj.hide_render=True
def emit(m,c=None):
    nodes=m.node_tree.nodes
    e=nodes.new('ShaderNodeEmission')
    if c:e.inputs[0].default_value=(*c,1)
    else:m.node_tree.links.new(nodes.get('Image Texture').outputs[0],e.inputs[0])
    m.node_tree.links.new(e.outputs[0],nodes.get('Material Output').inputs[0])
    return m
for m in mats:emit(m)
def swatch(name,hex):
    m=bpy.data.materials.new(name);m.use_nodes=True
    return emit(m,tuple(((int(hex[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4)))
paper=swatch('Stone','c9bdb0');card=swatch('Calico','dfd6c7');dark=swatch('Fir','273c36');ochre=swatch('Line','ae7c47');silk=swatch('Thread','f7e5c0');chalk=swatch('Mark','9f7141')
cam=bpy.data.cameras.new('proof');cam.type='ORTHO';cam.clip_end=32000;cam.clip_start=.1
scene.camera=bpy.data.objects.new('proof',cam);scene.collection.objects.link(scene.camera)
scene.render.engine='CYCLES';scene.cycles.samples=4;scene.cycles.max_bounces=0;scene.cycles.use_denoising=False
scene.render.image_settings.file_format='PNG';scene.render.resolution_percentage=100
scene.render.film_transparent=False
scene.world=bpy.data.worlds.new('ground');scene.world.color=(.58,.51,.44)
display=[]
def start(w,h):
    for ob in display: bpy.data.objects.remove(ob,do_unlink=True)
    display.clear()
    scene.render.resolution_x=w;scene.render.resolution_y=h;cam.ortho_scale=max(w,h)
    scene.camera.location=(w*.5,-h*.5,8000)
    rect(0,0,w,h,paper,-3000)
def place(data,x,y,z,mat):
    obj=bpy.data.objects.new('proof',data);scene.collection.objects.link(obj)
    obj.location=(x,-y,z)
    if mat:data.materials.append(mat)
    display.append(obj)
    return obj
def rect(x,y,w,h,mat,z=-2200):
    data=bpy.data.meshes.new('card')
    data.from_pydata([(0,0,0),(w,0,0),(w,-h,0),(0,-h,0)],[],[[0,3,2,1]])
    place(data,x,y,z,mat)
def label(x,y,msg,size,mat,space=1,align='LEFT'):
    data=bpy.data.curves.new("plate",'FONT')
    data.body=msg;data.size=size;data.space_character=space;data.align_x=align;data.align_y='CENTER'
    place(data,x,y,2200,mat)
def show(name,x,y,w,h,az,el,roll=0,scale=None):
    items=[models['np-'+s] for s in name.split('+')]
    rot=Matrix.Rotation(math.radians(roll),4,'Z') @ Matrix.Rotation(math.radians(el-90),4,'X') @ Matrix.Rotation(math.radians(-az),4,'Z')
    pts=np.concatenate([A(m.v) for m in items])@A(rot)[:3,:3].T*.001
    dims=np.ptp(pts,axis=0)
    if not scale:scale=min(w/dims[0],h/dims[1])
    shift=Vector((x,-y,0))-Vector((pts.max(0)+pts.min(0))*.5)*scale
    for item in items:
        for obj in item.objects:
            copy=place(obj.data,0,0,0,None)
            copy.matrix_world=Matrix.Translation(shift) @ rot @ Matrix.Scale(scale,4)
def render(path):
    scene.render.filepath=str(root/path)
    bpy.ops.render.render(write_still=True)
names=[m[3:] for m in models]
if 'test' in args or 'check' in args:
    tests=names if 'only' not in args else args[args.index('only')+1:]
    for idx in range(0,len(tests),5):
        group=tests[idx:idx+5]
        start(2100,368*len(group))
        for j,name in enumerate(group):
            for i,(az,el) in enumerate([(0,5),(90,6),(180,14),(-90,12),(36,36),(-16,83)]):
                show(name,175+i*350,174+368*j,328,312,az,el)
            label(15,346+368*j,name,19,dark)
        render('tmp/views%d.png'%idx)
    start(1560,800)
    for j,name in enumerate(names):
        show(name,110+j%7*220,135+j//7*234,208,202,27,35,scale=750)
        show(name,110+j%7*220,560+j//7*125,208,120,-28,25,scale=96)
    render('tmp/range.png')
if 'test' not in args:
    include('catalog.py')
