from numpy import sin,cos,exp,sqrt,clip,maximum as mx,minimum as mn
def sRGB(a):return 255*np.where(a<=.0031308,12.92*a,1.055*np.maximum(a,0)**(1/2.4)-.055)
def linear(a):
    a=clip(a/255,0,1)
    return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def readpng(name):
    im=bpy.data.images.load(os.path.abspath(name))
    px=np.empty(im.size[0]*im.size[1]*4,'f')
    im.pixels.foreach_get(px)
    tmp=px.reshape(im.size[1],im.size[0],4)[::-1].copy()
    tmp[:,:,:3]*=255
    bpy.data.images.remove(im)
    return tmp
concept=readpng("concept.png")
def sample(x,y):
    x=clip(x,0,1772);y=clip(y,0,885)
    a=x.astype(int);b=y.astype(int)
    f=(x-a)[...,None];h=(y-b)[...,None]
    return (1-h)*((1-f)*concept[b,a,:3]+f*concept[b,a+1,:3])+h*((1-f)*concept[b+1,a,:3]+f*concept[b+1,a+1,:3])
def col(*v):return np.stack(np.broadcast_arrays(*v),axis=-1)
def mix(c,d,k):return c+(np.asarray(d)-c)*clip(k,0,1)[...,None]
def mult(c,s):return c*np.asarray(s)[...,None]
def ramp(x,a,b):
    t=clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
def edge(x,a,h=1.4): return ramp(x,a-h,a+h)
def gauss(x,w=1):return exp(-(x/w)**2)
def rgb(r,g,b):return np.array([r,g,b])
def rayAO():
    tree=mu.bvhtree.BVHTree.FromPolygons(P,F,all_triangles=True)
    occ=[]
    for p,n in zip(P,N):
        normal=mu.Vector(n).normalized()
        org=mu.Vector(p)+normal*1.15
        a=normal.orthogonal().normalized()
        b=normal.cross(a)
        amt=0
        for j in range(72):
            r=(j+.5)/72
            v=j*2.399963
            ray=normal*math.sqrt(1-r)+math.sqrt(r)*(a*math.cos(v)+b*math.sin(v))
            _,_,idx,dist=tree.ray_cast(org,ray,154)
            if dist is not None:amt+=(1-dist/154)**1.33
        occ.append(amt/72)
    return np.array(occ)
def hair(f,v,hi=1):
    # groups of brush-strokes on the flow of the comb
    mod=f+.10*sin(f*1.9+.031*v)
    thread=(sin(19*mod)+.63*cos(mod*27.2)+.7*sin(mod*38+.015*v)+.4*cos(mod*64.2))
    hl=gauss(v-183+10*cos(1.3*mod),30)*hi
    power=.42+.23*cos(f)+.08*cos(2*f)+.062*thread+.35*hl
    return rgb(36,17,19)+mult(rgb(68,40,29),power)+mult(rgb(28,14,8),hl*mx(0,cos(f*.46)))
