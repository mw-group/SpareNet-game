# Paint the atlas in sRGB. Texture coordinates are measured from the upper left.
N=1024
atlas=np.zeros((N,N,3),np.float32)
mask=np.zeros((N,N),bool)
def sat(a):return np.clip(a,0.,1.)
def smooth(a,b,x):
    r=sat((x-a)/(b-a));return r*r*(3-2*r)
def f3(x):return np.asarray(x)[...,None]
def mix(a,b,w):return a+(np.asarray(b)-a)*f3(sat(w))
def plus(a,b,w):return a+np.asarray(b)*f3(w)
def bell(q):return np.exp(-q*q)
def glow(x,y,a,b,u,v):return bell((x-a)/u)*bell((y-b)/v)
def ramp(x,stops):
    xx,y=zip(*stops);return np.stack([np.interp(x,xx,z) for z in zip(*y)],-1)
def box(x,y,w,h):
    global cell
    cell=np.s_[y:y+h,x:x+w]
    mask[cell]=True
    return np.meshgrid((np.arange(w)+.5)/w,(np.arange(h)+.5)/h)
rng=np.random.default_rng(1073)
def noise(x,y,seed=0):
    # C2 interpolated lattice
    ix=np.floor(x).astype(int);iy=np.floor(y).astype(int)
    u=smooth(0,1,x-ix);v=smooth(0,1,y-iy)
    def hash(i,j):
        z=np.sin(i*348.237+j*122.531+seed*32.45)*39912.14
        return 2*(z-np.floor(z))-1
    return (1-v)*((1-u)*hash(ix,iy)+u*hash(ix+1,iy))+v*((1-u)*hash(ix,iy+1)+u*hash(ix+1,iy+1))
def fibres(x,y):
    # combed streaks at brush, lock and short flyaway scale
    return (noise(x*.28,y*.045)*.74+noise(x*.54,y*.057,3)*.45+noise(x*.1,y*.023,1)*.68+noise(x*.8,y*.135,4)*.28)
def circle(x,y,rx,ry,color):
    q=np.s_[y-ry:y+ry,x-rx:x+rx]
    atlas[q]=color;mask[q]=True
def imgdata(path):
    im=bpy.data.images.load(os.path.abspath(path))
    im.colorspace_settings.name='Non-Color'
    d=np.empty(im.size[1]*im.size[0]*4,np.float32)
    im.pixels.foreach_get(d)
    return d.reshape(im.size[1],im.size[0],4)[::-1,:,:3]*255
def sample(im,x,y):
    x=np.clip(x-.5,0,im.shape[1]-1.001);y=np.clip(y-.5,0,im.shape[0]-1.001)
    u=x.astype(int);v=y.astype(int)
    return mix(mix(im[v,u],im[v,u+1],x-u),mix(im[v+1,u],im[v+1,u+1],x-u),y-v)
def paintface():
    # Project the concept's expression onto the orbital and cheek loops.
    im=imgdata('concept.png')
    p=np.zeros((417,417,3));hit=np.zeros((417,417),bool)
    for ids,k in zip(tri,triloop):
        if any(int(i)>=regions[0][1] for i in ids):continue
        uv=np.array([mesh.uv_layers.active.data[i].uv[:] for i in k])*[1024,-1024]+[0,1024]
        lo=np.floor(uv.min(axis=0)).astype(int);hi=np.ceil(uv.max(axis=0)).astype(int)
        x,y=np.meshgrid(np.arange(lo[0],hi[0])+.5,np.arange(lo[1],hi[1])+.5)
        q=np.stack([x,y,x*0+1],axis=-1)@np.linalg.inv(np.c_[uv,np.ones(3)])
        valid=q.min(axis=2)>=-1e-4
        sl=np.s_[lo[1]:hi[1],lo[0]:hi[0]]
        p[sl][valid]=q[valid]@P[ids]
        hit[sl][valid]=True
    X,Y,Z=p[hit].T
    x=X/166;z=(Z-490)/157
    r=np.sqrt(x*x+z*z)
    a=np.arctan2(x,z)
    dark=smooth(-764,-603,Y)
    fuzz=fibres(a*120+r*4,r*210)
    lit=.65+z*.36-dark*.26+fuzz*.028-.18*r**3
    gold=ramp(lit,[(0,(171,69,12)),(.27,(224,119,15)),(.5,(250,164,29)),(.72,(255,195,42)),(.9,(255,218,62)),(1.2,(255,238,117))])
    gold=plus(gold,[13,13,13],fuzz*.48)
    gold=mix(gold,[95,29,20],.63*smooth(-642,-606,Y))
    xx=320+134*x;yy=371-130*z
    expr=sample(im,xx,yy)
    fade=smooth(.99,.866,r)*smooth(-682,-765,Y)
    # Reserve the crest and antenna roots for their own light and shadows.
    fade*=smooth(299,309,yy+36*smooth(22,50,abs(xx-320)))
    fade*=smooth(260,275,yy)
    c=mix(gold,expr,fade)
    c=plus(c,[9,14,8],glow(abs(x),z,.75,.51,.34,.27))
    ao=glow(X,Y,-6,-808,58,50)*smooth(572,616,Z)
    ao+=glow(abs(X),Y,62,-678,17,23)*smooth(575,622,Z)
    c=mix(c,[124,47,12],.41*ao)
    atlas[:417,:417][hit]=c
    mask[:417,:417][hit]=True
