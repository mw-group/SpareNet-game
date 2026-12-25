# Workbench flat, Standard transfer, no studio light, specular, outline or AO.
from mathutils import Euler
sc.render.engine='BLENDER_WORKBENCH'
sc.display.shading.light='FLAT'
sc.display.shading.color_type='TEXTURE'
sc.display.shading.show_object_outline=False
sc.display.shading.show_cavity=False
sc.display.shading.show_specular_highlight=False
sc.display.render_aa='8'
sc.render.film_transparent=True
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGBA'
sc.render.image_settings.color_depth='8'
sc.render.resolution_percentage=100
def link(data,mat=Matrix.Identity(4)):
    ob=bpy.data.objects.new('stage',data)
    sc.collection.objects.link(ob)
    ob.matrix_world=mat
    return ob
def clear():
    for it in list(sc.objects):
        if it.type!='CAMERA':bpy.data.objects.remove(it,do_unlink=True)
cam=link(bpy.data.cameras.new('lens'))
sc.camera=cam
cam.data.clip_end=600
def surface(im):
    ma=bpy.data.materials.new('set')
    ma.use_nodes=True
    node=ma.node_tree.nodes.new('ShaderNodeTexImage')
    node.image=im
    ma.node_tree.nodes.active=node
    return ma
mat=surface(bpy.data.images.load(str(root/'tmp/set.jpg')))
for me in models.values():me.materials.append(mat)
def rendered(w,h,key='print'):
    sc.render.resolution_x=w;sc.render.resolution_y=h
    f='tmp/'+key+'-raw.png'
    sc.render.filepath=str(root/f)
    bpy.ops.render.render(write_still=True)
    return readrgb(f,True)
paper=[228,223,212]
def on(a,bg=paper):
    return a[:,:,:3]*(a[:,:,3:]/255.)+np.array(bg)*(1-a[:,:,3:]/255.)
def compare(a,f):
    rr=[]
    for name in ('ink-a','style-ink','sheet'):
        img=readrgb('refs/'+name+'.jpg')
        rr.append(scale(img,400,round(400*img.shape[0]/img.shape[1])))
    rr=np.vstack(rr)
    h=max(len(rr),len(a))
    bg=np.full((h,a.shape[1]+420,3),190,'f')
    bg[:len(rr),:400]=rr
    bg[:len(a),420:]=a
    saveimg(bg,'tmp/'+f+'-compare.jpg')
def orthocam(w,h):
    cam.data.type='ORTHO'
    cam.data.ortho_scale=max(w,h)/100
    cam.location=(w/200,-h/200,50)
    cam.rotation_euler=(0,0,0)
def display(name,x,y,w,h,az,el,fit=0):
    me=models[name]
    R=Euler((math.radians(el-90),0,0)).to_matrix().to_4x4() @ Matrix.Rotation(math.radians(-az),4,'Z')
    # rotation x negative? Blender +Z goes to +Y
    coords=np.array([(R @ v.co) for v in me.vertices])
    centre=Vector((coords.max(0)+coords.min(0))*.5)
    dw,dh,dz=np.ptp(coords,axis=0)
    s=fit or min(w/dw,h/dh)
    link(me,Matrix.Translation((x/100,-y/100,0))@Matrix.Scale(s/100,4)@Matrix.Translation(-centre)@R)
    return s
def proof():
    clear()
    keys=[k[3:] for k in models if not k.endswith('far') and (len(args)<2 or k[3:] in args[1:])]
    w,h=1680,274*len(keys)
    orthocam(w,h)
    for i,k in enumerate(keys):
        for j,(az,el) in enumerate([(0,0),(180,7),(90,0),(-90,6),(29,28),(-144,34),(28,34)]):
            if k in ['pan','bridge','eaves'] and j==1:el=80
            display(joinname(k,j==6),120+j*240,137+i*274,223,252,az,el)
    a=on(rendered(w,h,'proof'))
    saveimg(a,'tmp/proof.png')
    compare(a,'proof')
