import bpy,math,bmesh
from mathutils import Vector,Matrix
from math import sin,cos,pi,radians
def emit(name,image=None,rgb=None):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    tree=mat.node_tree
    tree.nodes.clear()
    out=tree.nodes.new('ShaderNodeOutputMaterial')
    e=tree.nodes.new('ShaderNodeEmission')
    tree.links.new(e.outputs[0],out.inputs[0])
    if image:
        tex=tree.nodes.new('ShaderNodeTexImage')
        tex.image=image
        tree.links.new(tex.outputs['Color'],e.inputs[0])
    else:e.inputs[0].default_value=(*rgb,1)
    return mat

def setup(s,W,H,bg=(.55,.628,.815),samples=6):
    for ob in list(s.collection.objects):
        s.collection.objects.unlink(ob)
    s.world=bpy.data.worlds.new('Powder')
    s.world.use_nodes=True
    s.world.node_tree.nodes.get('Background').inputs[0].default_value=(*bg,1)
    s.render.engine='CYCLES'
    s.cycles.device='CPU'
    s.cycles.samples=samples
    s.cycles.use_denoising=False
    s.cycles.max_bounces=0
    s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=W,H,100
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    cam=bpy.data.cameras.new('Proof')
    cam.type='ORTHO'
    cam.ortho_scale=max(W,H)/100
    c=bpy.data.objects.new('Proof',cam)
    c.location=(W/200,-50,-H/200)
    c.rotation_euler.x=pi/2
    s.collection.objects.link(c)
    s.camera=c
    cam.clip_end=180
def proof(s,ob,x,y,t,az=0,el=7):
    tmp=ob.copy()
    tmp.data=ob.data.copy()
    bm=bmesh.new()
    bm.from_mesh(tmp.data)
    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.00001,plane_co=(0,0,-.001),plane_no=(0,0,1),clear_inner=True)
    bm.to_mesh(tmp.data)
    bm.free()
    rot=Matrix.Rotation(radians(el),4,'X')@Matrix.Rotation(-radians(az),4,'Z')
    tmp.matrix_world=Matrix.Translation((x/100,0,-y/100))@rot@Matrix.Scale(t/100,4)
    s.collection.objects.link(tmp)
    return tmp
def render(s,path):
    s.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)
def turn(s,objs,path):
    n=len(objs)
    setup(s,1640,n*420)
    for i,o in enumerate(objs):
        h=max(v.co.z for v in o.data.vertices)
        w=max(v.co.x for v in o.data.vertices)-min(v.co.x for v in o.data.vertices)
        scale=min(366/h,284/w)
        for j,angle in enumerate([0,90,180,270,38]):
            proof(s,o,j*302+156,420*i+204+scale*h*.49,scale,angle,[4,8,5,9,24][j])
        proof(s,o,1573,420*i+260,16,23,16)
    render(s,path)

def label(s,x,y,text,points,ink,spacing=1,weight=0,align='CENTER'):
    c=bpy.data.curves.new('Catalog','FONT')
    c.body=text
    c.align_x=align
    c.align_y='CENTER'
    c.size=points/100
    c.space_character=spacing
    c.offset=weight/100
    c.resolution_u=12
    c.materials.append(ink)
    obj=bpy.data.objects.new(text,c)
    obj.rotation_euler[0]=pi/2
    obj.location=(x/100,-10,-y/100)
    s.collection.objects.link(obj)

