# Arrange linked mesh instances in an orthographic contact sheet. The only
# radiance in the scene is the texture. No ground, lamps or world lighting.
for ob in objs.values():ob.hide_render=True
scene.world=bpy.data.worlds.new('Void')
scene.world.color=(0,0,0)
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=3
scene.cycles.use_denoising=False;scene.cycles.transparent_max_bounces=16
scene.render.film_transparent=True
scene.view_settings.view_transform='Standard'
cam=bpy.data.objects.new('Proof',bpy.data.cameras.new('Proof'));scene.collection.objects.link(cam)
cam.data.type='ORTHO';cam.location=(0,0,60);scene.camera=cam
def proof(views,cols,ww,hh,name):
    rows=ceil(len(views)/cols);w=cols*ww;h=rows*hh
    cam.data.ortho_scale=max(w,h)/100
    scene.render.resolution_percentage=100;scene.render.resolution_x=w;scene.render.resolution_y=h
    placed=[]
    for i,(nm,az,el,fill) in enumerate(views):
        ob=objs[nm];az=radians(az);el=radians(el)
        M=Vector((sin(az)*cos(el),-cos(az)*cos(el),sin(el))).to_track_quat('Z','Y').to_matrix().transposed()
        verts=np.array([M@v.co for v in ob.data.vertices]);a=verts.min(0);b=verts.max(0)
        scale=min(ww/(b[0]-a[0]),hh/(b[1]-a[1]))*fill/100
        xy=Vector((((i%cols+.5)*ww-w*.5)/100,(h*.5-(i//cols+.5)*hh)/100,0))-Vector((a+b)*.5)*scale
        inst=bpy.data.objects.new('view',ob.data);scene.collection.objects.link(inst)
        inst.matrix_world=Matrix.Translation(xy)@(M.to_4x4()@Matrix.Scale(scale,4));placed.append(inst)
    scene.render.filepath=str(root/('tmp/'+name+'.png'));bpy.ops.render.render(write_still=True)
    for inst in placed:bpy.data.objects.remove(inst,do_unlink=True)

def studio():
    setup(True)
    scene.world.color=(.37,.417,.51)
    scene.cycles.max_bounces=2;scene.cycles.diffuse_bounces=1
    scene.cycles.samples=12;scene.cycles.use_denoising=True
    scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.085
    for direction,color,strength,radius in [((-4,5,5),(1,.852,.691),2.75,.44),((4,3,-2),(.77,.86,1),2.28,.54),((1,-2,3),(.85,.92,1),.7,.78)]:
        light=bpy.data.lights.new('Softbox','SUN');light.energy=strength
        light.color=color;light.angle=radius
        lamp=bpy.data.objects.new('Key',light);scene.collection.objects.link(lamp)
        lamp.rotation_euler=(-Vector(direction)).to_track_quat('-Z','Y').to_euler()
if 'quick' in args:
    selection=[o for o in objs if o in args] or list(objs)
    if 'lit' in args:studio()
    proof([(nm,a,e,f) for nm in selection for a,e,f in [(47,16,.93),(-128,9,.93),(90,1,.93),(0,0,.90),(180,1,.90),(-90,1,.29)]],3,520,305,'proof')
if 'quick' not in args and 'audit' not in args and 'close' not in args:
    definitions=[
        ('van-police',52,13,-124,10,83,2),('truck-robbers',50,12,-122,10,85,2),
        ('car-wreck',53,16,-122,13,-84,4),('gate',23,9,-146,12,0,0),
        ('fence',18,8,-143,12,-7,1),('booth',34,10,-147,8,0,1),
        ('lamp',16,-5,-158,6,3,1),('lamp-work',31,9,-138,6,-7,1),
        ('barrier-arm',28,15,-151,9,0,1),('scrub',46,14,-136,19,4,0),
        ('rock-a',32,10,-143,16,-16,2),('rock-b',-36,12,155,13,11,3)]
    groups=[]
    for num,(lo,hi,w,h) in enumerate([(0,3,1112,658),(3,5,935,616),(5,8,804,948),(8,12,862,606)]):
        for i in [0,1]:
            views=[]
            for nm,*ang in definitions[lo:hi]:
                angles=[(ang[0],ang[1]),(ang[2],ang[3])] if i else [(ang[4],ang[5])]
                views.extend([(nm,a,b,.913) for a,b in angles])
            groups.append(('sheet%d%s'%(num,'p' if i else 'c'),2 if i else 1,w,h,views))
    def footprint(nm,az,el,fill,w,h):
        ob=objs[nm]
        az=radians(az);el=radians(el)
        M=Vector((sin(az)*cos(el),-cos(az)*cos(el),sin(el))).to_track_quat('Z','Y').to_matrix().transposed()
        verts=np.array([M@v.co for v in ob.data.vertices]);a=verts.min(0);b=verts.max(0)
        scale=min(w/(b[0]-a[0]),h/(b[1]-a[1]))*fill
        flat=[]
        for v in ob.data.vertices:
            p=M@Vector((v.co.x,v.co.y,0))
            flat.append([round(w*.5+(p.x-(a[0]+b[0])*.5)*scale),round(h*.5-(p.y-(a[1]+b[1])*.5)*scale),round(v.co.z*scale,1)])
        return [flat,[list(f.vertices) for f in ob.data.polygons]]
    shadows={};scene.cycles.samples=5
    for pbr in [False,True]:
        if pbr:studio()
        for name,cols,w,h,views in groups:
            if name.endswith('p')!=pbr:continue
            if 'compose' not in args and ('fleet' not in args or name.startswith('sheet0')):proof(views,cols,w,h,name)
            shadows[name]=[footprint(*v,w,h) for v in views] if pbr else []
    json.dump([groups,shadows,stats],open('tmp/board.json','w'),default=float)
    if 'compose' not in args:runfile('close.py')
    subprocess.run([py,'board.py'],check=True)
    subprocess.run([py,'verify.py'],check=True)
if 'close' in args:runfile('close.py')