def portrait(u,t,x,y,z,nx,ny,nz,ao,dust):
    axis=(u-.5)*40
    q=abs(axis)
    # front view, curved cheek line and protected beard edge
    limit=np.interp(t,[100,150,176,193,206,222,248,276,293,305,316,327],[93,100,102,103,110,118,119,108,87,66,26,3])
    px=clip(x/1.593,-limit,limit)
    # suppress a second hairline from the planar portrait
    px=clip(px,-89-26*ramp(t,148,192),89+26*ramp(t,148,192))
    py=mn(t+2.0*gauss(t-263,13)*gauss(q,1.3),318)
    paint=sample(332.3+px,mx(py,126))
    skin=rgb(255,190,125)+col(4*ny,-21*ny,-14*ny)
    skin+=mult(rgb(0,-26,-13),gauss(t-199,23))
    skin+=mult(rgb(-7,-46,-39),ramp(t,211,327))
    d=sin(t*.031)+sin(q*.87)*.6
    lock=axis*1.87+2*sin(t*.037)+.37*sin(t*.082)
    beard=hair(lock,t-53,.72)*.93
    # sweep the whiskers round towards the ears
    line=208+12*sin((q-7.2)*1.31)-45*ramp(q,9,12)+91*ramp(q,11,14)
    side=mix(skin,beard,edge(t,line,1.5))
    side=mix(side,skin,ramp(q,11.8,13.1))
    face=mix(paint,side,ramp(q,8.1,9.13))
    face=mix(face,beard,ramp(t,292,320)*(1-ramp(q,8.2,11))*.84)
    line=326-25*ramp(q,6,11)-76*ramp(q,10,14)+2*sin(q*2.4)
    face=mix(face,skin,ramp(t,line,line+4))
    face=mix(face,skin,ramp(t,315,330)*ramp(q,10,14))
    # hair across the nape
    b=q-12
    tx=(20-q)*np.sign(axis)
    xx=111*sin(tx*.16)
    yy=clip(135+(t-121)*.9+8*cos(tx*.68),141,256-.0038*xx**2)
    back=sample(1441+xx,yy)
    strand=hair(lock,t,.9)
    back=mix(strand,back,ramp(q,11.7,15.1))
    back=mult(back,1-.27*ramp(t,224,278))
    hairmask=edge(q,8.98+.38*sin((t-115)*.057),.13)*(1-edge(t,213+51*ramp(q,11,16)+18*ramp(q,16,20)-6*cos(1.6*q),2))
    c=mix(face,back,hairmask)
    c=mult(c,1-.18*gauss(t-(213+51*ramp(q,11,16)+18*ramp(q,16,20)),10)*ramp(q,12,16))
    # swept pompadour across top
    ftop=(x*.043+.036*y+.000095*y*y)-2.3*sin(y*.012)+.3*sin(x*.024)
    top=hair(ftop,182+.33*y,1.78)
    ey=clip(78-(z-1321)*.41,45,79)
    cx=clip(x*.46+329,282-(ey-48)*1.24,380+(ey-48)*1.06)
    tuft=sample(cx,ey)
    top=mix(top,tuft,ramp(-y,28,154)*ramp(abs(x),184,94)*.81)
    c=mix(c,top,1-edge(t,86))
    # woven headband, pinched where cloth meets knot
    w=t-101-.55*sin(axis*.85)
    knot=gauss(axis-13,2.3)
    band=rgb(219,36,26)+mult(rgb(36,32,26),gauss(w+6,7))
    band+=mult(rgb(-66,-23,-19),ramp(w,2,20))
    band+=mult(rgb(-42,-14,-11),gauss(w+2+4*cos(axis*1.2),1.6)*knot)
    band+=mult(rgb(31,17,15),gauss(w+4+4*cos(axis*1.2),2)*knot)
    band+=mult(rgb(6,5,4),dust)
    c=mult(c,1-.21*gauss(w-19,6)-.21*gauss(w+18,4))
    c=mix(c,band,edge(w,-16,1)*(1-edge(w,17,1)))
    # shade at temples, fill vs warm key
    return mult(c,1+.078*nz-.035*nx-.22*ao-.06*ramp(t,271,338))
def detail(k,u,v,x,y,z,nx,ny,nz,ao,dust):
    if k.startswith('ear'):
        c=rgb(252,161,94)+mult(rgb(-54,-76,-55),ramp(v,3.37,4.6))
        c+=mult(rgb(3,32,27),gauss(v-2.72,.5))
        c+=mult(rgb(-33,-51,-43),gauss(v-3.86,.33)*(.5+cos(u*6.28)*.44))
        c+=mult(rgb(8,16,15),gauss(v-4.4,.3))
        c+=mult(rgb(-19,-24,-17),gauss(v-4.11,.45))
        c=mult(c,1-.23*gauss(v,.9)+.08*gauss(v-2.32,.7))
    else:
        c=rgb(225,44,30)+mult(rgb(43,37,30),gauss(v-1,.84))
        if k=='knot':
            c+=mult(rgb(-51,-22,-15),gauss(v-2.63,.4))
        else:
            c+=mult(rgb(-62,-23,-16),gauss(v,.82)+gauss(v-4.2,.54))
            f=sin(u*pi*6-.52*v)
            c+=mult(rgb(28,16,13),f*(.46+.56*gauss(v-1,1.1)))
        c+=mult(rgb(5,4,4),dust)
    return mult(c,1+.16*nz-.055*nx-.4*ao)
