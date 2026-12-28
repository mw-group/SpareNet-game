"""Project the original turnaround, paint fur and wool, shade, dilate & bake."""
art=readpic('concept.png')[:,:,:3]
def C(x):return np.asarray(x,dtype=float)
def col(x):return np.asarray(x)[...,None]
def mix(a,b,t):
    t=col(np.clip(t,0,1))
    return (1-t)*a+t*b
def sat(x):return np.clip(x,0,1)
def sm(a,b,x):
    t=sat((x-a)/(b-a));return t*t*(3-2*t)
def G(x):return np.exp(-x*x)
def disk(x,y,w,h,soft=1):
    return sm(1+soft/w,1-soft/w,np.sqrt((x/w)**2+(y/h)**2))
def sample(x,y,img=art):
    a=np.floor(x).astype(int);b=np.floor(y).astype(int)
    dx=x-a;dy=y-b
    return mix(mix(img[b,a],img[b,a+1],dx),mix(img[b+1,a],img[b+1,a+1],dx),dy)
def cycle(t):return 1-np.abs(t%2-1)
def noise(x,y):return np.mod(np.sin(x*128.723+y*85.127)*14257,1)-.5
def brush(x,y):
    # sample a tile of directional painted strokes on the flank
    X=x+.7*np.sin(y*.31)+1.7*np.sin(y*.08+x*.067)
    a=sample(1611+cycle(X/93)*93,463+cycle(y/82)*82)
    return (a[:,1]-146)*.65+noise(x,y)*6
def fur(x,y,light,white,grain,occl):
    warm=mix([158,58,30],[255,164,50],light)
    warm=mix(warm,[255,220,120],sm(.71,1.15,light))
    milk=mix([189,107,94],[255,229,194],light)
    milk=mix(milk,[255,247,221],sm(.70,1.06,light))
    rgb=mix(warm,milk,white)+col(grain)*[.58,.9,.83]
    return mix(rgb,[119,51,53],occl)
def yarn(u,v,typ):
    if typ=='band':
        # Tile two diamonds from the painted back of the headband.
        x=(u*11+.5)%1
        a=sample(1621+100*x,207+87*(1-v)-2.0*np.cos(x*2*pi))
        return a*[1.04,1.12,1.12]
    if typ=='cap':
        return sample(1576+cycle(u*14)*46,196-48*v)
    if typ=='scarf':
        a=sample(1594+cycle(u*9)*65,409-53*v)
        return a[:,0]
    if typ=='puff':
        a=sample(463+cycle(4*u)*71,84-47*cycle(2.3*v))
        return a[:,0]
    if typ=='end':
        a=sample(436+cycle(u*3)*60,417+cycle(v*1.7)*64)
        return a[:,0]
