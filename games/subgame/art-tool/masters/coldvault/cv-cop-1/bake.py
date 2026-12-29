# Write topology and per-corner UVs. Disambiguate the triangulation before baking.
def create_surface():
    me=bpy.data.meshes.new('Patrol')
    me.from_pydata([world(p) for p in verts],[],polys)
    uv=me.uv_layers.new(name='Cut')
    for p,t in zip(me.polygons,tex):
        for k,(x,y) in zip(p.loop_indices,t):uv.data[k].uv=(x/1024,1-y/1024)
    tags=me.attributes.new(name='regions',type='INT',domain='FACE')
    for i,data in enumerate(tags.data):data.value=i
    for e in me.edges:e.use_seam=False
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method='BEAUTY')
    print('non manifold',sum(not e.is_manifold for e in bm.edges), 'zero',sum(f.calc_area()<1e-10 for f in bm.faces))
    bm.to_mesh(me);bm.free();me.update()
    obj=bpy.data.objects.new('body',me)
    sc.collection.objects.link(obj)
    return obj
body=create_surface()
def inspect(me,name):
    bm=bmesh.new();bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    bvh=BVHTree.FromBMesh(bm)
    hits=[]
    for a,b in bvh.overlap(bvh):
        if a>=b:continue
        f=bm.faces[a];g=bm.faces[b]
        if set(f.verts).intersection(g.verts):continue
        def coords(face):
            return ' '.join('(%d,%d,%d)'% (v.co.x/S,v.co.y/S+770,1004-v.co.z/S) for v in face.verts)
        hits.append(coords(f)+' : '+coords(g))
    print('Intersections',name,len(hits))
    Path('tmp/'+name+'.txt').write_text('\n'.join(sorted(hits)))
    bm.free()
inspect(body.data,'near')
def pixels(file):
    img=bpy.data.images.load(str(DIR/file),check_existing=False)
    img.colorspace_settings.name='Non-Color'
    w,h=img.size
    a=np.empty(w*h*4,'f')
    img.pixels.foreach_get(a);bpy.data.images.remove(img)
    return a.reshape(h,w,4)[::-1,:,:3].copy()*255
def save_pixels(file,a):
    h,w,ch=a.shape
    if ch==3:a=np.concatenate([a,np.ones((h,w,1),'f')*255],2)
    out=bpy.data.images.new('Print',w,h,alpha=True,float_buffer=False)
    out.colorspace_settings.name='Non-Color'
    out.pixels.foreach_set((a[::-1].astype('f')/255).ravel())
    out.file_format='PNG';out.filepath_raw=str(DIR/file)
    out.save()
    bpy.data.images.remove(out)
def sample(img,x,y):
    x=x.clip(0,img.shape[1]-1.01);y=y.clip(0,img.shape[0]-1.01)
    u=x.astype('i');v=y.astype('i');fx=(x-u)[:,None];fy=(y-v)[:,None]
    return lerp(lerp(img[v,u],img[v,u+1],fx),lerp(img[v+1,u],img[v+1,u+1],fx),fy)
def cubic(x):
    t=x.clip(0,1)
    return t*t*(3-2*t)