def sheet(s,obs,path):
    import numpy as np
    W,H=1600,2112
    setup(s,W,H,samples=12)
    ink=emit('Petrol',rgb=(.032,.108,.143))
    weak=emit('Cornflower',rgb=(.095,.212,.32))
    header=120
    layout=[
        # first and second model, baseline, strip end, full sizes, angles
        (0,2,606,706,454,445,-9,149,7,165),
        (1,3,1161,1262,407,432,-13,157,-4,-147),
        (4,5,1630,1730,345,248,-12,153,7,-147),
        (6,7,1999,2112,191,191,-23,141,9,149)]
    # A studio sweep with a painted contact shadow at each footprint. The
    # plate and labels are only in the presentation scene.
    px=np.full((H,W,3),[250,239,223],dtype='f')
    rng=np.random.default_rng(42)
    label(s,88,56,'Honeydrift',68,ink,.986,.79,'LEFT')
    label(s,1543,51,'WINTER MEADOW',27,ink,1.22,.52,'RIGHT')
    label(s,1542,83,'Unlit models     /     Front and rear views',23,weak,1,.08,'RIGHT')
    def star(x,y,r,color=(255,252,226)):
        x=int(x)
        y=int(y)
        yy,xx=np.ogrid[-r:r+1,-r:r+1]
        block=px[y-r:y+r+1,x-r:x+r+1]
        alpha=np.clip((1-np.sqrt(abs(.85*yy/r))-np.sqrt(abs(1.28*xx/r)))*r,0,1)[...,None]
        block+=(color-block)*alpha
    star(51,55,26,(242,116,56))
    star(68,31,9,(247,168,72))
    star(32,77,7,(247,168,72))
    for row,(i1,i2,base,bottom,h1,h2,a1,a2,a3,a4) in enumerate(layout):
        y,x=np.ogrid[header:bottom,0:W]
        y=y.astype('f')
        x=x.astype('f')
        value=np.clip((y-header)/(base-header),0,1)
        value=value*value
        src=np.array([169,187,228],dtype='f')
        dest=np.array([255,228,216],dtype='f')
        bg=src+(dest-src)*(.12+.88*value[...,None])
        bg=bg+np.cos((x-340)*pi/400)[...,None]*[4.3,4.1,2.9]+0*y[...,None]
        for j in range(2):
            # A pair of distant snow banks
            horizon=base-(51 if j==0 else 25)+6*np.cos(x/153+row)+10*np.cos(x/249+2*j)
            t=np.clip(.5+(y-horizon)/6,0,1)[...,None]
            ground=(np.array([235,223,237]) if j==0 else np.array([253,241,226]))
            col=ground+[10,11,7]*np.exp(-((y-horizon)/35)**2)[...,None]
            if j:col=col-[12,9,0]*np.exp(-((y-horizon-32)/32)**2)[...,None]
            bg+=(col-bg)*t
        for j,(idx,hh,angles) in enumerate([(i1,h1,(a1,a2)),(i2,h2,(a3,a4))]):
            o=obs[idx]
            height=max(v.co.z for v in o.data.vertices)
            width=max(v.co.x for v in o.data.vertices)-min(v.co.x for v in o.data.vertices)
            cx=408+j*784
            ty=bottom-46
            label(s,cx,ty,o.name.split(".")[0],34,ink,1.048,.63)
            tint=np.array([140,160,208])
            for off,angle in zip((-176,176),angles):
                xx=cx+off
                el=(8 if idx<5 else 14) if off<0 else (19 if idx<5 else 25)
                if idx==6:el+=4
                yy=base-(0 if idx<5 else 24 if off<0 else 42)
                scale=hh/height
                proof(s,o,xx,yy,scale,angle,el)
                ww=width*scale
                r=ww*([.239,.22,.222,.18,.13,.423,.481,.489][idx])
                rise=r*sin(radians(el))
                f=np.exp(-((x-xx-r*.13)/(1.02*r))**2-((y-yy)/(.8*rise+8))**2)
                g=np.exp(-((x-xx+r*.02)/(.84*r))**2-((y-yy-rise*.49)/(.5*rise+4))**2)
                bg+=(tint-bg)*np.clip(.67*f+.52*g,0,.98)[...,None]
        px[header:bottom]=bg
        for j in range(36):
            xx=int(rng.uniform(16,W-16))
            yy=int(rng.uniform(header+20,base-72))
            star(xx,yy,int(rng.choice([2,3,3,4,6,9,12])))
        header=bottom
    cells=np.ones((H,W,4),'f')
    cells[:,:,:3]=np.clip((px[::-1]+rng.normal(size=(H,W,1))*.71)/255,0,1)
    img=bpy.data.images.new('Studio sweep',width=W,height=H,alpha=False)
    img.pixels.foreach_set(cells.ravel())
    img.update()
    backdrop=bpy.data.meshes.new('Plate')
    backdrop.from_pydata([(0,9,-H/100),(W/100,9,-H/100),(W/100,9,0),(0,9,0)],[],[(0,1,2,3)])
    backdrop.materials.append(emit('Chalk',img))
    layer=backdrop.uv_layers.new()
    for i,co in enumerate([(0,0),(1,0),(1,1),(0,1)]):layer.data[i].uv=co
    s.collection.objects.link(bpy.data.objects.new('Backdrop',backdrop))
    render(s,path)

def meadow(s,obs,path):
    """A perspective proof with the near props at about 4 m, far trees at 40."""
    setup(s,1520,840,bg=(.54,.631,.884),samples=8)
    cam=s.camera
    cam.data.type='PERSP'
    cam.data.lens=26.5
    cam.location=(0,0,1.59)
    cam.rotation_euler.x=radians(85.7)
    ground=bpy.data.meshes.new('Snow')
    ground.from_pydata([(-32,0,0),(32,0,0),(32,44,0),(-32,44,0)],[],[(0,1,2,3)])
    s.collection.objects.link(bpy.data.objects.new('Snow field',ground))
    placements=[(3,x,40,angle) for x,angle in zip([-24,-15,-9,-3,3,10,16,23],[0,40,160,75,11,139,0,18])]
    placements.extend([(0,-9.87,19,20),(4,-2.8,17,-6),(2,1.93,15,-14),(0,9.94,19,72),
                       (1,-3.19,9,5),(1,2.93,8.8,145),(5,-1.59,4.56,-7),
                       (6,.05,4.29,-31),(7,1.91,5.22,27)])
    # A contact wash is only on the review ground. Use small painted
    # ellipses where the eight different sizes of snow collar meet it.
    import numpy as np
    n=1536
    yy,xx=np.ogrid[0:44:complex(0,n),-32:32:complex(0,n)]
    shade=np.zeros((n,n),'f')
    for idx,x,y,a in placements:
        r=[.83,.643,.76,.71,.68,.56,.43,.848][idx]
        d2=((xx-x)**2+(yy-y)**2)/r**2
        cast=((xx-x-.64*r)**2*.48+(yy-y-.51*r)**2*.87)/r**2
        shade+=.88*np.exp(-d2*1.44)+.32*np.exp(-cast*.69)
    fade=(yy/44)**.53
    pix=np.ones((n,n,4),'f')
    pix[:,:,:3]=(np.array([255,232,211])+fade[...,None]*[-31,-8,27])/255
    pix[:,:,:3]+=(np.array([.536,.539,.79])-pix[:,:,:3])*np.minimum(1,shade)[...,None]
    floor=bpy.data.images.new('Demo ground',width=n,height=n,alpha=False)
    floor.pixels.foreach_set(pix.ravel())
    floor.update()
    ground.materials.append(emit('Rose',floor))
    uv=ground.uv_layers.new()
    for j,co in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[j].uv=co
    for idx,x,y,a in placements:
        item=obs[idx].copy()
        item.location=(x,y,0)
        item.rotation_euler.z=radians(a)
        s.collection.objects.link(item)
    render(s,path)
