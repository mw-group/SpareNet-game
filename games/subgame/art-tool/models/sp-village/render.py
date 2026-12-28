image=A.save()
def emission(name,im):
    mat=bpy.data.materials.new(name=name)
    mat.use_nodes=True
    nt=mat.node_tree;nt.nodes.clear()
    em=nt.nodes.new('ShaderNodeEmission')
    tx=nt.nodes.new('ShaderNodeTexImage');tx.image=im
    nt.links.new(tx.outputs[0],em.inputs[0])
    nt.links.new(em.outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    return mat
mats=[emission('Folk',image),emission('Honey_shine',image)]
for m in models.values():m.build()
bpy.context.view_layer.update()
exec(open("audit.py").read())
if "check" in args:sys.exit(0)
exec(open("export.py").read())
import verify
verify.verify()
cam=bpy.data.cameras.new('Lens')
eye=bpy.data.objects.new('View',cam)
scene.collection.objects.link(eye);scene.camera=eye
cam.type='ORTHO'
scene.render.engine='CYCLES'
scene.cycles.samples=6
scene.cycles.use_denoising=False
scene.cycles.max_bounces=0
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.render.resolution_percentage=100
scene.render.use_file_extension=True
world=scene.world=bpy.data.worlds.new('Warm Paper')
world.use_nodes=True
world.node_tree.nodes.get('Background').inputs[0].default_value=(.89,.759,.63,1)
def setup(w,h):
    scene.render.resolution_x=w;scene.render.resolution_y=h
    cam.ortho_scale=max(w,h)
    eye.location=(0,0,5000)
    cam.clip_end=9000
    for obj in scene.objects:
        if obj!=eye:obj.hide_render=True
def place(m,x,y,scale,turn=0,pitch=0):
    rot=Matrix.Rotation(math.radians(pitch-90),4,'X')@Matrix.Rotation(math.radians(turn),4,'Z')
    pts=[rot@Vector(p) for p in m.verts]
    cx,cy=[(min(p[i] for p in pts)+max(p[i] for p in pts))/2 for i in [0,1]]
    ob=m.ob.copy()
    scene.collection.objects.link(ob)
    ob.hide_render=False
    ob.matrix_world=Matrix.Translation((x-scene.render.resolution_x*.5,scene.render.resolution_y*.5-y,0))@Matrix.Scale(scale,4)@Matrix.Translation((-cx,-cy,0))@rot
    return ob
def render(path):
    scene.render.filepath=os.path.abspath(path+'.png')
    bpy.ops.render.render(write_still=True)
# Reimport the exact outgoing triangle & UV streams before making the catalogue.
for name,m in models.items():
    before=set(scene.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/'+name+'.glb'))
    ob,=[o for o in set(scene.objects)-before if o.type=='MESH']
    assert len(ob.data.polygons)==m.tris
    assert set(tuple(round(float(x),4) for x in v.co) for v in ob.data.vertices)==set(tuple(round(float(x),4) for x in v.co) for v in m.me.vertices)
    for i,mat in enumerate(ob.data.materials):
        ob.data.materials[i]=mats[int('shine' in mat.name)]
    m.ob=ob

def srgb(c):
    c=np.clip(np.asarray(c)/255,0,1)
    return np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
def typeface(msg,x,y,size,col,align='LEFT',tracking=1.0,bold=0):
    font=bpy.data.curves.new('Display','FONT')
    font.body=msg
    font.size=size
    font.align_x=align;font.align_y='CENTER'
    font.space_character=tracking
    font.offset=bold
    ob=bpy.data.objects.new('Type',font)
    scene.collection.objects.link(ob)
    ob.location=(x-scene.render.resolution_x*.5,scene.render.resolution_y*.5-y,500)
    ma=bpy.data.materials.new('Ink');ma.use_nodes=True
    nt=ma.node_tree;nt.nodes.clear()
    em=nt.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value=(*srgb(col),1)
    nt.links.new(em.outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    font.materials.append(ma)
def paper(pixels):
    h,w=pixels.shape[:2]
    rgba=np.ones((h,w,4),'f')
    rgba[:,:,:3]=srgb(pixels[::-1])
    im=bpy.data.images.new('Paper',width=w,height=h,alpha=False,float_buffer=True)
    im.pixels.foreach_set(rgba.ravel());im.update()
    bpy.ops.mesh.primitive_plane_add(size=2,location=(0,0,-600))
    ob=bpy.context.object;ob.scale=(w/2,h/2,1)
    ob.data.materials.append(emission('Ground',im))
def sheet():
    w=1600;h=2268
    setup(w,h)
    X=np.arange(w)[None,:];Y=np.arange(h)[:,None]
    pix=np.empty((h,w,3),'f')
    pix[:]=[252,241,223]
    ink=(88,44,44);berry=(175,53,39);teal=(37,84,83)
    typeface('Snowdrop Fair',65,59,59,berry,bold=.64,tracking=.95)
    typeface('F R O N T',592,62,25,teal,'CENTER',1.03,.23)
    typeface('R E V E R S E',1250,62,25,teal,'CENTER',1.03,.23)
    def star(x,y,r,color):
        d=np.sqrt(np.abs((X-x)/r))+np.sqrt(np.abs((Y-y)/r))
        pix[d<1]=color
    for x in [482,702,1115,1385]:star(x,62,12,(226,140,55))
    pos=115
    for i,(name,dy,aim) in enumerate([
          ('hut',472,[(-23,9),(-146,15)]),
          ('hut-tall',559,[(22,8),(145,12)]),
          ('stall',460,[(-14,5),(-149,13)]),
          ('fence',262,[(9,8),(-150,16)]),
          ('bridge',342,[(-23,16),(-132,23)])]):
        m=models[name];mid=pos+dy*.5
        # Light pool and two small contact shadows on the mounting card
        px=pix[pos:pos+dy]
        px[:]=np.array([248,231,223])+np.sin((Y[:dy]/dy)*pi)[...,None]*np.array([-14,-10,11])
        px[:]=A.mix(px,[251,237,223],np.clip((458-X)/250,0,1))
        px[:2,52:-52]=[218,191,177]
        for xc,(az,el) in zip([592,1250],aim):
            mat=Matrix.Rotation(math.radians(el-90),4,'X')@Matrix.Rotation(math.radians(az),4,'Z')
            pts=np.array([list(mat@Vector(v)) for v in m.verts])
            ww,hh=np.ptp(pts,axis=0)[:2]
            s=min(590/ww,(dy-59)/hh)
            place(m,xc,mid-4,s,az,el)
            rx=ww*s*.48;ry=max(9,s*m.extent[1]*.064+4)
            yy=dy*.5-4+hh*s*.5-ry*.55
            if name in ('fence','bridge'):
                # shallow ground shadows directly under each footprint
                for sign in [-1,1]:
                    anchor=mat@Vector((sign*(.625 if name=='fence' else 1.66),0,-.10))
                    ax=xc+s*(anchor.x-(np.min(pts[:,0])+np.max(pts[:,0]))*.5)
                    ay=dy*.5-4-s*(anchor.y-(np.min(pts[:,1])+np.max(pts[:,1]))*.5)
                    radius=s*(.23 if name=='fence' else .68)
                    d=((X-ax)/radius)**2+((Y[:dy]-ay)/max(11,ry))**2
                    px[:]=A.mix(px,[110,75,121],.24*np.exp(-1.4*d)+.10*np.exp(-.32*d))
                continue
            d=((X-xc)/rx)**2+((Y[:dy]-yy)/ry)**2
            px[:]=A.mix(px,[110,75,121],.29*np.exp(-1.8*d)+.13*np.exp(-.45*d))
        typeface('0'+str(i+1),66,mid-41,24,berry,bold=.25)
        pix[int(mid)-42:int(mid)-40,110:206]=[210,164,140]
        typeface(name,64,mid-2,46,ink,bold=.56)
        typeface(f'{m.tris:,} tris',66,mid+39,25,teal)
        pos+=dy
    pix[pos:pos+2,52:-52]=[218,191,177]
    typeface('UNLIT     /     SHARED 1024 × 1024 JPEG',65,h-29,19,teal,tracking=1.12)
    paper(pix)
    scene.cycles.samples=12
    render('out/sheet')
def gallery():
    setup(1600,1810)
    y=0
    for j,(name,ht) in enumerate([('hut',410),('hut-tall',450),('stall',380),('fence',247),('bridge',323)]):
        m=models[name]
        for i,(ang,tilt) in enumerate([(0,0),(90,0),(180,0),(-90,0),(-38,24)]):
            width=abs(sin(math.radians(ang)))*m.extent[1]+abs(cos(math.radians(ang)))*m.extent[0]
            height=cos(math.radians(tilt))*m.extent[2]+sin(math.radians(tilt))*(abs(cos(math.radians(ang)))*m.extent[1]+abs(sin(math.radians(ang)))*m.extent[0])
            place(m,160+320*i,y+ht*.5,min(300/width,(ht-24)/height),ang,tilt)
        y+=ht
    render('views')
    # Perspective check, 55 degree horizontal field of view. Near and far banks.
    setup(1550,1200)
    cam.type='PERSP';cam.angle=math.radians(73)
    cam.clip_start=.08
    eye.location=(0,0,0)
    for k,d in enumerate([30,18,8]):
        for i,(name,x) in enumerate([('hut',-6.15),('hut-tall',-1.12),('stall',2.52),('fence',5.35),('bridge',8.86)]):
            # the bank of models situates the middle and far shots in a field
            if k==2:
                if i<2:continue
                x=[0,0,-.38,-3.61,3.07][i]
            else:x-=.993
            m=models[name]
            ob=m.ob.copy();scene.collection.objects.link(ob);ob.hide_render=False
            px=2*d*math.tan(cam.angle/2)/1550
            ob.matrix_world=Matrix.Translation((x,([328,-108,-505][k])*px,-d))@Matrix.Rotation(math.radians([-69,-81,-100][k]),4,'X')@Matrix.Rotation(-.24 if i!=1 else .24,4,'Z')
    render('distance')
    cam.type='ORTHO'
if 'proof' in args:gallery()
sheet()