def paintbody():
    u,v=box(8,580,1008,436)
    a=(u-.5)*2*pi
    d=v*436
    h=np.cos(a)
    # scallops twist across collar, smaller locks follow the round abdomen
    b=a*12-.46*np.sin(d*.043)-.3
    fur=104*a+np.sin(d*.047+4*a)*1.8+np.sin(a*12+.012*d)*3.1
    brush=fibres(fur,d)
    light=.43+.44*h+.085*np.sin(a*2+1.1)
    shadow=glow(abs(a),d,1.36,158,.34,45)*.83+glow(abs(a),d,.40,220,.32,53)*.83
    shadow+=glow(abs(a),d,.59,280,.39,55)*.43
    tone=light-.62*shadow+.046*brush+.08*bell((d-339)/35)
    tone-=.32*bell((d-118)/21)+.16*smooth(370,416,d)
    yellow=ramp(tone,[(-.55,(120,39,14)),(-.25,(187,64,4)),(0,(224,98,2)),(.25,(248,143,5)),(.55,(255,181,11)),(.75,(255,202,23)),(1,(255,228,74)),(1.25,(255,249,136))])
    yellow=plus(yellow,[3,8,8],brush)
    # irregular, tapering gold flecks
    flick=noise(fur*.18,d*.041,6)+noise(fur*.055,d*.047,6)*.52+.1*brush
    yellow=plus(yellow,[14,21,18],smooth(.58,1.26,flick)*smooth(.03,.7,tone))
    def indigo(q):
        return ramp(q,[(-.65,(18,9,29)),(-.32,(27,14,34)),(0,(36,22,48)),(.23,(45,30,62)),(.5,(58,43,83)),(.70,(69,55,103)),(.9,(90,77,137)),(1.24,(139,129,182))])
    navy=indigo(tone+brush*.044-.10+.14*bell((d-255)/31))
    navy=plus(navy,[8,6,10],brush*.46)
    # A broken boundary with short hairs crossing the edge
    q=d+4.3*np.cos(2*a)+1.4*np.cos(5*a)+noise(fur*.09,d*.032)*3+2*brush
    stripe=smooth(198,201,q)*smooth(291,288,q)
    butt=smooth(374,377,q-.75*brush)
    c=mix(yellow,navy,stripe+butt)
    c=plus(c,[18,13,10],bell((q-293)/3)+bell((q-195)/4))
    # ruff
    puff=(1-np.cos(b))*.5
    ridge=np.sqrt(puff)
    gleam=bell((d-60-5*np.sin(b))/34)
    l=.13+.49*h+.49*gleam+.18*ridge-.60*(1-ridge)**2-.65*bell((d-113)/16)-.56*bell(d/28)
    curl=fur+5*np.sin(d*.064+b*.7)+5*np.sin(.047*d)
    col=indigo(l-.32+fibres(curl,d)*.081)
    col=plus(col,[13,11,22],puff*bell((d-60)/25))
    edge=d-110+3*np.cos(b)+1.0*brush
    c=mix(col,c,smooth(-2,1,edge))
    c=plus(c,[14,16,20],bell((d-339+6*np.cos(a*5))/20)*bell((abs(a)-.83)/.40))
    c=mix(c,[17,8,30],.64*bell((d-422)/2.3))
    sting=indigo(.34+.42*h+.43*bell((a+.41)/.37)-.24*smooth(427,436,d))
    c=mix(c,sting,smooth(423,425,d))
    atlas[cell]=c
    circle(49,389,9,8,[40,26,52])