def paint(name,st,p,n,occl):
    x,y,z=p.T;nx,ny,nz=n.T
    u,v=st.T
    if name=='tail':u,v=v,u
    a=abs(x);side=np.sign(x);c=np.cos;sn=np.sin
    grain=brush(x+y*.37,z+y*.29)
    light=.60-.255*nx+.41*nz-.079*ny+.12*nx*ny
    ao=sat(occl*1.29)
    white=0
    if name=='keeper':
        h=np.abs(u-.5);k=np.abs(v-.5)*1.43
        base=mix([8,42,52],[31,108,114],G(h/.47)*G(k/.7))
        edge=G((h-.402)/.025)*sm(-.55,.05,sn(14*pi*v))
        base=mix(base,[241,160,66],edge)
        # embroidered eight-point snow crystal
        theta=np.arctan2(k,h)
        r=np.hypot(h,k)
        star=sm(.029,.005,np.abs(sn(4*theta))*r*.25)*sm(.33,.29,r)
        star=np.maximum(star,G((r-.174-.018*c(8*theta))/.026))
        return mix(base+col(grain*.55),[255,211,109],star)
    if name in team_names:
        thread=yarn(u,v,name)
        gray=219+36*(light-.5)+.46*(thread-126)-ao*45
        if name=='scarf':gray+=10*sn(v*4*pi-1.75)-9*G((v-.47)/.062)
        if name=='puff':gray-=10*sm(.46,.05,v)
        if name=='end':gray+=4*sn(u*12*pi)
        return col(np.clip(gray,166,255))*[1.,1.,1.]
    if name in ('band','cap'):
        a=yarn(u,v,name)
        rim=.12*G((v-.89)/.083)-.18*G(v/.13)-.10*G((v-1)/.075)
        return a*col(.78+.34*light-ao*.35+rim)+col(7*light)
    if name=='mouth':
        # Mulberry shadows in the vault, warmer bounced light at the rim.
        floor=(.5+.5*c(u*pi2))**2
        bg=mix([43,12,29],[112,27,48],floor*sm(.92,.06,v))
        bg=mix(bg,[205,51,71],floor**6*sm(.46,.015,v)*.79)
        bg=mix(bg,[59,18,24],sm(.065,.001,v))
        return bg+col(grain*.12)
    if name=='tongue':
        # Warm coral felt with two soft lobes and a shallow median furrow.
        # Shade by the blade itself so the tip stays pink when it protrudes.
        top=sm(.08,-.93,c(u*pi2))
        tip=sm(.07,.89,v)
        soft=sm(.65,1,v)
        bg=mix([97,21,47],[203,46,69],tip)
        bg=mix(bg,[255,108,113],top*(.3+.7*tip))
        bg=mix(bg,[255,118,114],soft*.47)
        bg=mix(bg,[113,18,44],.78*sm(402,394,z)*sm(1.01,.59,v))
        groove=G(x/1.75)*sm(.84,.6,v)*sm(.06,.25,v)*top
        bg=mix(bg,[168,38,57],groove*.43)
        bg=mix(bg,[255,192,157],G((a-7)/6)*G((v-.73)/.26)*top*.68)
        bg=mix(bg,[255,232,188],disk(x+8,v-.735,3,.048,1.55)*top*.78)
        return (bg+col(grain*.33))*col(.63+.37*sm(.025,.76,v))
    if name.startswith('ear'):
        # flattened concha painted along the curled leading rim
        f=(u-.462)*pi2
        l=(u-.46)*2
        petal=sm(.389,.305,abs(l)+.4*(v-.5)**2+.21*sm(.72,.93,v)) *sm(.05,.26,v)
        pink=mix([178,51,40],[255,140,114],.93*G((v-.45)/.38)+.12*sn(f))
        tuft=sample(365+cycle((l+.28)*1.5)*34,130-40*cycle(v))
        pink=mix(pink,tuft,sm(.22,.01,l)*G((v-.33)/.22))
        ear=fur(x,y,light,0,grain,ao*.36)
        return mix(ear,pink+col(grain*.53),petal)*col(1-ao*.43-.14*G(v/.22))
    if name in ('face','nape'):
        # cream mask wraps around the lower cheeks. Lighting is shared across seams.
        white=sm(-2,11,435-z+.12*x+13*G(x/31)+grain*.41-32*sm(-80,8,y))*sm(-7,-63,y+grain*.39)
        base=fur(x,y,light,white,brush(y*.93+x*.4,z+y*.32),ao*.57)
        shade=.238*G((v-1)/(.085+.090*sm(-96,-10,y)))+.11*G(v/.1)
        directed=brush(x*.8+.16*y,z)
        sw=sm(-67,0,y)
        base=mix(base,fur(x,y,light,white,grain*.45+directed*.55,ao*.57),sw)
        if name=='nape':
            return base*col(1-shade)
        X=510+x-.045*a
        # Remove the painted eye opening so the aperture can follow the skinning exactly.
        q=sat((a-36)/78)
        e=445+.105*x+.10*a-7.5+3*q
        zz=z
        upper=np.where(x<0,np.interp(a,[30,40,60,80,100,126],[442,444,449,451,449,447]),np.interp(a,[26,40,64,85,105,117],[442,453,465,473,474,471]))
        lower=np.where(x<0,np.interp(a,[30,40,54,65,77,90,105,117,129],[439,430,423,421,419,420,428,441,443]),np.interp(a,[26,42,65,80,95,109,128],[442,437,433,436,444,455,462]))
        k=sm(23,32,a)*sm(133,121,a)
        Y=700-z
        botAt=np.where(x<0,np.interp(a,[26,36,49,65,82,99,114,128],[433,436,428,425,425,430,441,435]),np.interp(a,[26,36,49,65,82,99,114,131],[438,444,439,439,443,451,463,455]))
        topAt=np.where(x<0,np.interp(a,[26,36,49,65,82,99,114,128],[439,438,447,451,451,448,443,442]),np.interp(a,[26,36,49,65,82,99,114,131],[445,446,457,464,469,469,466,460]))
        topShift=np.maximum(upper+3-topAt,0)*sm(topAt+30,topAt,z)
        bottomShift=np.maximum(botAt-lower+4,0)*sm(botAt-20,botAt,z)
        Y+=np.where(v>.51,-topShift,bottomShift)*k
        Y=np.where((v<.47)&(a>30)&(a<115),np.maximum(Y,700-lower+2),Y)
        # Retain the original painted ginger patches, brows, pink nose and muzzle
        # while releasing the lip line to the modeled mouth bag.
        mouthline=404-5*sn(np.minimum(a/48,1)*pi)+8*np.minimum(a/48,1)**4+.1*x
        lipregion=sm(52,43,a)*G((z-mouthline)/6)
        Y+=np.where(z>mouthline,-3,4)*lipregion
        # stay inside the two-tone plush, away from painted headwear
        maxz=532-75*(a/146)**2-8*(a/155)**4
        Y=np.maximum(Y,700-maxz+.45*(Y-(700-maxz)))
        Y=np.minimum(Y,347+4*sm(100,133,a))
        artface=sample(X,Y)
        strength=sm(159,115,a)*sm(349,373,z)*sm(0,12,(1-v)*204)
        strength=np.maximum(strength,sm(105,70,a)*sm(370,412,z)*sm(538,520,z))
        # tone painted cheek shadows and keep the original needle-felt texture
        base=mix(base,artface,strength*sm(0,-60,y))
        # Redraw the crease on the actual rails. Remove the painted upturn
        # from the turnaround, so even the dimple can turn down with the lip.
        ao=ao*(1-sm(71,42,a)*sm(362,389,z)*sm(436,427,z))
        ax=np.abs(u*24-12)
        d=(np.maximum(.28-v,v-.307))*285
        shadow=sm(3.1,3.77,ax)*sm(5.1,4.2,ax)*sm(.44,.384,v)*sm(.21,.263,v)
        patch=mix([241,195,164],[254,223,192],sm(.28,.37,v))+col(grain*.84)
        base=mix(base,patch,shadow)
        creased=np.hypot(np.maximum(ax-3.96,0)*16,np.maximum(0,d))
        base=mix(base,[158,70,43],.51*G(creased/3.7))
        base=mix(base,[60,21,24],sm(1.97,.4,creased))
        base=mix(base,[100,35,26],.46*G((ax-3.90)/.235)*G((v-.311)/.023))
        corner=G((ax-4)/.34)*G((v-.32)/.037)
        base=mix(base,[134,55,32],.43*corner)
        base=mix(base,[64,28,27],.68*G((ax-4)/.17)*G((v-.298)/.026))
        base=mix(base,[143,67,38],.39*G((ax-4.025)/.28)*G((v-.338)/.015))
        base+=col(grain*.23)
        base=mix(base,[255,105,93],disk(a-104,z-418-.11*x,35,14,17)*.26)
        # Thick brow and bright eye aperture. Vertex rows 8 & 9 isolate its full height at blink.
        ax=np.abs(u*24-12)
        r=sat((ax-3)/5)
        top= .576
        bot= .467
        h=(v-bot)/(top-bot)
        eye_part=sm(2.97,3.07,ax)*sm(8.06,7.95,ax)
        iris_x=a-64
        iris_y=z-(448+.105*x)
        dr=np.sqrt((iris_x*1.)**2+iris_y**2)
        pupil=np.sqrt((iris_x*.98)**2+(iris_y-1)**2)
        sclera=mix([255,235,197],[148,79,57],sm(.36,1.07,h))
        iris=mix([104,40,12],[255,170,42],sm(3,-17,iris_y))
        iris+=col(13*sn(np.arctan2(iris_y,iris_x)*22)*sm(11,20,dr))
        iris=mix(iris,[50,17,16],sm(18,20,dr))
        iris=mix(iris,[44,20,21],sm(14,12,pupil))
        iris=mix(iris,[18,10,18],sm(-8,5,iris_y)*.7)
        eyes=mix(sclera,iris,sm(21.5,20,dr))
        eyes=mix(eyes,[255,255,246],disk(iris_x*side+8,iris_y+1.9,3.6,3.5,.75))
        eyes=mix(eyes,[255,248,191],disk(iris_x*side-10,iris_y+7,1.7,1.8,.56))
        eyes=mix(eyes,[85,35,20],sm(.107,.015,h)*.94)
        brdr=sm(-.008,.018,h)*sm(1.03,.95,h)*eye_part
        base=mix(base,eyes,brdr)
        lash=sm(2.93,3.04,ax)*sm(8.44,8.30,ax)*sm(.78,.92,h-.27*sm(7.7,8.4,ax))*sm(1.31,1.20,h)
        base=mix(base,[52,19,15],lash)
        return base*col(1-ao*.35*sm(-3,-73,y)-shade)
    if name=='torso':
        white=sm(.05,-.05,(x/87)**2+((z-192)/91)**2-1+grain*.0035)*sm(-34,-71,y)
        ao+=.58*G((x+57)/58)*G((z-250)/62)*sm(-42,-70,y)+.38*G((z-298)/32)
    elif name.startswith('leg'):
        white=sm(61,44,z+grain*.39+sn(x/18)*3)
        dx=(a-68)
        ao+=.65*G((abs(dx)-23)/3.45)*sm(-49,-99,y)*sm(62,32,z)
        ao+=.16*G(z/11)
    elif name.startswith('arm'):
        white=sm(230,209,z+5*sn(x/17)+grain*.28+ny*6)
    elif name=='tail':
        grain=brush((u-.5)*190,v*533)
        white=sm(-.18,.38,-c(v*7.9*pi+.41*sn(u*pi*4))+grain*.016)
        
    else:
        white=1
    color=fur(x,y,light,white,grain,sat(ao*.78))
    if name.startswith('leg'):
        # Embroidered rose pads visible in a kick.
        dx=a-66
        heel=np.hypot(dx/31,(y+12+7*np.cos(dx*.155))/26)
        toes=np.minimum(np.hypot((np.abs(dx)-31)/12,(y+56)/16),np.hypot(dx/14,(y+68)/18))
        mark=np.minimum(toes,heel)
        felt=mix([191,84,77],[255,160,139],sm(1.2,.45,mark))+col(grain*.54)
        color=mix(color,felt,sm(1.12,.94,mark)*sm(9,3,z))
    glow=sm(.66,1,abs(nx*.96+.13*ny))*sm(-.42,.4,nz)
    color=mix(color,[255,198,124],glow*.3)
    return mix(color,[166,100,147],sm(-.08,-.97,nz)*.16)
