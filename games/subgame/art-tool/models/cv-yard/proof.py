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
if 'quick' in args:
    selection=[o for o in objs if o in args] or list(objs)
    proof([(nm,a,e,f) for nm in selection for a,e,f in [(47,16,.93),(-128,9,.93),(90,1,.93),(0,0,.90),(180,1,.90),(-90,1,.29)]],3,520,305,'proof')
if 'quick' not in args and 'audit' not in args:
    groups=[
        ('fleet',2,1520,846,[
            ('van-police',52,13,.912),('van-police',-116,8,.895),
            ('truck-robbers',49,14,.913),('truck-robbers',-115,10,.898),
            ('car-wreck',54,16,.926),('car-wreck',-120,12,.925)]),
        ('entry',4,810,646,[
            ('gate',24,8,.90),('gate',-142,11,.87),('fence',19,6,.90),('fence',-147,12,.88),
            ('barrier-arm',32,17,.92),('barrier-arm',-158,7,.91),('scrub',34,8,.87),('scrub',-139,18,.87),
            ('rock-a',33,12,.9),('rock-a',-130,16,.90),('rock-b',-49,16,.89),('rock-b',147,11,.90)]),
        ('tower',4,674,930,[
            ('lamp',23,-6,.918),('lamp',-151,5,.912),('lamp-work',26,6,.885),('lamp-work',-151,11,.885)]),
        ('kiosk',2,730,926,[('booth',33,11,.9),('booth',-145,10,.9)])]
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
    shadows={};scene.cycles.samples=6
    for name,cols,w,h,views in groups:
        if name not in args and 'compose' not in args:proof(views,cols,w,h,name)
        shadows[name]=[footprint(*v,w,h) for v in views]
    json.dump([groups,shadows,stats],open('tmp/board.json','w'),default=float)
    if Path('board.py').exists():subprocess.run([py,'board.py'],check=True)
    subprocess.run([py,'verify.py'],check=True)