def cream(d):
    return rgb(255,235,192)+mult(rgb(13,19,30),gauss(d+10,15))-mult(rgb(36,48,42),ramp(abs(d),19,32))
def cloth(x,y,z,nx,ny,nz,ao,dust):
    # a warm orange dye with deeper red in its shadows
    f=.58*nz-.14*nx-.08*ny-1.02*ao+.17*gauss(z-790,103)
    return (rgb(224,82,17)+mult(rgb(53,55,26),f)+mult(rgb(2,1.5,1),dust))
def wave(c,a,n,d):
    # two overlapping rows of concentric waves, then double piping
    t=a*n
    X=((t+.5)%1-.5)*116
    R=sqrt(X**2+(d-15)**2)
    R2=sqrt((58-abs(X))**2+(d+17)**2)
    line=0
    for r in [28,42,56]:
        line=mx(line,1-edge(abs(R-r),3.5,1.9))
    for r in [27,41,55]:
        line=mx(line*(1-ramp(R2,61,58)),1-edge(abs(R2-r),3.8,1.6))
    c=mix(c,c*.79+rgb(81,82,42),line*ramp(d,-3,8))
    c=mix(c,c*rgb(.8,.61,.69),gauss(d+3,2.6))
    c=mix(c,cream(d+13),edge(d,-20)*(1-edge(d,-6)))
    c=mix(c,c*rgb(.47,.36,.61),edge(-d,22))
    return c
def mixval(a,b,k):return a+(b-a)*k
def uniform(u,v,x,y,z,nx,ny,nz,ao,dust):
    c=cloth(x,y,z,nx,ny,nz,ao,dust)
    angle=(u-.5)*pi*2
    a=abs(angle)
    # gathered diagonal folds above belt, loose pleats below
    f=v+17*cos(angle*2+.5)+9*sin(angle*5+.4)
    r=gauss(f-319,10)*gauss(a-1,1)+gauss(f-342,8)*gauss(a-2.16,1)
    b=gauss(f-303,11)*gauss(a-1,1)+gauss(f-332,8)*gauss(a-2.16,1)
    clothline=gauss(a-.94+(v-260)*.002, .035)*gauss(v-238,78)
    c+=mult(rgb(45,34,18),.68*b-.86*r-.69*clothline)
    pleat=sin(angle*12+v*.017)+.35*cos(angle*17-.01*v)
    c+=mult(rgb(11,8,4),pleat*(gauss(v-339,39)+gauss(v-501,63)))
    d=v-316+25*sin(angle*4.3+.2)
    c+=mult(rgb(47,27,15),(.7*gauss(d-6,9)-gauss(d+9,9))*gauss(a-.78,.42))
    c=wave(c,u,13,534-v)
    c*= (1-.46*ramp(v,558,593))[...,None]
    # overlap at front
    m=angle+.51+.00095*(v-510)
    c=mult(c,1+ramp(v,420,445)*(-.22*gauss(m+.04,.027)+.09*gauss(m,.022)))
    # V collar: inner skin, underlapping cream trim, raised outer lapel
    A=x
    curve=87-(912-z)*.925+.00085*(912-z)**2
    D=(A-curve)*.84
    D2=(-A-curve)*.84
    shape=mx(D,D2)
    neck=rgb(240,149,84)+mult(rgb(-58,-57,-37),gauss(v-20,93))
    c=mix(c,neck,(1-edge(shape,-4))*(1-edge(v,200))*ramp(a,1.48,1))
    for d,mask in [(D2,ramp(D,10,-9)),(D,edge(v,27))]:
        mask=mask*(1-edge(v,382))*ramp(a,1.57,1.11)
        light=cream(d)+mult(rgb(-25,-24,-17),gauss(d-24,1.5)+gauss(d+24,1.5))
        out=mult(c,1-.39*gauss(d+34,7)-.32*gauss(d-34,6))
        c=mix(c,mix(out,light,1-edge(abs(d),31)),mask*edge(v,30,3))
    c=mix(c,cream(v-48),(1-edge(v,77-16*gauss(a,1)))*ramp(a,.61,.98))
    c=mix(c,neck,(1-edge(v,26))*ramp(a,.22,.72))
    c=mult(c,1-.19*gauss(v,91)*gauss(a,1.19)-.21*gauss(v-74,8)*ramp(a,.64,1.28))
    c=mix(c,rgb(223,128,70)+mult(rgb(-41,-28,-23),gauss(a,1.2)),(1-edge(v,20,3)))
    # roundel on the back
    xx=-x*1.03;zz=z-781
    rr=sqrt(xx**2+zz**2)
    patch=rgb(255,236,201)+mult(rgb(5,11,14),zz/112)
    patch+=mult(rgb(-28,-39,-34),gauss(rr-106,2))
    patch+=mult(rgb(7,15,16),gauss(rr-101,2))
    # teardrop with a flared base and one glint
    dz=zz+17
    shape=sqrt(xx**2+mn(dz,0)**2)-57+mx(0,dz)**1.54*.0528
    drop=rgb(226,44,31)+mult(rgb(27,16,13),gauss(xx+19,39)*gauss(dz-15,68))
    drop+=mult(rgb(-42,-21,-14),gauss(shape+1,3))
    drop=mix(drop,rgb(255,236,185),1-edge(sqrt((xx+29-dz*.37)**2+((dz-11)*.44)**2),5))
    patch=mix(patch,drop,1-edge(shape,0))
    c=mult(c,1-.36*gauss(rr-111,5)*edge(y,60))
    c=mix(c,patch,edge(y,60)*(1-edge(rr,109)))
    # twisted sash
    belt=v-401
    strand=u*24-.31*cos(belt*.049)+.013*belt
    phase=((strand+.5)%1-.5)
    rope=rgb(252,217,164)+mult(rgb(18,24,30),gauss(belt+9,14))
    rope+=mult(rgb(25,27,24),gauss(phase-.23,.2))
    rope-=mult(rgb(46,52,42),gauss(phase,.096)+.35*gauss(phase+.074,.18))
    rope+=mult(rgb(-35,-40,-31),ramp(abs(belt),12,31))
    c=mult(c,1-.53*gauss(v-430,21)-.36*gauss(v-372,18))
    c=mix(c,rope,edge(v,374)*(1-edge(v,429)))
    return mult(c,1-.24*ao-.033*nx+.055*nz)