def paintwing():
    for s in [1,-1]:
        u,v=box(420,8 if s==1 else 215,304,194)
        a=2*pi*v
        x=np.cos(a);y=np.sin(a)
        c=ramp(x,[(-1,(248,224,211)),(-.9,(255,252,237)),(-.68,(185,246,245)),(-.28,(92,212,231)),(.15,(200,246,247)),(.6,(248,240,236)),(.92,(243,225,222)),(1,(226,204,202))])
        c=mix(c,[239,217,241],smooth(.48,.95,u)*.72)
        c=plus(c,[13,14,15],np.sin(u*16+x*3)*.34+fibres(x*60,u*162)*.23)
        c=mix(c,[128,165,211],.26*bell((x+.61)/.18)*bell((u-.49)/.29))
        c=mix(c,[255,255,246],.83*bell((x+.4+.09*np.sin(u*5))/.16)*bell((u-.63)/.33))
        c=mix(c,[255,255,251],.86*bell((x-.31+.11*np.sin(u*6))/.09)*bell((u-.61)/.24))
        # gold leading barb and three tapering branches
        def vein(q,w,alpha):
            nonlocal c
            c=mix(c,[94,113,165],bell((q-w)/(w*1.41))*.60*alpha)
            c=mix(c,[222,131,40],smooth(w*1.23,w*.6,abs(q))*alpha)
            c=mix(c,[255,244,148],bell((q+w*.31)/(w*.73))*alpha)
        vein(x+.18+.19*np.sin(u*5.4),.079-.052*u,smooth(.92,.685,u))
        vein(x-.04-.47*np.sin(u*2.7)-.18*u,.048-.021*u,smooth(.94,.59,u))
        vein(x+.17+.19*np.sin(u*5.4)+.58*np.sin((u-.31)*3.7),.033,smooth(.296,.35,u)*smooth(.83,.56,u))
        vein(x+.18+.19*np.sin(u*5.4)-.88*np.sin((u-.54)*2.3),.035,smooth(.53,.585,u)*smooth(.97,.73,u))
        vein(x-.04-.47*np.sin(u*2.7)-.18*u-.3*np.sin((u-.45)*4.3),.035,smooth(.44,.5,u)*smooth(.76,.59,u))
        c=mix(c,[255,255,255],.79*bell((abs(x)-.855)/.059)*bell((u-.63)/.45))
        c=mix(c,[173,155,181],.56*smooth(.91,1,abs(x)))
        c=mix(c,[87,78,127],.68*bell(u/.16)+.23*smooth(-.1,-.66,y))
        c=mix(c,[255,255,250],.86*glow(x,u,-.54,.71,.092,.11)+.93*glow(x,u,-.45,.843,.075,.022))
        c=mix(c,[229,216,229],smooth(.85,1,u)*.8)
        atlas[cell]=c
        circle(20 if s==1 else 76,395,8,7,[218,207,222])
