# Bake the painted elevations into cylindrical and planar islands, with custom
# registration around features, then add enamel, wool dye and contact shadows.
def source(path):
    im=bpy.data.images.load(str(base/path))
    im.colorspace_settings.name='Non-Color'
    a=np.empty(im.size[0]*im.size[1]*4,np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(im.size[1],im.size[0],4)[::-1,:,:3].copy()*255
portrait=source('portrait.png')
art=source('concept.png')
def sat(v):return np.clip(v,0,1)
def sm(x,a,b):
    q=sat((x-a)/(b-a))
    return q*q*(3-2*q)
def mix(a,b,f):return a+(b-a)*np.asarray(f)[...,None]
def mul(a,f):return a*np.asarray(f)[...,None]
def sample(im,x,y):
    x=np.clip(x-.5,0,im.shape[1]-1.01);y=np.clip(y-.5,0,im.shape[0]-1.01)
    j=x.astype(int);i=y.astype(int)
    return mix(mix(im[i,j],im[i,j+1],x-j),mix(im[i+1,j],im[i+1,j+1],x-j),y-i)
def port(x,y):return sample(portrait,x,y)
def ref(x,y):return sample(art,x,y)
def ch(a):return a[...,0],a[...,1],a[...,2]
def grade(a,part):
    R,G,B=ch(a)
    l=R*.35+G*.5+B*.15
    if part=='green':
        c=mul(np.array([.923,1.017,.84]),l)+[9,15,13]
        brass=sm(R-B,36,65)*sm(R,113,167)
        return mix(c,a*[.95,.97,1.03]+[6,8,12],brass)
    if part=='wool':return mul(np.array([.885,.97,.921]),l)+[10,18,16]
    if part=='shoe':return a*[.84,.86,.97]+[10,13,16]
    if part=='skin':
        return a*[.868,.913,.99]+[18,19,24]
    if part=='linen':
        return a*[.85,.94,1.04]+[18,17,15]
def paint_head(x,y,h,u,v):
    X=x/HS;d=(y+14)/HS+1130;z=(h-8)/HS+7
    ax=np.abs(X);sg=np.sign(X)
    # Composite across the temples and ears. Keep the painted features
    # registered to the frontal silhouette and the underside of the nose.
    z+=sm(d,1050,1280)*sm(v,.45,.94)*48
    facecx=374+10*sm(z,217,325)-13*sm(z,421,560)
    fx=X*(1-.04*sm(ax,120,203))
    fr=port(facecx+fx,np.maximum(161+.0012*ax**2,z))
    sy=np.maximum(z,157+(d-930)*.375+8)
    sd=port(np.clip(d,770,1355),sy)
    # carry the wave above the ear across the projecting curl
    hair=port(1110+(d-1110)*.77,243+(z-210)*.63)
    sd=mix(sd,hair,sm(ax,199,248)*sm(z,360,301)*sm(d,1235,1193))
    beard=port(830+np.clip((d-815)*.82,-38,118),np.clip(z,503,623))
    fr=mix(fr,beard,sm(z,530,577)*sm(ax,80,149))
    # narrow transition around nose
    nose=sm(ax,27,64)*sm(d,905,856)*sm(z,255,316)*sm(z,433,400)
    bridge=sm(d,925,1004)
    m=mix(fr,sd,np.maximum(bridge,nose))
    # The lower chin rolls under the neck, ending in the shade above the collar
    bx=np.minimum(ax*.79,196)
    bz=np.maximum(322-.00183*bx**2, np.minimum(z,549-.0011*bx**2))
    bk=port(1805+sg*bx,bz)
    m=mix(m,bk,sm(d,1240,1350)*sm(z,273,335))
    curl=port(1261+(d-1261)*.77+(ax-191)*.61,390+(z-390)*.78+(ax-205)*.47)
    m=mix(m,curl,sm(d,1195,1242)*sm(ax,154,232)*sm(z,293,345)*sm(z,524,464))
    # safely continue hair dye/skin into acute silhouette edges
    R,G,B=ch(m)
    grey=(R-B<10)&(R<175)
    m[grey]=[180,165,148]
    m=grade(m,'skin')
    neck=sm(v,.9,.963)
    col=grade(port(1117+X*.19,542+(d-1100)*-.09),'skin')
    m=mix(m,col,neck)
    nape=port(1804+X*1.1,471+np.clip((v-.82)*819,0,120)-.0018*X**2)
    m=mix(m,grade(nape,'skin'),sm(v,.784,.868)*sm(v,.978,.939)*sm(d,1160,1248))
    m=mul(m,1-.26*sm(v,.82,.975))
    # cap insignia and woven braid
    t=np.abs((u-.5)*2*pi)
    dist=t*208
    tx=np.where(dist<142,dist,142-np.abs((dist-142+82)%164-82))
    dx=np.sign(u-.5)*tx
    dy=1-np.sqrt(np.maximum(0,1-(dx/208)**2))
    ty=np.interp(v,[0,.019,.159,.182],[10,22,134,152])+dy*67
    hat=grade(port(374+dx,ty),'green')
    hat=mul(hat,1-.1*np.sin(t)**2-.04*t/pi)
    return mix(hat,m,sm(v,.181,.194))
def paint_coat(x,y,h,u,v):
    ax=np.abs(x)
    # use the two welt pockets, avoiding the arms where they occlude the coat
    limit=np.interp(h,[190,235,276,340,398,450,514,567],[57,109,96,91,95,111,121,123])
    xx=np.clip(x,-limit,limit)
    sy=np.maximum(251, np.minimum(h-(h-528).clip(0)*.34,554))
    fr=ref(294+xx,sy)
    # keep the flap vertical across the collarbone
    fr=mix(fr,ref(276+np.abs(xx)*.53,np.maximum(254,sy)),sm(h,251,217)*sm(ax,79,45))
    bk=ref(1225+xx,np.clip(h-(h-525).clip(0)*.31,218,551))
    k=sm(y,-38,46)
    c=grade(mix(fr,bk,k),'green')
    # Continue the side panels between elevations with a stitched side seam.
    flank=sm(np.abs(y-3),52,17)*sm(ax,71,112)
    field=grade(ref(306+np.sin((h+y)/49)*7+y*.48,341+h*.32),'green')
    c=mix(c,field,flank*.83)
    c=mul(c,1-.155*np.sin((u-.25)*2*pi)**6)
    c=mul(c,1+flank*(.06*np.exp(-((y-8)/3)**2)-.16*np.exp(-((y-4)/2)**2)))
    c=mul(c,1-.086*np.exp(-((v-.885)/.004)**2))
    # shape the roll of cloth above the welt and below the double placket
    edge=(h-399-.0038*(x-3)**2)
    c=mul(c,1+sm(y,0,-70)*sm(ax,60,99)*(.064*np.exp(-((edge-9)/9)**2)-.082*np.exp(-(edge/9)**2)))
    # light along the rounded shoulder
    c=mix(c,grade(ref(233+np.sin(4*pi*u)*22,265+np.minimum(80,np.abs(x-.4*h))*.48),'green'),sm(v,.32,.217)*sm(ax,68,93)*.52)
    # stand collar. almond-shaped cutaway with two piped outside edges
    t=(v-.015)/.079
    q=np.abs(x)-np.maximum(0,.58-t)*14
    notch=sm(y,-25,-44)*sm(q,6,2)
    collar=grade(ref(301+14*np.sin(u*14),357+v*441+y*.37),'green')*.74
    collar=mul(collar,1-.18*sm(t,.65,1)-.14*sm(t,.14,0))
    d=np.minimum(np.abs(t-.16),np.abs(t-.918))
    d=np.minimum(d,np.where(y<-42,np.abs(q-6)/42,1))
    gold=grade(ref(261+np.sin(x*.5),266+np.cos(y)),'green')*.91
    collar=mix(collar,gold,sm(d,.063,.03)*sm(t,-.1,0))
    collar=mix(collar,np.array([53,55,47]),notch)
    c=mix(collar,c,sm(v,.093,.104))
    c=mul(c,1-.21*np.exp(-((v-.1)/.01)**2)-.28*sm(v,.899,.966))
    c=mix(c,grade(ref(334+x*.08,572+v*24),'wool')*.65,sm(v,.936,.965))
    return c
def paint_leg(x,y,h,u,v):
    a=(u-.25)*pi*2; b=np.cos(a);r=np.sin(a)
    sx=353+r*np.interp(h,[570,666,783,868,963],[50,46,42,43,39])
    fr=ref(sx,np.clip(h,570,927+np.abs(r)*13))
    bk=ref(1284+r*np.interp(h,[570,680,796,966],[49,43,41,39]),np.clip(h,567,967))
    # register knees and creases on the profile
    center=np.interp(h,[570,660,737,811,871,906,966],[758,756,753,762,762,759,754])
    sd=ref(center-b*np.interp(h,[570,690,778,889,967],[71,54,47,45,40]),np.clip(h,567,942-b*15))
    sd=mix(sd,ref(738-b*27,682+(h-628)*.49),sm(h,677,650))
    c=mix(mix(bk,fr,sm(b,-.36,.36)),sd,sm(r,.51,.92))
    c=grade(c,'wool')
    return mul(c,(1-.24*sm(-r,.6,1))*(1-.4*sm(v,.162,0))*(1-.16*sm(v,.974,1)))
def paint_shoe(x,y,h,u,v):
    a=(u-.25)*pi*2; b=np.cos(a);r=np.sin(a)
    sd=ref(np.clip(772+1.053*y,636,822),np.minimum(1003,np.maximum(h,973+np.clip(y,-56,15)*.28)))
    fr=ref(365+r*34, np.interp(v,[0,.09,.21,.38,.59,.75,.86,.92,1],[941,942,948,957,969,979,992,996,1005]))
    bk=ref(1284+32*r,np.clip(h,980,1003))
    c=mix(sd,fr,sm(b,.51,.894))
    c=mix(c,bk,sm(-b,.51,.92))
    sole=ref(372+r*14,995+np.clip((v-.91)*91,0,8))
    return grade(mix(c,sole,sm(v,.852,.895)),'shoe')*mix(np.array([.55]),np.array([1]),sm(v,0,.28))
def paint_arm(x,y,h,u,v,s):
    a=(u-.25)*pi*2;r=np.sin(a);b=np.cos(a)
    dx=np.interp(h,[220,266,320,369,412,490,542],[120,124,129,138,147,161,165])
    fr=ref(295+dx+r*np.interp(h,[220,300,376,490],[12,20,26,26]),np.clip(h-(h-439).clip(0)*.41,245,480))
    bk=ref(1224+dx+26*r,np.clip(h-(h-439).clip(0)*.36,246,481))
    sy=np.clip(h-(h-434).clip(0)*.35,242,482)
    sd=ref(np.interp(sy,[230,275,344,382,410,437,490],[791,794,787,791,785,777,761])-31*b,sy)
    c=grade(mix(mix(bk,fr,sm(b,-.28,.32)),sd,sm(r,.15,.79)),'green')
    c=mul(c,(1-.27*sm(-r,.51,1)))
    c=mix(c,grade(ref(211+18*np.cos(a),245+v*268+10*np.sin(a)),'green'),sm(v,.17,0)*.88)
    c=mul(c,1-.059*np.exp(-((v-.012)/.007)**2))
    cuff=grade(ref(455+21*r,504+np.clip((v-.78)*157,0,27)),'green')*.9
    cuff=mul(cuff,1-.18*np.sin(a+.51)**2)
    c=mix(c,cuff,sm(v,.768,.784))
    line=np.abs(v-.777)
    metal=ref(262+np.cos(x),267+np.sin(y))
    c=mix(c,metal*.94,sm(line,.012,.005))
    return mul(c,1-.37*sm(v,.937,.985)-.18*np.exp(-((v-.793)/.009)**2))
def paint_hand(x,y,h,u,v,thumb):
    r=np.sin((u-.25)*2*pi);b=np.cos((u-.25)*2*pi)
    t=np.clip(h,552,640)
    if thumb:
        c=ref(452+6*r,np.clip(567+v*17,562,584))
        return mul(grade(c,'linen'),.8+.13*sm(r,-.9,1)-.08*np.exp(-((v-.51)/.038)**2)-.065*sm(v,.8,.98))
    cx=np.interp(t,[550,580,600,620,640],[740,734,728,725,725])
    cy=np.interp(v,[0,.1,.24,.43,.62,.85,1],[551,558,573,592,610,628,641])
    c=ref(cx-b*np.interp(t,[550,573,599,626,640],[17,24,26,24,15]),cy+b*4)
    # glove seams curl around the fingertips
    c=mix(c,ref(732-b*14,576+13*r),sm(v,.46,.65)*.65)
    yf=y+52-5*(1-v)-6*r
    edges=np.minimum.reduce([np.abs(yf-g) for g in (-14.,1.,15.)])
    crease=sm(v,.407,.746)*(.405*np.exp(-.5*(edges/1.8)**2)+.10*np.exp(-.5*(edges/4.1)**2))
    joint=v-.687-.021*b
    c=mul(c,1-crease-.052*np.exp(-(joint/.022)**2)+.019*np.exp(-((joint-.031)/.02)**2))
    c=mul(c,1-.078*np.exp(-((v-.115)/.026)**2))
    return mul(grade(c,'linen'),(1-.27*sm(v,.18,0))*(1-.25*sm(r,.03,-.87))*(1-.12*sm(v,.8,1)))
def paint(name,P,u,v):
    x,y,h=P.T
    if name=='face':return paint_head(x,y,h,u,v)
    if name=='crown':return grade(port(1809+(u-.5)*394,77+(v-.5)*123),'green')
    if name=='coat':return paint_coat(x,y,h,u,v)
    if name.startswith('leg'):return paint_leg(np.abs(x),y,h,u,v)
    if name.startswith('boot'):return paint_shoe(np.abs(x),y,h,u,v)
    if name.startswith('sole'):return grade(ref(670+u*20,999+v*5),'shoe')*.77
    if name.startswith('arm'):return paint_arm(np.abs(x),y,h,u,v,-1 if '-' in name else 1)
    return paint_hand(np.abs(x),y,h,u,v,'thumb' in name)
def irradiance():
    from mathutils.bvhtree import BVHTree
    bvh=BVHTree.FromPolygons([p.co for p in mesh.vertices],F,all_triangles=True)
    count=54
    rays=[]
    for j in range(count):
        a=2.399963*j
        z=(j+.5)*2/count-1
        rays.append(Vector((sqrt(1-z*z)*cos(a),sqrt(1-z*z)*sin(a),z)))
    result=[]
    for i,p in enumerate(mesh.vertices):
        n=p.normal; total=0;blocked=0
        for ray in rays:
            f=n.dot(ray)
            if f<=0: continue
            total+=f
            d=bvh.ray_cast(p.co+n*.002,ray,.22)[3]
            if d is not None:blocked+=f*(1-d/.22)**1.2
        result.append((1-.35*blocked/total)*(1+.081*n.z-.019*n.y))
    return np.asarray(result)
def bake():
    px=np.zeros((1024,1024,4))
    pos=np.zeros((1024,1024,4))
    IDs=np.full((1024,1024),-1)
    groups=list(rect)
    attr=np.column_stack((V,irradiance()))
    for f,(k,uv) in zip(F,charts):
        uv=np.array(uv)
        left,top=np.floor(uv.min(0)).astype(int);right,bottom=np.ceil(uv.max(0)).astype(int)
        yy,xx=np.mgrid[top:bottom,left:right]
        bc=np.linalg.inv(np.vstack((uv.T,[1]*3))) @ np.stack((xx.ravel()+.5,yy.ravel()+.5,np.ones(xx.size)))
        keep=np.min(bc,axis=0)>-1e-6
        ii=(yy.ravel()[keep],xx.ravel()[keep])
        pos[ii]=bc[:,keep].T @ attr[list(f)]
        IDs[ii]=groups.index(k)
    for j,k in enumerate(groups):
        y,x=np.where(IDs==j)
        tx,ty,tw,th=rect[k]
        P=pos[y,x]
        out=paint(k,P[:,:3],(x+.5-tx)/tw,(y+.5-ty)/th)
        px[y,x,:3]=mul(out,P[:,3])
    print('UV occupancy',np.mean(IDs>=0))
    valid=IDs>=0
    rgb=px[:,:,:3]
    rgb[~valid]=[80,86,76]
    for i in range(9):
        other=valid.copy()
        for p,d in [(1,0),(-1,0),(1,1),(-1,1)]:
            mask=np.roll(valid,p,axis=d)&~other
            rgb[mask]=np.roll(rgb,p,axis=d)[mask]
            other|=mask
        valid=other
    px[:,:,3]=255
    return np.clip(px/255,.085,1)
texpath=str(base/'tmp/paint.jpg')
if 'reuse' not in args:
    atlas=bpy.data.images.new('Hotel wool',1024,1024,alpha=False,float_buffer=True)
    atlas.colorspace_settings.name='Non-Color'
    px=bake()
    atlas.pixels.foreach_set(np.ascontiguousarray(px[::-1],dtype='f').ravel())
    scene.render.image_settings.quality=96
    atlas.file_format='JPEG';atlas.filepath_raw=texpath
    atlas.save(quality=96)
tex=bpy.data.images.load(texpath)
mat=bpy.data.materials.new('Winter livery')
mat.use_nodes=True
mat.use_backface_culling=True
nodes=mat.node_tree.nodes
connect=mat.node_tree.links.new
bs=nodes.get('Principled BSDF')
basecolor=nodes.new('ShaderNodeTexImage');basecolor.image=tex
connect(basecolor.outputs['Color'],bs.inputs['Base Color'])
body.data.materials.append(mat)