def flesh(x,y,z,nx,ny,nz,ao,dust):
    t=.48*nz-.19*nx-.2*ny-ao*.98
    return rgb(250,167,99)+mult(rgb(38,54,40),t)+mult(rgb(5,10,7),gauss(y+39,34))
def sleeve(k,u,v,x,y,z,nx,ny,nz,ao,dust):
    if k[-1]=='L':u=1-u
    a=(u-.5)*pi*2
    c=cloth(x,y,z,nx,ny,nz,ao,dust)
    c=mult(c,1-.15*gauss(v-14,3.1)+.042*gauss(v-21,5))
    d=v-108-38*sin(2*a)
    ridge=gauss(d,10)*gauss(abs(a)-2.1,.7)
    crease=gauss(d-10,10)*gauss(abs(a)-2.1,.7)
    c+=mult(rgb(25,18,12),ridge-1.5*crease+.35*sin(6*a+.4+v*.015))
    c=wave(c,u,6,185-v)
    c=mult(c,1-.57*ramp(v,213,255)-.22*ao)
    skin=flesh(x,y,z,nx,ny,nz,ao,dust)
    skin+=mult(rgb(5,18,17),gauss(v-386,73))
    skin+=mult(rgb(0,-13,-6),gauss(v-462,13))
    skin=mult(skin,1-.46*gauss(v-253,42))
    return mix(c,skin,edge(v,256))
