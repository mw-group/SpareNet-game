# Temporary set dressing for the two distance checks only. All 22 GLBs
# are written before creating the stand-in actor, camera and background.
def transform(x=0,y=0,z=0,turn=0,sx=1,sy=1,sz=1):
    return Matrix.Translation((x,y,z))@Matrix.Rotation(turn,4,'Z')@Matrix.Diagonal(Vector((sx,sy,sz,1)))
def place(key,*params):
    return link(models['sw-'+key],transform(*params))
def scenic(m,name='Scenery',ink=None):
    me=bpy.data.meshes.new(name)
    me.from_pydata(m.p,[],m.f)
    me.update()
    me.uv_layers.new(name='UV').data.foreach_set('uv',np.asarray(m.tx,'f').ravel())
    me.materials.append(mat if ink is None else ink)
    return link(me)
def beam(m,a,b,d,t=4):
    a,b=Vector(a),Vector(b)
    v=(b-a).normalized()
    q=Vector((0,0,1)) if abs(v.z)<.9 else Vector((1,0,0))
    e=v.cross(q).normalized()*d/2
    k=e.cross(v)
    def ring(p):return [p+e*i+k*j for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    m.sleeve(ring(a),ring(b),[wood(7),wood(t),wood(max(1,t-1)),wood(t+1)],turn=True)
    m.face(ring(a),wood(5,0,.12));m.face(ring(b),wood(3,.32,.46))
def block(m,x,y,z,w,d,h,t,u,v=None):
    a,b=[rect(x,y,k,w/2,d/2) for k in (z,z+h)]
    m.sleeve(a,b,[t,v or t,t,v or t])
    m.face(b,u)
    m.face(a,wood(7))
def actor(x,y,z,turn=.0):
    # posed 180 cm traveller. Cut silhouette with asymmetrical hem,
    # visible hands, boots, a high collar and windblown hair
    m=Model('actor')
    t=wood(7)
    def limb(sections,n=9):
        for i,(cx,cy,cz,rx,ry) in enumerate(sections):
            p=poly(cx,cy,cz,rx,ry,n,pi/10)
            if i:m.sleeve(a,p,t)
            else:m.face(p,t)
            a=p
        m.face(p,t)
    for s in (-1,1):
        o=s*.143
        f=s*.108
        limb([(o,f+.05,0,.065,.137),(o,f+.063,.059,.067,.15),(o,f,.116,.056,.076),(o,f,.215,.053,.066),(o*.91,f+.026,.373,.077,.094),(o*.87,f+.04,.469,.069,.087),(o*.87,f+.04,.508,.081,.082),(o*.8,f+.028,.64,.10,.109),(o*.64,0,.898,.116,.121)])
        limb([(.195*s,0,1.435,.058,.073),(.226*s,0,1.37,.078,.095),(.254*s,.007,1.261,.079,.078),(.285*s,-.012,1.153,.055,.071),(.299*s,.02,1.096,.066,.07),(.325*s,.048,.966,.042,.043),(.33*s,.06,.91,.047,.042),(.33*s,.073,.862,.03,.036)])
    limb([(0,.005,.744,.255,.166),(.01,-.016,.872,.20,.14),(0,-.012,1.033,.144,.119),(0,0,1.207,.185,.114),(0,0,1.384,.237,.139),(0,.0,1.437,.194,.129),(0,.01,1.49,.087,.077)])
    limb([(0,0,1.398,.172,.157),(-.017,-.02,1.479,.196,.163),(-.008,-.022,1.53,.159,.151),(0,.018,1.574,.072,.07)])
    limb([(0,.06,1.522,.066,.064),(-.008,.054,1.61,.097,.118),(-.009,.043,1.729,.11,.12),(-.018,.023,1.783,.067,.087),(0,.02,1.8,.018,.019)])
    for i in range(15):
        a=2*i*pi/15
        px,py=cos(a),sin(a)
        limb([(.092*px,.03+.102*py,1.566+(.08 if py>0 else 0)+.026*sin(i*7),.009,.014),(.074*px,.04+.09*py,1.69,.056,.056),(.093*px-.018,.035+.1*py,1.739+sin(i*6)*.036,.007,.007)],5)
    for i in range(10):
        t1=(i-5)*.05
        t2=t1+.06
        m.face([(t1-.119,-.276,.61+sin(i*3)*.078),(t2-.119,-.275,.64+sin(i*3+.51)*.068),(t2*.64,-.128,1.21),(t1*.64,-.128,1.21)],t)
    m.line((.33,.064,.92),(.865,-.232,.286),.042,t,t,end=.014)
    m.line((.239,.064,.79),(.452,.064,.949),.044,t,t)
    a=bpy.data.images.new('Lamp black',4,4)
    a.generated_color=(.105,.097,.093,1)
    a.pixels.foreach_set(np.tile(np.array([.105,.097,.093,1],'f'),16))
    ob=scenic(m,'Traveller',surface(a))
    ob.matrix_world=transform(x,y,z,turn)
    shadows.append((x,y,z,.38,.28,.68))
    shadows.append((x-.09,y+.14,z,.8,.48,.32))
def view(origin,target,lens):
    clear()
    cam.data.type='PERSP'
    cam.data.lens=lens;cam.data.sensor_width=36
    cam.location=origin
    cam.rotation_euler=(Vector(target)-Vector(origin)).to_track_quat('-Z','Y').to_euler()
    bpy.context.view_layer.update()
def heights(m):
    # Jagged mountain spurs seen through the blank passes of sky
    rng=np.random.default_rng(1183)
    for j,(a,b,h,w) in enumerate([(-21,37,13,8),(-31,47,24,21),(9,57,16,25),(-48,76,28,29),(31,57,18,24),(-10,68,20,23),(-16,20,8,9),(16,19,11,9)]):
        p=None
        for k in range(14):
            u=k/13
            x=a+(u-.5)*w
            z=h*(.87-.84*abs(.52-u))+rng.random()*h*.18
            y=b+rng.random()*2
            r=[(x+3,y,-17),(x,y,z)]
            if p:m.face([p[0],p[1],r[1],r[0]],wood((k+2*j)%4+3,.08,.97))
            p=r
def hall():
    view((3.38,-14.8,6.83),(-.15,.29,1.65),34.5)
    m=Model('hall')
    heights(m)
    # Inlaid threshold sits in a larger flagstone floor
    ground=Model('ground')
    # muted flags, with each joint picked up at a different offset
    pavers=readrgb('paint/stone.png')
    saveimg(tone(pavers,-5,.48),'tmp/surround.jpg')
    for i in range(-4,4):
        for j in range(-4,4):
            off=[0,1.54,-.94,.33][j%4]
            p=rect(i*5.4+off,j*3.9,0,2.70,1.95)
            ground.face(p,(1023 if i%2 else 0,1023 if j%2 else 0,0 if i%2 else 1023,0 if j%2 else 1023))
    scenic(ground,'Approach',surface(bpy.data.images.load(str(root/'tmp/surround.jpg'))))
    place('pan')
    shadows.append((0,0,0,5.7,5.4,.85))
    place('counter',5.27,2.97,0,-1.087)
    shadows.append((5.27,2.97,0,1.1,2.64,.53))
    place('chest',4.92,-1.98,0,-.39)
    shadows.append((4.92,-1.98,0,.91,.67,.66))
    place('burden',4.64,-2.58,0,.26)
    shadows.append((4.64,-2.58,0,.4,.27,.64))
    place('sign',-4.76,-2.52,0,.54)
    shadows.append((-4.76,-2.52,0,.45,.35,.58))
    for i in range(3):place('rail',-5.74+4*i,5.34,3.60)
    for i in range(4):place('ladder',-4.46,5.09,i*1.8)
    for i in range(-2,2):
        block(m,i*4+.18,6.77,3.27,4,3,.33,wood(5),wood(4,0,1,0,4))
        place('eaves',i*4+.18,5.32,7.1)
    for i in range(5):
        x=i*4-7.82
        beam(m,(x,5.85,.05),(x+.085,5.85,7.22),.41)
        beam(m,(x,5.85,2.19),(x+1.25,5.85,3.27),.23,4)
        beam(m,(x,5.85,2.19),(x-1.25,5.85,3.27),.23,4)
        block(m,x,5.85,0,.66,.66,.43,wood(5),wood(2))
        shadows.append((x,5.85,0,.91,.75,.63))
    for s in (-1,1):
        for i in range(5):
            y=-6+i*4
            x=s*7.54
            block(m,x,y,-.25,1.38,3.991,1.35,wood(5,.07,.93,0,2),wood(2))
            block(m,x,y,1.1,1.51,4,.23,wood(4),wood(2))
            place('rail',x-.38*s,y,1.33,pi/2)
            beam(m,(x,y,.03),(x,y,8.4),.85,4)
            beam(m,(x,y,4.65),(x-1.83*s,y,6.6),.52,5)
            beam(m,(x,y,6.7),(0,y,6.6),.62,5)
    for i in range(-5,6):
        x=i*3.5
        beam(m,(x,11.5,-1),(x,11.4,9),.85)
        beam(m,(x,14.5,-1),(x-1,14.41,9),1.3)
    beam(m,(-12,11.5,5.66),(14,11.5,5.66),.73)
    for x in (-10,-6,-2,2,6):
        place('rail',x,10.6,0)
        place('rail',x,10.6,4.74)
        block(m,x,11.76,4.36,4.,2.5,.38,wood(4),wood(3))
    scenic(m)
    actor(-1.26,-2.325,.3,.16)
def crossing():
    view((5.79,-4.25,3.14),(.57,4.8,1.95),26.6)
    m=Model('pass')
    heights(m)
    for j in range(5):place('bridge',0,2*j)
    for i in [-1,1]:
        place('gateleaf',i*3,11.3,0,0,-i)
        # dressed piers and flanking curtain walls
        for j in range(6):
            w=1.28+(.23 if j in [0,5] else 0)
            block(m,i*3.62,11.31,j*1.04,w,1.63,1.037,part('pan',.451,.01,.862,.44),wood(0))
        beam(m,(i*3.14,10.39,0),(i*3.14,10.39,6.2),.25)
        for j in range(6):
            block(m,i*4.04,11.8,j*.89,.66+1.5*(1-j/6),1.83,.89,wood(5,.0,.96,0,2),wood(1))
        block(m,i*2.42,12.55,-11.,4.84,5,11,wood(5,.0,1,.0,2),part('pan',.432,0,.84,.86))
        for j in range(5):
            x=i*(6.74+4*j)
            place('rail',x,12.85)
            beam(m,(x-2,12.88,-.22),(x+2,12.88,-.22),.41)
            beam(m,(x,12.98,-11),(x,12.93,0),.5)
            beam(m,(x,12.94,-1.65),(x-1.5*i,12.94,-.33),.29,4)
        for j in range(3):
            x=(j+.57)*1.73*i
            beam(m,(x,9.92,-12),(x,9.92,-.02),.46,4)
            beam(m,(x,9.98,-.08),(x,9.98,1.53),.23,4)
    beam(m,(-4.85,10,-.25),(4.85,10,-.25),.43,5)
    for j in range(-1,2):
        place('eaves',j*4,10.264,6.44)
        beam(m,(j*4-2,10.52,6.14),(j*4+2,10.52,6.14),.58,5)
    for s in [-1,1]:
        beam(m,(4.07*s,10.51,4.93),(5.22*s,10.51,6.13),.3,4)
        beam(m,(4.95*s,10.51,6.43),(4.95*s,11.8,7.03),.37,4)
    place('basket',4.52,4.74,.04)
    m.line((4.52,4.74,4.04),(4.52,4.74,7.7),.114)
    for i in range(5):
        x=-10.2-3.71*i
        y=2+i*2.54
        h=3.41+i*1.14
        n=8
        last=None
        for j in range(6):
            ring=[(x+u*(1.82+.21*j),y+k*(1.79+i*.32),h-j*1.94+.57*sin(l+i)) for l,(u,k) in enumerate(dots(n,.057*i))]
            if last:
                m.sleeve(last,ring,[wood(3+(l+i+j)%4,.051,.93,0,1.02) for l in range(n)],turn=True)
            else:m.face(ring,project(ring,wood(2)))
            last=ring
        beam(m,(x,y,h),(x,y,h+2.4),.26)
        if i:beam(m,(x,y,h+2.36),(x+3.71,y-2.54,h+1.22),.27)
    block(m,0,-2.018,-1.6,6.0,4.,1.49,wood(5),part('pan',.421,.01,.85,.87))
    for s in (-1,1):
        beam(m,(s*.794,-.074,-.04),(s*.794,-.074,1.06),.164,4)
        beam(m,(s*.794,10.02,-.04),(s*.794,10.02,1.06),.164,4)
    scenic(m)
    actor(-.15,1.64,.02,-.08)
def mist(key):
    w,h=1600,904
    dist=key=='crossing'
    # Depth is captured in an independent flat pass. The only change
    # to the unlit albedo in these two views is the stage atmosphere.
    a=rendered(w,h,key)
    cam_inv=cam.matrix_world.inverted()
    for ob in sc.objects:
        if ob.type!='MESH':continue
        me=ob.data.copy()
        ob.data=me
        space=cam_inv@ob.matrix_world
        depth=np.array([-(space@v.co).z for v in me.vertices])
        z=np.clip(depth/95.,0,1)
        # vertex colour buffer is linear RGB
        ca=me.color_attributes.new(name='Z',type='FLOAT_COLOR',domain='POINT')
        ca.data.foreach_set('color',np.stack([z,z,z,z*0+1],axis=1).astype('f').ravel())
        me.color_attributes.active_color=ca
    sc.display.shading.color_type='VERTEX'
    z=rendered(w,h,key+'z')[:,:,0]/255.
    sc.display.shading.color_type='TEXTURE'
    z=95*np.where(z>.04045,((z+.055)/1.055)**2.4,z/12.92)
    np.save('tmp/'+key+'.npy',z)
    y,x=np.mgrid[:h,:w].astype('f')
    v=cam.matrix_world
    t=36/cam.data.lens/w
    X,Y,Z=[v[i][3]+z*(v[i][0]*(x-w*.5)*t+v[i][1]*(h*.5-y)*t-v[i][2]) for i in range(3)]
    bg=np.array([240.,235.,224.])+np.interp(y,[0,425,904],[-9,3,-10])[...,None]
    fog=np.clip((z-(5 if dist else 12))/(39 if dist else 35),0,.96)
    fog=np.maximum(fog,.89*np.clip((-Z+.7)/7,0,1))
    fog=np.maximum(fog,np.clip((z-(18 if dist else 24))*.21,0,1)*np.clip((z-16)/43,.38,.97))
    if dist:
        fog=np.maximum(fog,np.clip((z-16)*.185,0,1)*np.clip(.70-.051*Z,.24,.95))
        fog=np.maximum(fog,np.clip((z-13.6)*.34,0,1)*np.clip(.26-Z/4,0,.97))
    else:
        # contact occlusion at the lip of the pan
        Px=v[0][3]+(X-v[0][3])*(v[2][3]/np.maximum(.15,v[2][3]-Z))
        Py=v[1][3]+(Y-v[1][3])*(v[2][3]/np.maximum(.15,v[2][3]-Z))
        edge=np.maximum(np.maximum(abs(Px),abs(Py))-4,(abs(Px)+abs(Py)-6.9)*.707)
        ao=np.exp(-np.maximum(edge,0)*4)
        a[:,:,:3]*=(1-.51*np.where((np.abs(Z)<.25)&(edge>-.034),ao,0))[:,:,None]
    for u,v,g,r,s,o in shadows:
        dz=np.maximum(.25,cam.location.z-Z)
        px=cam.location.x+(X-cam.location.x)*(cam.location.z-g)/dz
        py=cam.location.y+(Y-cam.location.y)*(cam.location.z-g)/dz
        ao=np.exp(-1.58*(((px-u)/r)**2+((py-v)/s)**2))
        k=np.where(np.abs(Z-g)<.31,1-o*ao*np.clip((.31-abs(Z-g))/.21,0,1),1)
        a[:,:,:3]*=k[...,None]
    a[:,:,:3]=a[:,:,:3]*(1-fog[...,None])+bg*fog[...,None]
    result=on(a,bg)
    compare(result,key)
    saveimg(result,'tmp/'+key+'.png')
for k in ['hall','crossing']:
    if job!='scene' or len(args)<2 or k in args:
        shadows=[]
        globals()[k]()
        mist(k)
