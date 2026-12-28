# Orthographic emission render. Labels use Blender's built-in vector font.
sc.render.engine='CYCLES'
sc.cycles.device='CPU'
sc.cycles.samples=5
sc.cycles.max_bounces=0
sc.cycles.use_denoising=False
sc.render.film_transparent=True
sc.view_settings.view_transform='Standard'
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGBA'
sc.render.image_settings.color_depth='8'
sc.render.filter_size=1.1
cam=bpy.data.objects.new('View',bpy.data.cameras.new('View'))
cam.data.type='ORTHO'
sc.collection.objects.link(cam);sc.camera=cam
def encode(c):return np.where(c<=.0031308,12.92*c,1.055*np.maximum(c,0)**(1/2.4)-.055)
def beauty(name,frame,angle,elev,w,h,scale=None,tint=None,idx=0):
    if name in ("turn","three"):
        pose("glad-2",0)
        remember={b.name:b.matrix_basis.copy() for b in rig.pose.bones}
        pose()
        for b in rig.pose.bones:b.matrix_basis=remember[b.name]
        for b in rig.pose.bones:
            if b.name in ('root','neck','head','jaw','tongue') or b.name.startswith(('mouth','lid','brow','ear')):b.matrix_basis=Matrix.Identity(4)
        if name=="three":
            for b in rig.pose.bones:
                if b.name.startswith(("arm","hand","shoulder","fingers","thumb")) and b.name.endswith(".R"):b.matrix_basis=Matrix.Identity(4)
    else:pose(name,frame)
    suit[1][-1].inputs[2].default_value=(*(tint or [1,1,1]),1.)
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    X=[]
    for o,*_ in suit:
        eo=o.evaluated_get(deps)
        co=np.empty(len(eo.data.vertices)*3,'f')
        eo.data.vertices.foreach_get('co',co)
        X.append(co.reshape(-1,3))
    X=np.vstack(X)
    ang=math.radians(angle);tilt=math.radians(elev)
    L=np.array([sin(ang)*cos(tilt),-cos(ang)*cos(tilt),sin(tilt)])
    R=np.array([cos(ang),sin(ang),0]);T=np.cross(L,R)
    bounds=X@np.stack([R,T],1)
    low=bounds.min(0);high=bounds.max(0)
    limit=min((np.array([w,h])-12)/(high-low))
    scale=limit if scale is None else min(scale,limit)
    mid=(low+high)*.5
    mid[1]=low[1]+(h/2-8)/scale
    cam.matrix_world=Matrix(np.stack([R,T,L],1)).to_4x4()
    cam.location=Vector(R*mid[0]+T*mid[1]+L*4)
    cam.data.ortho_scale=max(w,h)/scale
    print(name,frame,round(scale,2))
    aa=2 if 'quick' not in args else 1
    sc.render.resolution_x=w*aa;sc.render.resolution_y=h*aa
    path=os.path.abspath('tmp/pose%02d.png'%idx)
    sc.render.filepath=path
    bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(path,check_existing=False)
    arr=np.empty(h*w*aa*aa*4,'f');im.pixels.foreach_get(arr)
    bpy.data.images.remove(im)
    arr=arr.reshape(h*aa,w*aa,4)[::-1]
    arr[:,:,:3]=arr[:,:,:3]*arr[:,:,3:]*255
    return arr.reshape(h,aa,w,aa,4).mean(axis=(1,3))
def background(w,h,base,seed):
    y,x=np.ogrid[:h,:w]
    p=blend(rgb('fff3e2'),rgb('ffe5cf'),flat(y/base))
    p=blend(p,rgb('efc6bb'),sm(.64,1,y/base)*.7)
    p=blend(p,rgb('cebedf'),blur((y-base)/42)*.6)
    p=blend(p,rgb('fff2e5'),sm(base+1,h,y))
    rand=np.random.default_rng(seed)
    bg=p+gray(rand.normal(0,1.65,(h,w)))
    for k in range(88):
        X1=rand.integers(0,w);Y1=rand.integers(21,h-45)
        rad=rand.uniform(1,3)
        if k%7==0:
            r=10
            if X1<r or X1>=w-r:continue
            ys,xs=np.mgrid[-r:r,-r:r]
            t=np.s_[Y1-r:Y1+r,X1-r:X1+r]
            bg[t]=paint(bg[t],'ffffff',sm(1,.28,abs(xs/9)**.46+abs(ys/10)**.48))
        else:bg[Y1-1:Y1+1,X1-1:X1+1]=[255,251,235]
    return bg
