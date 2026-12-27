"""Display only assets reloaded from the published files. Standard display, pure emission."""
from mesh import *
from mathutils import Matrix
from mathutils.geometry import tessellate_polygon
def color(rgb):
    return [((v/255+.055)/1.055)**2.4 for v in rgb]+[1.]
def emissive(name,col=None,im=None):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    nt=mat.node_tree
    nt.nodes.clear()
    em=nt.nodes.new('ShaderNodeEmission')
    if im:
        tex=nt.nodes.new('ShaderNodeTexImage')
        tex.image=im
        nt.links.new(tex.outputs[0],em.inputs[0])
    else:em.inputs[0].default_value=color(col)
    out=nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(em.outputs[0],out.inputs[0])
    return mat
def load():
    global sc,cam,models,ink,world
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU';sc.cycles.samples=3
    sc.cycles.use_denoising=False;sc.cycles.max_bounces=0
    sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.film_transparent=False
    sc.render.resolution_percentage=100
    world=bpy.data.worlds.new('Paper')
    sc.world=world
    world.use_nodes=True
    world.node_tree.nodes['Background'].inputs[0].default_value=color([227,220,208])
    cam=bpy.data.objects.new('view',bpy.data.cameras.new('view'))
    cam.data.type='ORTHO';sc.collection.objects.link(cam)
    sc.camera=cam
    models={}
    ink=None
    for name,_,_ in json.loads(Path('tmp/stats.json').read_text()):
        bpy.ops.import_scene.gltf(filepath=str(Path('out',name+'.glb').resolve()),merge_vertices=False)
        obj=bpy.context.selected_objects[0]
        assert obj.type=='MESH'
        if not ink:
            im=next(n.image for n in obj.active_material.node_tree.nodes if n.type=='TEX_IMAGE')
            print('Embedded',im.size[:])
            ink=emissive('print',im=im)
        obj.data.materials.clear()
        obj.data.materials.append(ink)
        models[name[3:]]=obj.data
        bpy.data.objects.remove(obj,do_unlink=True)
def clear():
    for ob in list(sc.objects):
        if ob!=cam:bpy.data.objects.remove(ob,do_unlink=True)
def place(name,loc=(0,0,0),yaw=0,size=1):
    obj=bpy.data.objects.new('part',models[name])
    sc.collection.objects.link(obj)
    obj.location=loc;obj.rotation_euler.z=radians(yaw)
    obj.scale=(size,)*3
    return obj
def render(path,w,h,samples=3):
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.cycles.samples=samples
    sc.render.filepath=str(Path('tmp',path+'.png').resolve())
    bpy.ops.render.render(write_still=True)