if job=='proof':proof()
if job in ('all','scene'):use('stage')
def label(s,cx,cy,size):
    curve=bpy.data.curves.new('type','FONT')
    curve.body=s
    curve.align_x='CENTER'
    curve.align_y='CENTER'
    curve.size=size/100
    curve.space_character=1.15
    curve.resolution_u=6
    ob=link(curve,Matrix.Translation((cx*.01,cy*-.01,2)))
    return ob
def catalogue():
    clear()
    views={'gateleaf':[(13,8),(-145,17)],'pan':[(24,38),(-141,60)],
           'basket':[(16,17),(-139,20)],'bridge':[(36,31),(-150,46)],'ladder':[(16,5),(-142,15)],
           'sign':[(-13,5),(151,12)],'counter':[(18,16),(-152,28)],'chest':[(25,21),(-143,30)],
           'rail':[(21,14),(-148,16)],'eaves':[(9,31),(-162,25)],'burden':[(24,25),(-147,14)]}
    rows=[(465,[('gateleaf',580),('pan',1020)]),
          (406,[('basket',559),('bridge',687),('ladder',354)]),
          (317,[('chest',630),('sign',421),('burden',549)]),
          (336,[('counter',1600)]),(245,[('rail',800),('eaves',800)]),
          (208,[('gateleaf',322),('pan',527),('basket',409),('ladder',342)]),
          (210,[('sign',318),('chest',471),('burden',381),('bridge',430)]),
          (171,[('rail',505),('counter',590),('eaves',505)])]
    records=[];dividers=[]
    y=13
    w,h=1600,sum(i for i,row in rows)+44
    orthocam(w,h)
    for idx,(height,row) in enumerate(rows):
        far=idx>4
        if idx==5:
            split=y
            y+=14
        x=0
        for k,width in row:
            name=joinname(k,far)
            for j,(a,e) in enumerate(views[k]):
                pos=x+width*.25+j*width*.5
                display(name,pos,y+height*.5-17,width*.5-(30 if width>=500 else 19),height-(60 if far else 71),a,e)
            records.append((name,x+width*.5,y+height-26,18.0 if far else 21.5,width))
            x+=width
        y+=height
    a=rendered(w,h,'objects')
    bg=np.zeros_like(a[:,:,:3])
    bg[:split]=paper;bg[split:]=[216,210,198]
    bg[split:split+2]=[94,85,72]
    result=on(a,bg)
    clear()
    for text,x,y,size,width in records:
        ob=label(text,x,y,size)
        bpy.context.view_layer.update()
        gap=round(ob.dimensions.x*50)+20
        m=22 if width>=500 else 13
        y=int(y);x=int(x)
        result[y,x-width//2+m:x-gap]=[181,173,161]
        result[y,x+gap:x+width//2-m]=[181,173,161]
    alpha=rendered(w,h,'names')[:,:,3:]/255.
    result=result*(1-alpha)+[55,49,42]*alpha
    saveimg(result,'tmp/parts.png')
    compare(result,'parts')
    bar=np.full((3,w,3),[73,66,58],dtype='f')
    result=np.vstack([readrgb('tmp/hall.png'),bar,readrgb('tmp/crossing.png'),bar,result])
    saveimg(result,'out/sheet.png')
if job in ('studio','all','sheet'):catalogue()
def check_switch():
    clear()
    # Perspective-equivalent size for a 1600 pixel wide 60 degree field
    # at 50 m, followed by a nearest enlargement for inspecting the gaps.
    w,h=1770,820
    orthocam(w,h)
    for i,k in enumerate(limits):
        for far in (False,True):
            display(joinname(k,far),i%3*590+145+far*294,95+202*(i//3),130,130,21,16,1600/(100*math.tan(pi/6)))
    a=on(rendered(w,h,'switch'))
    compare(a,'switch')
    saveimg(a,'tmp/switch.png')
if job in ('studio','all'):check_switch()