def blend(a,b,t):return a+(b-a)*t[:,None]
def tint(g,r,g1,b):return g[:,None]*np.array([r,g1,b])
def G(t):return np.exp(-t*t)
def lookup(x,*coords):return np.interp(x,coords[::2],coords[1::2])
def paint(region,data):
    x,y,v,s,c,m,n,nx,ny,nz,ao,uu,vv=data.T
    X=abs(x);C=abs(c)
    sign=np.where(x>0,1,-1)
    front=c>=0
    alpha=np.ones_like(x)
    quality=.86+.18*nz+.05*(-ny)
    if region in ('hat','face','neck'):
        z=(v-36)/.19
        dx=x/.19
        dy=(y-770)/.19+1340
        if region=='hat':
            f=sample(H,461+dx.clip(-293,293)*.975,np.maximum(17+dx**2*.00195,z.clip(0,511)))
            p=sample(H,dy.clip(1010,1691),np.maximum(17+(dy-1350)**2*.0017,z.clip(0,508)))
            back=sample(T,1200-x*.85,v.clip(51,128))
            col=blend(f,p,cubic((.91-c)/.53))
            leather=sample(H,1425+(dy-1340)*.41,360+z*.20)
            col=blend(col,leather,cubic((col[:,0]-col[:,2]-6)/11))
            col=blend(col,back,cubic((-c-.27)/.43))
            col*= (1-.27*cubic((vv-111)/16))[:,None]
            # polished edges on the visor hinges
            pin=np.hypot(dy-1347,z-350)
            plate=sample(H,1355+(dy-1347)*.79,336+(z-350)*.79)
            col=blend(col,plate,cubic((75-pin)/22))
        elif region=='face':
            u=471+dx
            f=sample(H,u.clip(259,680),z.clip(260,774))
            p=sample(H,dy.clip(983,1675),z.clip(273,743))
            # protect the lips and eyes while curving the cheeks
            q=cubic((.55-c)/.48)
            q=np.maximum(q,cubic((abs(dx)-144)/54)*.96)
            q=np.maximum(q,cubic((z-676)/74)*cubic((dy-1100)/95))
            col=blend(f,p,q)
            # hair at temples
            temples=sample(H,1159+(dy-1140)*.39,352+(z-302)*.38)
            col=blend(col,temples,cubic((abs(dx)-156)/50)*cubic((515-z)/79))
            # Nape, low knot, underside of the jaw
            hair=sample(H,1504+(dy-1540)*.60,535+np.mod((z-513)*.72,128))
            col=blend(col,hair,cubic((dy-1470)/98))
            col=blend(col,p,cubic((vv-327)/10))
            col*= (1-.29*G((vv-130)/14))[:,None]
        else:
            p=sample(H,dy.clip(1130,1550),z.clip(700,790))
            f=sample(H,463+(dx*.84).clip(-130,130),z.clip(742,806))
            col=blend(f,p,cubic((.74-c)/.68))
            # Soft submental occlusion and side tendons. Prevent streaks where
            # the collar obscures the neck in the portrait reference.
            tendon=G((abs(dx)-85+(v-177)*1.4)/19)
            tone=.81-.16*G((v-182)/6)+.11*tendon+.13*cubic((v-181)/11)
            skin=sample(H,463+(dx*.54).clip(-106,106),783+(vv-345)*1.63)
            col=blend(col,skin,cubic((c-.16)/.54)*cubic((v-176)/9))
            col*=tone[:,None]
        quality=.98+.065*nz
    elif region=='body':
        # Vertical parallax is restricted at the shoulders and belt, with a
        # crossfade to the lateral reference around the ribs and cummerbund.
        collar=cubic((221-v)/25)
        bound=lookup(v,170,31,188,38,202,43,213,71,250,76,324,82,399,85,411,103,451,102,468,94,531,104)
        xx=np.minimum(X,bound)
        u=np.where(front,335+sign*xx,1200-sign*xx)
        v1=np.where(front,np.maximum(199-X*.26,v),np.maximum(177.,v))
        f=sample(T,u,v1)
        # fade out the original shoulder radio where real geometry replaces it
        f=blend(f,sample(T,335-xx,v1),cubic((x-42)/12)*cubic((254-v)/20)*cubic((c-.1)/.25))
        p=sample(T,y.clip(695,821),np.maximum(209.-(y-732)*.27,v))
        # side transition, keep rear and chest bands
        k=cubic((.63-C)/.42)
        k*=1-collar*.68
        k=np.maximum(k,cubic((X-70)/18)*cubic((402-v)/12)*cubic((v-245)/35))
        col=blend(f,p,k)
        # Inner shadow and rubbed piping along the top of the collar
        roll=cubic((30-vv)/6)
        col*= (1+roll*(-.30*G((vv-9)/4)+.32*G((vv-16)/1.8)-.25*G((vv-21)/2)))[:,None]
        col*= (1-.23*G((x-62)/16)*G((v-239)/7)*cubic(c))[:,None]
        # Unwrap leather pouches in the direction of their flap
        phi=np.arctan2(abs(s),c)*20/np.pi
        for bank in (5,10,15):
            dx=phi-bank
            sy=v-(5 if bank==10 else 0)
            flap=sample(T,410+dx*12,sy.clip(400,449))
            cut=cubic((1.85-abs(dx))/.59)*cubic((sy-396)/10)*cubic((459-sy)/10)
            col=blend(col,flap,cut*.92)
            col*=(1-.45*G((abs(dx)-1.62)/.36)*cubic((v-400)/9)*cubic((459-v)/10))[:,None]
        quality=.93+.19*nz-.08*ny
        # scuffs and contrast on belt
        col*= (1-.25*G((v-402)/5)-.22*G((v-445)/4))[:,None]
    elif region[:3]=='leg':
        u=np.where(front,335+x,1200-x)
        xc=lookup(v,520,55,638,63,715,70,798,78,870,86,934,89,982,98)
        radius=lookup(v,520,48,588,47,637,45,673,33,720,35,760,34,804,39,856,34,869,23,907,20,944,22,963,24,1004,29)
        xf=xc+(X-xc).clip(-radius,radius)
        u=np.where(front,335+sign*xf,1200-sign*xf)
        f=sample(T,u,v.clip(530,999))
        bound=lookup(y,660,974,676,965,702,960,738,943,752,929,761,871,812,872,820,935,827,968)
        yf=lookup(v,500,695,651,718,679,717,712,715,766,734,799,737,853,754,870,764,919,756,940,745,960,710,972,674)
        yb=lookup(v,500,835,641,810,698,808,735,819,782,828,858,823,877,815,913,810,950,817,1003,823)
        p=sample(T,(y+18*G((v-722)/46)*cubic(c*1.7)).clip(yf,yb),np.maximum(v.clip(529,998),np.where(v>867,bound,0)))
        # Inner thigh has no cargo pocket
        p2=sample(T,335+sign*(xc-22+(y-770)*.22),v.clip(530,999))
        p=blend(p,p2,cubic((-s-.45)/.25)*cubic((686-v)/30))
        w=cubic((.79-C)/.41)
        w=lerp(w,cubic((.61-C)/.32),G((v-721)/45)*np.maximum(0,c))
        w=lerp(w,cubic((.93-C)/.22),cubic((v-925)/47))
        # smooth blend into the seat
        col=blend(f,p,w)
        if region.endswith('.R'):
            # Empty right-side leather holster. Paired loops, snaps and a worn lip
            local=y-763+.084*(v-579)
            span=27-7*cubic((v-582)/51)
            for line in [580,620]:
                dz=v-line+local*.17
                band=sample(T,264+local*.57,584+dz.clip(-7,7)+.13*local)
                col=blend(col,band,cubic((10-abs(dz))/2)*cubic((s-.30)/.25))
            edge=np.minimum(span-abs(local),np.minimum(v-543,634-v))
            bridle=sample(T,413+local*.4,411+(v-544)*.45)
            leather=tint(26+7*np.cos((local+5)*.10)+21*G((edge-1.6)/1.23)-10*G((edge-4)/1.3)+20*G((v-550)/2),1,.94,.92)
            leather+=.28*(bridle-40)
            leather*= (1+.45*G((v-565)/3)-.31*G((v-570)/2))[:,None]
            for l in (-16,16):
                dist=np.hypot(local-l,v-557)
                leather+=tint(65*G((dist-2)/.88)-22*G((dist-4)/1),1,.90,.72)
            col=blend(col,leather,cubic((edge+2)/2.5)*cubic((s-.49)/.29))
        quality=.88+.18*nz-.065*ny+.05*s
    elif region.startswith('sleeve'):
        # Oriented sleeve projection from an independent croquis along the grain.
        roll=lookup(vv,374,67,402,154,424,270,457,398,479,500,504,612,532,727,568,861,603,1023,634,1129,673,1205,698,1262)
        y1=roll+13*c+9*nx
        xmid=lookup(roll,0,445,535,447,718,458,830,425,925,413,1020,391,1190,373)
        radius=lookup(roll,60,66,174,132,340,133,430,132,511,127,612,117,720,119,830,113,910,99,1010,100,1110,90,1205,84)
        armSide=sample(A,xmid-c*radius,y1)
        xc=lookup(v,212,77,244,98,298,114,340,130,380,148,424,168,455,181,486,195,513,199)
        r=lookup(v,210,6,232,11,265,17,320,23,353,23,384,24,422,20,448,20,464,13,489,10)
        xf=xc+r*s*.8
        u=np.where(front,335+sign*xf,1200-sign*xf)
        f=sample(T,u,v.clip(225,503))
        # angled warp over deltoid, following the shoulder seam
        mf=sample(T,np.where(front,335+sign*(X*.82+xc*.18),1200-sign*(X*.82+xc*.18)),v.clip(232,503))
        patch_ok=cubic((100-mf[:,0])/23)*cubic((v-232)/17)*cubic((346-v)/24)
        f=blend(f,mf,patch_ok*.78)
        col=blend(f,armSide,cubic((s-.20)/.52))
        dist=vv-374
        col*= (1-.35*G((dist-1.4)/2.6)+.19*G((dist-5)/1.8)-.17*G((dist-9)/1.6))[:,None]
        col=blend(col,armSide,cubic((vv-568)/90)*.6)
        quality=.9+.17*nz-.06*ny+.065*s
    elif region.startswith(('glove','mitt')):
        if region[:4]=='mitt':
            t=(vv-806)/65
            # segmented finger leather
            u=293-13*t-20*c
            f=sample(A,u,1501+t*207)
            col=blend(f*.70,f,cubic((s+.5)/1.19))
            quality=.82+.19*nz-.12*ny+.18*s
        else:
            t=(vv-708)/88
            w=lookup(t,0,77,.3,82,.6,92,1,100)
            f=sample(A,378-c*w,1254+248*t)
            pad=sample(A,367+48*c,1300+81*t)
            col=blend(pad*.76,f,cubic((s+.42)/.92))
            quality=.85+.11*nz-.16*ny+.08*s
    elif region=='sole':
        col=tint(29+9*np.cos(.53*y)*np.cos(.22*x),1,.91,.85)
    elif region=='mic':
        col=sample(T,401+m*.84-n*.22,214+n*.82+m*.21)
        # recessed speaker grille, moulded borders, top switch
        slot=G(((n+2.3)%4-2)/1.)*cubic((12-abs(m))/2)*cubic((12-abs(n+2))/1.2)
        col=col*(1-.40*slot)[:,None]+tint(10*G((m+10)/2),1,1,1.1)
        rim=12.6-(abs(m)**4+abs(.9*n+2)**4)**.25
        grille=113+9*np.cos(m*.45)+15*G((m+7)/3)+36*G((rim-.9)/.62)-71*slot
        plate=tint(grille,1.,.96,.92)
        col=blend(col,plate,.74*cubic((rim+1.7)/1.6))
        col*= (1-.58*G((rim+1.65)/.78))[:,None]
        edge=43+6*np.sin(m)+4*nz+32*G((n+14)/1.4)-15*G((n+10)/1.6)
        col=blend(col,tint(edge,1.05,1,1),cubic((.61-c)/.19))
        col*= (.55+.54*cubic((c-.2)/.57)+.25*nz)[:,None]
        quality=1
    elif region=='aerial':
        col=tint(40+22*(s-.6*c)**2,1,1,1.03)
    elif region.startswith('glass'):
        # Low opacity between two polished edges, with reflected high windows
        u=m;w=n
        highlight=G((u-.32+.092*w)/.017)*.7+G((u-.77+.06*w)/.043)*.62+G((u-.16+.028*w)/.008)
        edge=np.minimum(np.minimum(w,1-w),np.minimum(u,1-u)*3)
        col=tint(124+74*w+44*highlight,.89,.978,1.055)
        alpha=.055+w*.11+highlight*.64+.085*G((w-.91)/.073)
        col=blend(col,tint(92+75*np.cos(edge*102)+61*G((edge-.025)/.018),.93,.97,1.01),cubic((.059-edge)/.02))
        alpha=np.maximum(alpha,cubic((.046-edge)/.018)*.85)
        if region=='glass1':alpha*=.34
        quality=1.
    else:
        col=tint(138+38*np.sin(vv*.052)+58*np.cos(uu*.21),.93,.97,1.)
        alpha*=.84
        quality=1.
    if region.startswith(('leg','sleeve','body','glove')):
        navy=(col[:,2]-col[:,0]+8).clip(0,18)/18
        col*=1+navy[:,None]*np.array([-.066,-.007,.092])
        if region.startswith('leg'):
            wear=.64*G((v-732)/33)*cubic(c)+.23*G((v-843)/27)+.5*cubic((v-912)/81)
            dust=.5+.5*np.sin(x*.12+np.sin(y*.3)+v*.06)
            col+=tint(wear*(4+14*dust),1,.64,.29)
    col*=np.broadcast_to(quality,len(x))[:,None]
    col*=ao[:,None]
    return np.column_stack((col,alpha*255))