def hand(k,u,v,x,y,z,nx,ny,nz,ao,dust):
    c=flesh(x,y,z,nx,ny,nz,ao,dust)
    a=(u-.5)*pi*2
    h=z-418
    out=abs(x)-327
    f=ramp(h,23,-20)
    radius=sqrt(out*out+h*h)
    for j,d in enumerate([-25,-1,23]):
        line=y-d+4*sin(a+.34)+.15*h
        stop=ramp(h,15+5*cos(j),-4)*ramp(y,35,24)*ramp(-y,39,29)*(.29+.71*ramp(abs(out),16,52))
        c+=mult(rgb(-64,-69,-41),(gauss(line,2.1)+.3*gauss(line,5.2))*stop)
        c+=mult(rgb(20,23,18),gauss(line-7,4)*stop)
    # crease across the palm where the fingers curl in
    h0=h+15-.33*y-.007*y*y
    c+=mult(rgb(-45,-49,-32),(gauss(h0,2.9)+.31*gauss(h0,6))*ramp(out,-15,-43)*ramp(y,46,25))
    # thumb and thumbnail
    R=sqrt(((out+39)*.94)**2+((h-10-.31*(out+39))*.77)**2)
    cut=gauss(R-21,2.8)*(1-ramp(h,1,22))*ramp(-y,17,45)
    c+=mult(rgb(-64,-54,-43),cut)
    c+=mult(rgb(5,15,19),gauss(R,14)*ramp(-y,17,41))
    c+=mult(rgb(0,-18,-8),gauss(h+22,22))
    if k[-1]=='R':
        c=mix(c,rgb(245,149,87)+mult(rgb(12,26,12),gauss(h-13,11)),ramp(abs(y),36,52)*ramp(radius,34,8))
        c=mult(c,1-.16*gauss(h-.3*out+6+.003*out**2,3.6)*ramp(y,26,50)*ramp(radius,52,17))
        c=mult(c,1-.21*gauss(h+.42*out-3+.007*out**2,3.5)*ramp(-y,26,50)*ramp(out,27,-9))
    else:c=mult(c,1-.41*ramp(radius,25,11))
    c=mult(c,1-(.28*ramp(v,173,178)+.28*ramp(v,6,0))*(k[-1]=="L"))
    return c
def lower(k,u,v,x,y,z,nx,ny,nz,ao,dust):
    # dark persimmon-brown cotton shorts
    a=u*2*pi
    f=sin(a*6+sin(v*.04))
    r=gauss(v-119+15*cos(a*3),10)
    c=rgb(99,48,29)+mult(rgb(26,17,13),.64*nz-.31*nx-.42*ny-.76*ao+.22*f-.44*r)
    c=mult(c,1-.42*gauss(v,63)-.28*gauss(u-.502,.008)+.11*gauss(u-.519,.009))
    c=mix(c,cream(v-155)*.97,edge(v,147)*(1-edge(v,160)))
    c=mult(c,1-.59*ramp(v,161,191))
    skin=flesh(x,y,z,nx,ny,nz,ao,dust)
    skin+=mult(rgb(-17,-16,-9),gauss(v-319,24))
    skin+=mult(rgb(-12,-21,-10),gauss(v-226,27)*gauss(y+55,38))
    skin=mult(skin,1-.42*gauss(v-189,45)-.15*gauss(v-439,12))
    # toe roll, painted toenails
    xx=abs(x)-123
    stop=ramp(-y,98,129)
    for p in [-21,6,30,50]:
        l=xx-p+(.09*(z-40))
        skin+=mult(rgb(-105,-93,-58),stop*(gauss(l,2.5)+.22*gauss(l,5)))
    for p,w in [(-40,13),(-7,8),(18,8),(40,6),(57,5)]:
        l=(xx-p)/w
        nail=gauss(l,.75)*gauss(z-52+p*.05,4.1)
        skin+=mult(rgb(11,31,28),stop*nail)
    # padded sandal straps
    d=y+115-abs(xx+19)*1.02
    d=mixval(d,y+116-(xx+19)*1.9,ramp(xx,-18,-29))
    cut=1-ramp(z,58,33)
    cut*=ramp(-y,5,27)*ramp(z,122,102)
    skin=mult(skin,1-.37*gauss(d+15,6)*cut-.38*gauss(d-15,6)*cut)
    thong=cream(d*2.2)+mult(rgb(-6,-28,-40),.7+.55*cos(d*.15))
    skin=mix(skin,thong,cut*(1-edge(abs(d),14)))
    c=mix(c,skin,edge(v,193))
    # lacquered wooden sole and end grain
    q=sin(a*8+z*.41)+.6*cos(a*19+.27*z)
    wood=rgb(180,101,50)+mult(rgb(17,14,10),q*.4+sin(z*1.6+q)+.5*cos(2.83*z+.66*q))
    wood+=mult(rgb(37,36,23),gauss(z-26,4)+gauss(z-8,3))
    wood+=mult(rgb(-64,-47,-33),gauss(z-15,2)+gauss(z-33,4)+.58*gauss(z,5))
    wood=mix(wood,rgb(133,68,36)+mult(rgb(16,11,8),.45*sin(x*.62+y*.09)+.36*sin(x*.84+y*.12)),ramp(v,479,485))
    c=mix(c,wood,edge(v,441))
    return mult(c,1-.23*ao+.052*nz)