def ambient():
    # Cosine-weighted, short-range bounce occlusion baked into the paint.
    occ=np.zeros(len(V))
    bvh=BVHTree.FromPolygons(V,[ids for _,ids,_ in tri],all_triangles=True)
    samples=32
    for i,(p,n) in enumerate(zip(V,N)):
        if not any(n):continue
        normal=Vector(n);t=normal.orthogonal().normalized();b=t.cross(normal)
        for m in range(samples):
            r=sqrt((m+.45)/samples);theta=m*2.39996
            d=normal*sqrt(1-r*r)+r*(t*cos(theta)+b*sin(theta))
            loc,_,_,dist=bvh.ray_cast(Vector(p)+normal*.44,d,104)
            if loc is not None:occ[i]+=(1-dist/112)/samples
    return occ
def bake():
    occ=ambient()
    atlas=np.zeros((1024,1024,3),np.float32)
    filled=np.zeros((1024,1024),bool)
    vv=np.column_stack([V,N,occ])
    for name,(x0,y0,w,h) in charts.items():
        px=[];coeff=[]
        for tag,inds,t in tri:
            if tag!=name:continue
            q=C(t)
            l,b=np.floor(q.min(axis=0)).astype(int)
            r,a=np.ceil(q.max(axis=0)).astype(int)
            py,xx=np.mgrid[b:a,l:r]
            XY=np.stack((xx.ravel(),py.ravel()),axis=1)
            m=np.column_stack([q,np.ones(3)])
            bary=np.column_stack([XY+.5,np.ones(len(XY))])@np.linalg.inv(m)
            pick=bary.min(axis=1)>=-1e-6
            if np.any(pick):
                px.append(XY[pick]);coeff.append(bary[pick]@vv[inds])
        px=np.vstack(px);q=np.vstack(coeff)
        st=(px+.5-[x0,y0])/[w,h];st[:,1]=1-st[:,1]
        rgb=paint(name,st,q[:,:3],q[:,3:6],q[:,6])
        atlas[px[:,1],px[:,0]]=rgb;filled[px[:,1],px[:,0]]=True
    print('UV coverage',np.mean(filled))
    for _ in range(12):
        available=~filled
        for ax,step in [(0,1),(0,-1),(1,1),(1,-1)]:
            mask=np.roll(filled,step,axis=ax)&available
            atlas[mask]=np.roll(atlas,step,axis=ax)[mask];available[mask]=False
        filled=~available
    atlas[~filled]=[222,156,87]
    savepic('tmp/atlas.png',atlas)
if 'reuse' not in args:bake()