def shadow(bg,x,y,w,d):
    j,i=np.ogrid[:len(bg),:bg.shape[1]]
    f=blur(i-x,w)*blur(j-y,12*d)
    return paint(paint(bg,'a8768d',f*.31),'72445b',blur(j-y,5*d)*blur(i-x,w*.77)*.24/d)
def label(bg,s,cx,cy,height,color,align=0,bold=.014,spacing=1.11):
    font=bpy.data.curves.new('letters','FONT')
    font.align_x='LEFT';font.body=s;font.space_character=spacing;font.offset=bold
    ob=bpy.data.objects.new('label',font)
    sc.collection.objects.link(ob)
    bpy.context.view_layer.update()
    e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());me=e.to_mesh()
    me.calc_loop_triangles()
    pc=np.array([v.co[:2] for v in me.vertices])*[1,-1]
    tri=np.array([t.vertices[:] for t in me.loop_triangles])
    pc-=pc.min(0);pc*=height/pc[:,1].max()
    w=math.ceil(pc[:,0].max())+1;h=height+1
    aa=4
    x,y,_,_=raster(pc[tri]*aa,w*aa,h*aa)
    alpha=np.zeros((h*aa,w*aa));alpha[y,x]=1
    alpha=alpha.reshape(h,aa,w,aa).mean((1,3))
    x0=int(cx-(align+1)*w/2);y0=cy-h//2
    bg[y0:y0+h,x0:x0+w]=paint(bg[y0:y0+h,x0:x0+w],color,alpha)
    e.to_mesh_clear();bpy.data.objects.remove(ob,do_unlink=True);bpy.data.curves.remove(font)
def present():
    widths=[398,426,398,378]
    sheet=[]
    rows=[
      [('turn',0,0,2,'FRONT'),('turn',0,90,3,'SIDE'),('turn',0,180,5,'BACK'),('three',0,38,4,'THREE-QUARTER')],
      [('knead',20,11,9,'KNEAD'),('throw',7,20,6,'THROW'),('fall-back',8,20,12,'FALL-BACK'),('fall-front',10,46,9,'FALL-FRONT')],
      [('dizzy',15,-1,4,'DIZZY'),('run',10,42,6,'RUN'),('glad',23,15,5,'GLAD'),('sad',16,8,6,'SAD')]]
    for j,row in enumerate(rows):
        top=not j
        H=732 if top else 452
        ground=H-68
        bg=background(1600,H,ground,j+9)
        if top:
            label(bg,'BUTTERSCOTCH',47,58,39,'104956',-1,.022,1.05)
            label(bg,'SNOWBALL FIGHT    /    12',1550,57,18,'a44631',1,.013,1.22)
        else:
            for a in range(30,1570,15):bg[0:2,a:a+8]=[233,196,173]
        offset=0
        for i,(name,f,angle,elev,caption) in enumerate(row):
            w=widths[i] if top else 400
            cx=offset+w//2
            sca=394 if top else 272
            ht=ground-87 if top else ground-35
            tint=None if top else ((.87,.026,.034) if (i+j)%2==1 else (.025,.31,.34))
            image=beauty(name,f,angle,elev,w,ht,sca,tint,idx=j*4+i)
            dy=16 if name in ('glad','fall-back','fall-front') else 0
            bg=shadow(bg,cx,ground,97 if top else 84,1.1+dy/18)
            sl=np.s_[ground-ht+8-dy:ground+8-dy,offset:offset+w]
            bg[sl]=bg[sl]*(1-image[:,:,3:])+image[:,:,:3]
            label(bg,caption,cx,ground+38,15 if top else 17,'61445b' if top else '125364',0,.016,1.16)
            offset+=w
        sheet.append(bg)
    srgb_image('Character sheet',np.vstack(sheet),'out/sheet.png')
present()