def shade(k,*args):
    fn={'face':portrait,'body':uniform,'grip':hand,'leg':lower,'arm':sleeve}.get(k.rstrip("LR"),detail)
    if fn in [detail,hand,lower,sleeve]:return fn(k,*args)
    return fn(*args)
def bary(size):
    ids=np.full((size,size),-1,'i')
    barys=np.zeros((size,size,3),'f')
    for j,tri in enumerate(texuv*size/1024):
        a,b,c=tri
        x,y=np.floor(np.min(tri,axis=0)).astype(int)
        r,t=np.ceil(np.max(tri,axis=0)).astype(int)
        xb,yb=b-a;xc,yc=c-a
        D=xb*yc-yb*xc
        assert abs(D)>.000001
        py,px=np.ogrid[y:t,x:r];px=px+.5-a[0];py=py+.5-a[1]
        u=(px*yc-py*xc)/D;v=(py*xb-px*yb)/D;w=1-u-v
        inside=(w>=-1.e-7)&(u>=-1.e-7)&(v>=-1.e-7)
        ids[y:t,x:r][inside]=j
        barys[y:t,x:r][inside]=np.stack([w,u,v],axis=2)[inside]
    return ids,barys
def bake(factor=1):
    size=1024*factor
    ids,barys=bary(size)
    ao=rayAO()
    rng=np.random.default_rng(57)
    buf=np.zeros((size,size,3),'f')
    mask=ids>=0
    print('atlas usage',mask.mean(),'ao',ao.max())
    for k in charts:
        yy,xx=np.where((tag[ids]==k)&mask)
        for j in range(0,len(yy),140000):
            ix=yy[j:j+140000],xx[j:j+140000]
            ii=ids[ix];tri=F[ii];wt=barys[ix]
            u,v=np.einsum('ijk,ij->ik',UV[ii],wt).T
            x,y,z=np.einsum('ijk,ij->ik',P[tri],wt).T
            nx,ny,nz=np.einsum('ijk,ij->ik',N[tri],wt).T
            av=np.sum(ao[tri]*wt,axis=1)
            dust=rng.normal(0,1.0*factor,len(u))
            c=shade(k,u,v,x,y,z,nx,ny,nz,av,dust)
            buf[ix]=clip(c,0,255)
    # edge bleed for low mips
    for it in range(factor*7):
        for axis,sign in [(1,-1),(1,1),(0,-1),(0,1)]:
            other=np.roll(mask,sign,axis=axis)&~mask
            iy,ix=np.where(other)
            buf[iy,ix]=buf[(iy-(axis==0)*sign)%size,(ix-(axis==1)*sign)%size]
            mask[other]=True
    if factor>1:buf=buf.reshape(1024,factor,1024,factor,3).mean(axis=(1,3))
    return buf
def saveimg(img,name,jpg=False):
    h,w=img.shape[:2]
    im=bpy.data.images.new('print',width=w,height=h,alpha=False,float_buffer=True)
    pixels=np.ones((h,w,4),'f');pixels[:,:,:3]=linear(img[::-1])
    im.pixels.foreach_set(pixels.ravel()); im.update()
    scene.render.image_settings.file_format='JPEG' if jpg else 'PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.image_settings.quality=97
    scene.view_settings.view_transform='Standard'
    scene.render.dither_intensity=0
    im.save_render(os.path.abspath(name),scene=scene)
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    bpy.data.images.remove(im)
if 'reuse' not in argv:
    saveimg(bake(1 if 'draft' in argv else 2),'colour.jpg',True)
im=bpy.data.images.load(os.path.abspath('colour.jpg'))
material(mat,im)
if 'draft' in argv or 'look' in argv:
    show(obj,[0,90,180,-90,-36],.835)
    render('turn',2350,866,4.20,(0,0,.7),6)
else:exec(open('deliver.py').read())