def paintoars():
    for s in [1,-1]:
        t,b=box(8 if s==1 else 178,420,158,148)
        a=2*pi*b
        # A curled three-finger grip and the thumb tucked underneath
        h=np.sin(a)
        q=t-.065*np.sin(a+.68)-.04*np.sin(2*a-1.1)
        sep=(bell((q-.528)/.024)+bell((q-.728)/.025))*smooth(-.49,.5,h-.51*np.cos(a))
        l=.35+.31*h-.09*np.cos(a)+.18*bell((t-.66)/.3)-.33*bell(t/.18)-.31*bell((t-.33)/.07)-.51*bell((t-1)/.072)
        l+=.14*(bell((q-.454)/.05)+bell((q-.653)/.053)+bell((q-.81)/.059))*smooth(-.75,.5,h)
        l-=.36*sep
        knuckle=bell((q-.645)/.146)*bell((a-3.39)/.59)
        thumb=((q-.605+.074*(a-3.61))/.157)**2+((a-3.58)/.49)**2
        l=l*(1-.30*knuckle)+.34*knuckle-.20*bell((thumb-1)/.33)+.20*bell((thumb-.51)/.42)*bell((a-3.22)/.39)
        l+=.125*bell((q-.825)/.085)*bell((a-2.33)/.68)
        l+=.045*fibres(t*132+np.cos(a)*4,a*29)
        c=ramp(l,[(-.35,(16,9,26)),(.05,(32,18,42)),(.26,(43,27,59)),(.61,(65,51,98)),(.84,(88,74,135)),(1.2,(145,133,190))])
        atlas[cell]=c
        t,b=box(736,400 if s==1 else 479,280,67)
        a=2*pi*b
        pat=fibres(a*11+.41*np.sin(t*19+a*4),t*139)
        l=.47+np.sin(a)*.39+.078*pat-.4*bell(t/.045)-.23*bell((t-1)/.06)
        c=ramp(l,[(0,(80,35,16)),(.35,(146,69,29)),(.65,(186,99,46)),(.89,(222,143,64)),(1.18,(255,206,116))])
        for d in [.052,.938,.981]:
            r=abs(t-d)
            c=mix(c,[50,15,13],.66*bell((r-.022)/.008))
            g=ramp(l+.18*bell((t-d+.01)/.006)-.2*smooth(.012,.023,r),[(0,(122,49,10)),(.4,(212,112,10)),(.76,(252,182,45)),(1,(255,235,138))])
            c=mix(c,g,smooth(.024,.019,r))
        atlas[cell]=c
        t,b=box(736,8 if s==1 else 204,280,184)
        a=2*pi*b
        x=np.sign(np.cos(a))*abs(np.cos(a))**1.2
        d=abs(x)
        l=.53+.145*np.sin(a)-.24*d+.12*np.sin(t*5)-.16*bell(t/.13)
        l+=.07*fibres(143*t-26*d,52*x)+.11*bell((d-.34)/.27)
        c=ramp(l,[(-.22,(17,64,33)),(.12,(42,96,23)),(.36,(77,137,17)),(.65,(123,181,12)),(.89,(167,210,19)),(1.15,(216,236,81))])
        for o in [.15,.36,.59]:
            q=t-o-.12*d-.12*d*d+.025*x
            alpha=smooth(1,.47,d)
            c=mix(c,[44,89,13],.75*bell((q-.013)/.021)*alpha)
            c=mix(c,[213,236,65],.88*bell(q/.012)*alpha)
        c=mix(c,[66,109,18],.86*bell(x/.107))
        c=mix(c,[212,214,37],smooth(.086,.043,d))
        c=mix(c,[254,249,111],.87*bell((x-.015)/.039))
        c=mix(c,[235,248,105],.63*bell((d-.905)/.044))
        c=mix(c,[38,87,17],.74*smooth(.92,1,d))
        c=mix(c,[61,117,23],smooth(.87,1,t)*.7)
        atlas[cell]=c
        circle(371 if s==1 else 397,388,8,8,[79,132,20])
def bake():
    paintface();paintbody();paintwing();paintoars()
    maps()
    polish()
    occlusion()
    soften()
    mask[:]=hit
    for step in range(13):
        for axis in (0,1):
            for shift in [-1,1]:
                edge=(~mask)&np.roll(mask,shift,axis)
                z=np.where(edge)
                src=list(z);src[axis]=(src[axis]-shift)%1024
                atlas[z]=atlas[tuple(src)];mask[z]=True
    atlas[~mask]=[56,38,69]
    im=bpy.data.images.new('honey',1024,1024,alpha=False,float_buffer=False)
    im.colorspace_settings.name='Non-Color'
    im.pixels.foreach_set(np.ascontiguousarray(np.dstack((sat(atlas[::-1]/255),np.ones((1024,1024)))),'f').ravel())
    im.filepath_raw=os.path.abspath('tmp/honey.jpg')
    im.file_format='JPEG'
    im.save(quality=98)
bake()
im=bpy.data.images.load(os.path.abspath('tmp/honey.jpg'))
t,e=emit(oldmat)
tex=t.nodes.new('ShaderNodeTexImage');tex.image=im
t.links.new(tex.outputs[0],e.inputs[0])
setup()
if 'look' in args:
    for i,(a,b) in enumerate([(0,1),(90,0),(179,19),(-90,6),(38,13),(153,52),(3,62)]):
        render('look'+str(i),a,b,1.17,1060,686,(0,-.435,.506))
    render('far',159,46,3.7,800,350,(0,-.435,.445))

