import bmesh
from mathutils import Matrix
def emission(name,color=None):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    g=mat.node_tree
    g.nodes.clear()
    e=g.nodes.new('ShaderNodeEmission')
    output=g.nodes.new('ShaderNodeOutputMaterial')
    g.links.new(e.outputs[0],output.inputs['Surface'])
    if color is None:
        tex=g.nodes.new('ShaderNodeTexImage')
        tex.image=img
        g.links.new(tex.outputs[0],e.inputs[0])
    else:e.inputs[0].default_value=(*color,1)
    return mat
materials={m:emission(m) for m in sorted(set(p.mat for M in assets.values() for p in M.parts))}
for name,M in assets.items():
    for mat in dict.fromkeys(p.mat for p in M.parts):
        mesh=bpy.data.meshes.new(name+' '+mat)
        points=[];faces=[];tex=[]
        for p in M.parts:
            if p.mat!=mat:continue
            for f,uv in zip(p.fs,p.uv):
                faces.append([i+len(points) for i in f])
                key=p.key
                if isinstance(uv,tuple):key,uv=uv
                tex.extend([atlas_uv(key,s) for s in uv])
            points.extend(p.pos)
        # Join matching ring boundaries before splitting vertices at the UVs in glTF.
        ids={}; vs=[]
        def join(i):
            pos=tuple(points[i])
            if pos not in ids:ids[pos]=len(vs);vs.append(points[i])
            return ids[pos]
        faces=[[join(i) for i in f] for f in faces]
        mesh.from_pydata(vs,[],faces)
        assert not mesh.validate()
        layer=mesh.uv_layers.new()
        for i,t in enumerate(tex):layer.data[i].uv=t
        mesh.update()
        mesh.shade_smooth()
        mesh.materials.append(materials[mat])
        M.objs.append(mesh)
if Path('export.py').exists():exec(Path('export.py').read_text())
scene.render.engine='CYCLES'
scene.cycles.samples=3
scene.cycles.use_denoising=False
scene.render.film_transparent=True
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGBA'
scene.render.filter_size=1.15
def link(data):
    o=bpy.data.objects.new(data.name,data)
    scene.collection.objects.link(o)
    return o
def start(w,h):
    global W,H,cam
    W,H=w,h
    for o in list(scene.objects):bpy.data.objects.remove(o,do_unlink=True)
    cam=link(bpy.data.cameras.new('ortho'))
    scene.camera=cam
    cam.location=(0,-5000,0)
    cam.rotation_euler=(pi*.5,0,0)
    cam.data.type='ORTHO'
    cam.data.ortho_scale=max(w,h)
    cam.data.clip_end=10000
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    mesh=bpy.data.meshes.new('backdrop')
    mesh.from_pydata([[-w,2000,-h],[w,2000,-h],[w,2000,h],[-w,2000,h]],[],[[0,1,2,3]])
    mesh.materials.append(emission('paper',(.94,.812,.71)))
    link(mesh)
def place(name,x,y,w,h,angle,el=13,limit=4000):
    ms=[]
    for mesh in assets[name].objs:
        me=mesh.copy()
        bm=bmesh.new();bm.from_mesh(me)
        bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],dist=.00001,plane_co=(0,0,0),plane_no=(0,0,1),clear_inner=True)
        bm.to_mesh(me);bm.free()
        me.transform(Matrix.Rotation(el*pi/180,4,'X')@Matrix.Rotation(angle*pi/180,4,'Z'))
        ms.append(me)
    ps=np.array([tuple(v.co) for me in ms for v in me.vertices])
    lo,hi=ps.min(0),ps.max(0)
    scale=min(w/(hi-lo)[0],h/(hi-lo)[2],limit)
    cx,cy,cz=(lo+hi)*.5
    for me in ms:
        o=link(me)
        o.scale=(scale,)*3
        o.location=(x-W/2-cx*scale,0,H/2-y-cz*scale)
    return scale
def render(file):
    if file.startswith('tmp'):
        scene.render.image_settings.file_format='JPEG'
        scene.render.image_settings.quality=88
        file=file[:-3]+'jpg'
    else:scene.render.image_settings.file_format='PNG'
    scene.render.filepath=str(D/file)
    bpy.ops.render.render(write_still=True)
    log('render',file)
if 'views' in args or 'draft' in args:
    start(2100,2156)
    for j,k in enumerate(assets):
        for i,a in enumerate([0,90,180,-90,34,-131]):
            place(k,166+i*326,154+j*308,302,284,a,6 if i<4 else 25)
        place(k,2020,154+j*308,141,128,21,19,48)
    render('tmp/turn.png')
if Path('sheet.py').exists():exec(Path('sheet.py').read_text())
if 'close' in args:
    start(1600,800)
    place('arch',562,382,1062,726,18,15)
    place('lamp',1324,398,446,747,-19,12)
    render('tmp/close.png')
if 'low' in args:
    start(1610,1060)
    for j,name in enumerate(['bench','sledge','fire']):
        for i,a in enumerate([21, -127, 85]):
            place(name,274+i*534,180+j*350,514,328,a,25+10*j)
    render('tmp/low.png')
if 'cloth' in args:
    start(1230,650)
    place('flag',259,328,455,611,15,12)
    place('flag',678,342,324,486,-148,13)
    place('arch',1044,327,300,502,90,1)
    render('tmp/white.png')