def occlusion(me):
    # Local occlusion measured at each vertex, short rays to preserve the baked lighting
    bm=bmesh.new();bm.from_mesh(me)
    tree=BVHTree.FromBMesh(bm)
    dirs=[Vector((math.sqrt(1-z*z)*cos(2.39996*i),math.sqrt(1-z*z)*sin(2.39996*i),z)) for i,z in enumerate(np.linspace(-.983,.983,60))]
    values=[]
    for v in me.vertices:
        weight=0;dark=0
        for d in dirs:
            t=v.normal.dot(d)
            if t<.035:continue
            weight+=t
            hit=tree.ray_cast(v.co+v.normal*.001,d,.115)[3]
            if hit:dark+=t*(1-hit/.115)**2
        values.append(1-dark/max(.1,weight)*.61)
    bm.free()
    return np.array(values)
def raster(me):
    global H,T,A
    H=pixels('refs/head.png');T=pixels('refs/turn.png');A=pixels('refs/arm.png')
    print('Reference',T[0,0],H[0,0],flush=True)
    # Interpolate reference coordinates and normals into UV space.
    normal=[v.normal[:] for v in me.vertices]
    info=np.column_stack((verts,meta,normal,occlusion(me)))
    names=sorted(set(regions))
    samples=2
    width=samples*1024
    data=np.zeros((width,width,info.shape[1]+2),'f')
    ids=np.zeros((width,width),'i')
    uv=me.uv_layers.active.data
    for poly,idx in zip(me.polygons,me.attributes['regions'].data):
        tag=regions[idx.value]
        tri=np.array([(uv[k].uv.x,1-uv[k].uv.y) for k in poly.loop_indices])*width-.5
        (x0,y0),(x1,y1) = np.ceil(tri.min(0)).astype(int),np.floor(tri.max(0)).astype(int)
        if x1<x0 or y1<y0:continue
        yy,xx=np.mgrid[y0:y1+1,x0:x1+1]
        bx,by=tri[1]-tri[0];cx,cy=tri[2]-tri[0]
        det=bx*cy-by*cx
        if abs(det)<1e-6:continue
        px,py=xx-tri[0,0],yy-tri[0,1]
        b=(px*cy-py*cx)/det;c=(py*bx-px*by)/det
        mask=(b>=-1e-6)&(c>=-1e-6)&(b+c<=1.000001)
        b=b[mask];c=c[mask];u=xx[mask];v=yy[mask]
        local=info[list(poly.vertices)]
        if tag.startswith("sleeve"):
            a=(tri[:,0]+.5)/samples
            theta=(a-(548 if tag.endswith(".L") else 788))*2*pi/230-pi*.5
            local[:,3]=np.sin(theta)
            local[:,4]=np.cos(theta)
        data[v,u,:-2]=np.stack([1-b-c,b,c],1)@local
        data[v,u,-2]=(u+.5)/samples;data[v,u,-1]=(v+.5)/samples
        ids[v,u]=names.index(tag)+1
    atlas=np.zeros((width,width,4),'f')
    for i,name in enumerate(names):
        v,u=np.where(ids==i+1)
        for j in range(0,len(u),120000):
            jj=slice(j,j+120000)
            atlas[v[jj],u[jj]]=paint(name,data[v[jj],u[jj]])
    atlas=atlas.reshape(1024,samples,1024,samples,4).sum((1,3))
    count=(ids>0).reshape(1024,samples,1024,samples).sum((1,3))
    valid=count>0
    atlas[valid]/=count[valid,None]
    # modest high frequency contrast and irregular weave
    nb=(np.roll(atlas,1,0)+np.roll(atlas,-1,0)+np.roll(atlas,1,1)+np.roll(atlas,-1,1))*.25
    mask=valid & (nb[:,:,3]>253)
    atlas[mask,:3]+=np.clip((atlas-nb)[mask,:3]*.44,-11,12)
    atlas[:,:,:3]+=np.random.default_rng(744).normal(0,1.9,(1024,1024,1))
    print('Occupancy',valid.mean(),flush=True)
    # bleed base color across the gutters
    for i in range(18):
        edge=np.zeros_like(valid)
        for dx,dy in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
            v,u=np.where(np.roll(valid,(dy,dx),(0,1))&~valid&~edge)
            atlas[v,u]=atlas[(v-dy)%1024,(u-dx)%1024];edge[v,u]=1
        valid|=edge
    atlas[~valid]=[34,34,41,255]
    save_pixels('tmp/patrol.png',atlas.clip(0,255))
if 'cache' not in args:raster(body.data)
def radioDepth(me):
    b=BVHTree.FromPolygons([v.co for v in me.vertices],[p.vertices[:] for p,t in zip(me.polygons,me.attributes['regions'].data) if regions[t.value]=='body'])
    for z in [205,214,223,232,241,250]:
        print('carrier',z,[round((b.ray_cast(world((x,630,z)),(0,1,0))[3] or -1)/S+630,2) for x in (45,50,55,60,65,70,75,80,85)])
if 'stats' in args: radioDepth(body.data)
def gaps(me):
    tris=[p.vertices[:] for p,t in zip(me.polygons,me.attributes['regions'].data) if regions[t.value] in ['hat','body','sleeve.L','sleeve.R']]
    b=BVHTree.FromPolygons([v.co for v in me.vertices],tris)
    for region in ['rim','mic']:
        print('Space',region,sorted([(round(b.find_nearest(me.vertices[i].co)[3]*1000,2),tuple(map(round,verts[i]))) for i in set(k for f,t in zip(polys,regions) if t==region for k in f)])[:8])
if 'stats' in args:gaps(body.data)