def display(path,items,cols,angles,width=360,height=218):
    clear();cam.data.type='ORTHO'
    cam.matrix_world=Matrix.Translation((0,0,10))
    ncols=cols*len(angles)
    rows=ceil(len(items)/cols)
    cam.data.ortho_scale=max(rows,ncols*width/height)
    for i,name in enumerate(items):
        for j,(yaw,elev) in enumerate(angles):
            ob=place(name)
            rot=Matrix.Rotation(radians(elev-90),4,'X')@Matrix.Rotation(radians(yaw),4,'Z')
            points=np.array([rot@v.co for v in ob.data.vertices])
            lo=points.min(0);hi=points.max(0)
            unit=min(.9*width/height/(hi[0]-lo[0]),.86/(hi[1]-lo[1]))
            mid=((i%cols*len(angles)+j+.5-ncols/2)*width/height,rows/2-(i//cols+.5),0)
            ob.matrix_world=Matrix.Translation(mid)@Matrix.Scale(unit,4)@Matrix.Translation(-(hi+lo)/2)@rot
    render(path,ncols*width,rows*height,3)

def prop(pts,faces,mat,uv=None):
    mesh=bpy.data.meshes.new('scale study')
    mesh.from_pydata(pts,[],faces);mesh.update()
    mesh.materials.append(mat)
    if uv is not None:
        layer=mesh.uv_layers.new()
        for i,p in enumerate(uv):layer.data[i].uv=(p[0]/1024,1-p[1]/1024)
    ob=bpy.data.objects.new('scale study',mesh)
    sc.collection.objects.link(ob)
    return ob
def floor():
    prop([(-85,-18,0),(85,-18,0),(85,85,0),(-85,85,0)],[(0,1,2,3)],emissive('loam',[157,144,132]))
def man(x,y):
    # A paper scale silhouette for the plate, 180cm in his boots.
    outline=[(-8,155),(-9,160),(-12,158),(-11,164),(-10,167),(-14,164),(-10,171),(-12,172),(-8,173),(-9,177),(-5,176),(-4,179),(-1,178),(3,180),(5,177),(9,177),(8,175),(13,172),(10,172),(13,167),(10,168),(11,160),(9,162),(8,154),(17,152),(19,148),(19,145),(24,142),(28,135),(27,129),(29,122),(28,119),(31,110),(32,108),(32,103),(35,96),(34,94),(37,87),(36,81),(34,80),(34,78),(30,78),(28,81),(28,85),(26,86),(27,92),(25,98),(22,101),(22,107),(19,115),(18,122),(16,114),(17,108),(19,103),(18,101),(21,96),(21,92),(26,83),(24,84),(24,77),(21,78),(19,74),(20,70),(17,72),(20,58),(18,54),(21,50),(19,48),(22,40),(21,35),(22,28),(19,25),(21,20),(19,18),(20,11),(24,7),(27,5),(27,1),(23,0),(13,0),(9,1),(8,6),(9,11),(7,16),(7,22),(4,32),(5,36),(3,43),(4,52),(2,61),(-1,68),(-5,54),(-5,50),(-7,45),(-6,41),(-7,37),(-7,31),(-10,20),(-10,16),(-12,13),(-11,8),(-12,1),(-16,0),(-29,0),(-29,4),(-23,9),(-21,14),(-22,20),(-20,27),(-22,29),(-21,41),(-19,47),(-22,53),(-20,57),(-18,69),(-23,67),(-22,74),(-26,73),(-24,83),(-28,81),(-24,93),(-20,102),(-18,114),(-21,121),(-22,113),(-25,106),(-24,101),(-27,96),(-28,90),(-27,85),(-29,82),(-30,78),(-35,79),(-37,84),(-38,88),(-36,94),(-35,104),(-32,111),(-33,115),(-30,123),(-33,125),(-31,132),(-33,130),(-31,140),(-26,144),(-21,146),(-22,149),(-23,154),(-15,154)]
    # A small oval of contact wash, confined to the silhouette's stance.
    p=[(x,y,.002)]
    f=[]
    uv=[]
    for k in range(1,6):
        for j,a in enumerate(arc(24)):
            p.append((x+.495*k/5*cos(a),y+.212*k/5*sin(a),.002))
            b=1+(k-1)*24+j
            c=1+(k-1)*24+(j+1)%24
            f.append((0,b,c) if k==1 else (b-24,c-24,c,b))
    shadow=prop(p,f,emissive('footprint',[125,108,95]))
    attr=shadow.data.color_attributes.new('contact','FLOAT_COLOR','POINT')
    for ix in range(len(p)):
        t=min(1,((ix-1)//24+1)/5)
        col=np.array([157,144,132])-(1-t)**1.2*np.array([69,64,59])
        attr.data[ix].color=color(col)
    nt=shadow.active_material.node_tree
    vc=nt.nodes.new('ShaderNodeVertexColor');vc.layer_name='contact'
    nt.links.new(vc.outputs[0],next(n for n in nt.nodes if n.type=='EMISSION').inputs[0])
    pts=[(x+a*.00925,y,b*.01) for a,b in outline]
    prop(pts,[tuple(range(len(pts)))],emissive('scale',[41,36,33]))
def look(x,y,z,tilt,fov):
    cam.data.type='PERSP';cam.data.sensor_fit='HORIZONTAL'
    cam.data.lens=cam.data.sensor_width*.5/tan(radians(fov)/2)
    cam.rotation_euler=(radians(90-tilt),0,0);cam.location=(x,y,z)
    world.node_tree.nodes['Background'].inputs[0].default_value=color([224,214,200])
def field():
    clear();floor()
    look(0,-6.45,3.22,19,58)
    man(-1.53,-.67)
    place('nest-large',(.65,.45,0),-15)
    place('nest-small',(2.25,1.95,0),40)
    place('mound',(-3.67,20.19,0),58)
    # Clumps follow a meander leading to the far patch of live ground.
    groups=[(-2.52,-2.64,4),(-1.68,-1.82,2),(.29,-1.61,2),(1.94,-1.48,2),
        (-3.65,1.74,4),(-3.92,1.44,1),(-.86,1.49,1),(3.66,.43,3),(2.84,-.17,2),
        (-.71,2.97,2),(1.3,2.69,1),(-1.76,5.52,3),(3.94,4.31,3),(-.4,5.99,1),
        (-4.92,5.12,2),(-5.95,7.51,5),(2.46,7.21,3),(5.48,6.8,2),(-.9,10.37,3),
        (-5.06,11.57,1),(-6.11,13.34,4),(4.12,12.03,3),(5.8,11.5,1),
        (7.28,15.03,4),(-.81,16.5,3),(1.93,16.91,1),(-8.42,19.92,4),(-5.7,19.22,2),
        (-2.09,21.41,2),(6.52,23.94,3),(-6.5,28,3),(-.7,34,4)]
    for i,(x,y,n) in enumerate(groups):
        for j in range(n):
            scale=[.65,.8,1,.53,.83,.76,.46][(i*17+j*3)%7]
            place('tuft-'+('a' if (i+j)%3==1 else 'b'),(x+.243*j+.11*sin(i+j),y+.23*sin(i+4*j),0),14*sin(i)+j*22+170*(i%2),scale*.85)
    render('field',1600,810,6)
def shaft():
    clear();floor()
    look(0,-4.36,1.95,6.7,76)
    man(-1.17,.31)
    # Nine metres across. Broad folds in the surrounding cut earth, using
    # the clay swatch read out of the embedded atlas.
    pts=[];faces=[];uv=[]
    n=48
    for j,z in enumerate([0,1.32,2.24,3.33,3.22,3.385,5.82,9.9]):
        for i in range(n+1):
            a=pi*(i/n-.5)
            R=[4.5,4.53,4.49,4.5,3.32,3.12,3.55,4.12][j]+.102*sin(8*a+.3*j)+.061*sin(19*a+.65*j)
            pts.append((R*sin(a),R*cos(a),z+.121*sin(6*a+.22*j)))
            if i*j==0:continue
            k=len(pts)-1
            faces.append((k-n-2,k-n-1,k,k-1))
            def p(x,y):
                u=x%24
                v=[995,952,906,964,1005,975,913,963][y]
                return (24+23*min(u,24-u)+10*sin(x*.56+y*1.41),v+5*cos(x*.84+.43*y)+6*sin(x*.31+.67*y))
            uv.extend([p(i-1,j-1),p(i,j-1),p(i,j),p(i-1,j)])
    loam=emissive('cut',im=next(n.image for n in ink.node_tree.nodes if n.type=='TEX_IMAGE'))
    nt=loam.node_tree
    rgb=nt.nodes.new('ShaderNodeMixRGB')
    rgb.inputs[0].default_value=.42
    rgb.inputs[2].default_value=color([205,191,178])
    nt.links.new(next(n for n in nt.nodes if n.type=='TEX_IMAGE').outputs[0],rgb.inputs[1])
    nt.links.new(rgb.outputs[0],next(n for n in nt.nodes if n.type=='EMISSION').inputs[0])
    prop(pts,faces,loam,uv)
    place('footstone',(-2.42,2.18,-.08),26)
    place('footstone',(2.27,2.32,-.15),-16)
    place('root-thick',(.31,4.45,.21),-4)
    for x,z,angle in [(-2.81,3.55,44),(-1.05,3.54,12),(1.776,3.62,-28)]:
        place('root-fine',(x,sqrt(3.82**2-x*x),z),angle)
    for i,(x,y) in enumerate([(-3.34,.72),(-2.89,.364),(-2.72,.62),(-2.56,.72),(-1.96,1.055),(-.36,1.32),(.525,1.41),(1.47,1.26),(1.85,1.04),(2.23,.95),(2.56,.39),(2.71,.77),(2.92,.37)]):
        place('tuft-'+('a' if i%3==2 else 'b'),(x,y,0),i*169,.64+.18*sin(i*7))
    render('shaft',1600,810,6)

def distance():
    clear();floor()
    look(0,-15,2.28,6,44)
    for i,kind in enumerate(['nest-large','nest-middle','nest-small','mound']):
        for j,d in enumerate([15,44,46]):
            place(kind+('-far' if j==2 else ''),((i-1.5)*2.64+(1.2 if j==2 else 0),d-15,0),15)
    render('distance',1200,312,5)

def catalogue():
    load()
    for i in range(2):
        items=list(models)[i*12:i*12+12]
        # Repeat angles and framing for both levels of detail.
        display('catalogue'+str(i),items,3,[(-19,23),(141,39)],400,295)
    for i in range(6):
        display('check'+str(i),list(models)[i*4:i*4+4],1,[(0,19),(90,11),(180,24),(-45,46)],349,212)
    field()
    shaft()
    distance()
    clear();floor()
    look(0,-45,2.72,3.2,37)
    for i,key in enumerate(['nest-large','nest-middle','nest-small','mound','tuft-a','tuft-b','root-thick','root-fine','lampfoot','sunklead-a','sunklead-b','footstone']):
        x=[-12,-9.5,-7.4,-5.5,-4,-3,-1.9,-.75,.7,2,3,6.3][i]
        place(key,(x,0,1.5 if i==7 else 0),-23)
    render('switchNear',1440,216,8)
    for ob in list(sc.objects):
        for k,me in models.items():
            if ob.data==me:
                ob.data=models[k+'-far']
                break
    render('switchFar',1440,216,8)

def labelled(index):
    clear()
    cam.matrix_world=Matrix.Translation((0,0,15))
    cam.data.type='ORTHO';cam.data.ortho_scale=16
    world.node_tree.nodes['Background'].inputs[0].default_value=color([227,220,208] if not index else [218,210,198])
    pen=emissive('umber',[73,63,55])
    rule=emissive('silver',[169,157,141])
    for i,name in enumerate(list(models)[12*index:12*(index+1)]):
        x=(i%3-1)*5.26
        y=(1.5-i//3)*2.52
        for j,(yaw,elev) in enumerate([(-16,22),(145,36)]):
            if name.startswith('root'):elev=[4,12][j]
            if name.startswith('mound'):yaw=[3,153][j];elev=[14,29][j]
            if name.startswith('tuft'):yaw=[1,163][j];elev=[7,22][j]
            if name.startswith('sunklead-b'):yaw=[-7,161][j];elev=[11,25][j]
            if name.startswith('lampfoot'):yaw=[18,-160][j]
            ob=place(name)
            rot=Matrix.Rotation(radians(elev-90),4,'X')@Matrix.Rotation(radians(yaw),4,'Z')
            pts=np.array([rot@v.co for v in ob.data.vertices])
            lo=pts.min(0);hi=pts.max(0)
            s=min(2.37/(hi[0]-lo[0]),1.82/(hi[1]-lo[1]))
            c=(x+(j-.5)*2.54,y+.205,0)
            ob.matrix_world=Matrix.Translation(c)@Matrix.Scale(s,4)@Matrix.Translation(-(hi+lo)/2)@rot
        text=bpy.data.curves.new('type','FONT')
        text.body='sw-'+name
        text.size=.245;text.align_x='CENTER';text.align_y='CENTER';text.space_character=1.075
        text.materials.append(pen)
        letter=bpy.data.objects.new('label',text)
        sc.collection.objects.link(letter)
        letter.location=(x,y-.959,1)
        bpy.context.view_layer.update()
        for a,b in [(-2.385,-letter.dimensions.x/2-.17),(letter.dimensions.x/2+.17,2.385)]:
            prop([(x+dx,y-.96+dy,1) for dx,dy in [(a,0),(a,.01),(b,.01),(b,0)]],[(0,1,2,3)],rule)
    render('label'+str(index),1600,1032,10)

def assemble():
    # The mesh studies and scenes have already been rendered from imported GLBs.
    # Stack the four RGB plates with their original display values.
    import zlib
    parts=[]
    for p in ['field','shaft','label0','label1']:
        im=bpy.data.images.load(str(Path('tmp',p+'.png').resolve()),check_existing=False)
        im.colorspace_settings.name='Non-Color'
        w,h=im.size
        assert w==1600
        buf=np.empty(w*h*4,dtype='f')
        im.pixels.foreach_get(buf)
        bpy.data.images.remove(im)
        if parts:parts.append(np.full((3,w,3),[90,80,70],np.uint8))
        parts.append(np.rint(buf.reshape(h,w,4)[::-1,:,:3]*255).astype('uint8'))
    rgb=np.vstack(parts)
    def chunk(key,b):return struct.pack('>I',len(b))+key+b+struct.pack('>I',zlib.crc32(key+b))
    packed=zlib.compress(b''.join(b'\0'+r.tobytes() for r in rgb),7)
    Path('out/sheet.png').write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,len(rgb),8,2,0,0,0))+chunk(b'sRGB',bytes([0]))+chunk(b'IDAT',packed)+chunk(b'IEND',b''))
