def sat(t):return np.clip(t,0,1)
def smooth(t):
    t=sat(t)
    return t*t*(3-2*t)
def ramp(t,a,b):return smooth((t-a)/(b-a))
def bell(t,w):return np.exp(-np.square(t/w))
def mix(a,b,m):return np.asarray(a)+(np.asarray(b)-np.asarray(a))*np.asarray(m)[...,None]
def tint(c,t):return np.asarray(c)*np.asarray(t)[...,None]
def add(c,t):return np.asarray(c)+np.asarray(t)[...,None]
def interp(t,v,x=None):
    return np.interp(t,np.arange(len(v)) if x is None else x,v)
def pulse(t,width,feather):
    return ramp(abs(t),width+feather*.5,width-feather*.5)
def length(x,y):return np.sqrt(x*x+y*y)
def bytepic(path):
    pic=bpy.data.images.load(os.path.abspath(path))
    buf=np.empty(pic.size[1]*pic.size[0]*4,'f')
    pic.pixels.foreach_get(buf)
    return buf.reshape(pic.size[1],pic.size[0],4)[::-1,:,:3]*255
art=bytepic('concept.png')
print('Concept',art.shape,art[0,0])
def sample(x,y):
    x=np.clip(x,0,1534);y=np.clip(y,0,1022)
    i=x.astype(int);j=y.astype(int)
    return mix(mix(art[j,i],art[j,i+1],x-i),mix(art[j+1,i],art[j+1,i+1],x-i),y-j)
# sky visibility for soft contact shadows
def occlusion():
    bvh=BVHTree.FromPolygons(P,T,all_triangles=True)
    dirs=[]
    for i in range(192):
        n=2*(i+.5)/192-1
        dirs.append(Vector((math.sqrt(1-n*n)*cos(i*2.39996),math.sqrt(1-n*n)*sin(i*2.39996),n)))
    ao=np.zeros(len(P))
    for i,(p,n) in enumerate(zip(P,N)):
        n=Vector(n);q=Vector(p)+n*1.7
        for d in dirs:
            w=d.dot(n)
            if w>.05:
                dist=bvh.ray_cast(q,d,240)[3]
                if dist!=None:ao[i]+=w*(1-dist/240)**1.35/48
    return np.minimum(ao,.85)
N=np.array([list(v.normal) for v in me.vertices])*[1,-1,1]
A=occlusion()
basis=np.column_stack((P,N,A))
size=1024
def bake():
    buf=np.zeros((size,size,7),'f');mask=np.zeros((size,size),bool)
    uv=me.uv_layers.active.data
    area=0
    for poly in me.polygons:
        p,q,r=[np.asarray(uv[li].uv)*[size,-size]+[0,size] for li in poly.loop_indices]
        mat=np.column_stack((q-p,r-p))
        det=np.linalg.det(mat);area+=abs(det)*.5
        assert abs(det)>1e-6,poly.index
        l,t=np.floor(np.minimum(np.minimum(p,q),r)).astype(int)
        h,b=np.ceil(np.maximum(np.maximum(p,q),r)).astype(int)
        jj,ii=np.mgrid[t:b,l:h]
        coords=np.array([ii.ravel()+.5-p[0],jj.ravel()+.5-p[1]])
        a,b1=np.linalg.inv(mat)@coords
        good=(a>=-1e-6)&(b1>=-1e-6)&(a+b1<=1.000001)
        w=np.array([1-a-b1,a,b1]).T[good]
        i=ii.ravel()[good];j=jj.ravel()[good]
        buf[j,i]=w@basis[list(poly.vertices)]
        mask[j,i]=True
    print('area fraction',area/size**2,mask.mean())
    return buf,mask
buf,mask=bake()
# Wax, cloth and silver hair have different highlight widths.
def cloth(x,y):
    return 1.65*np.sin(1.13*x+.16*np.sin(y))+1.9*np.cos(y*1.27+.7*np.sin(x*.2))+1.45*np.cos(.4*x+.44*y)
def strands(t):
    return 4*np.cos(38*t+.6*np.sin(t*22))+3*np.cos(83*t+.8*np.sin(t*26))+2.5*np.sin(137*t)
def silver(c):
    return (c-[165,143,126])*[1.04,1.01,.99]+[162,146,142]
def skin(c):
    return (c-[220,145,109])*[1.05,1.02,1.0]+[220,148,111]
def metal(cx,cy,r):
    x=cx/r;y=cy/r;q=length(x,y)
    a=tint([243,163,54],1+.23*y-.10*x-.22*q*q)
    a=add(a,57*bell(q-.68,.12)+97*bell(length(x+.25,y-.29),.32))
    return mix(a,[122,60,39],ramp(q,.8,1.08))
def daisy(c,x,y,r):
    x=x/r;y=y/r
    a=np.arctan2(x,y)+.25
    p=length(x,y)
    a=(a+pi/5)%(2*pi/5)-pi/5
    X=p*np.sin(a);Y=p*np.cos(a)
    h=length(X/.336,(Y-.58)/.48)
    c=tint(c,1-.44*bell(h-1.06,.24)*ramp(y,1,-.5))
    petal=tint([255,246,216],1.02-.15*h**2+.12*y-.085*bell(X,.062)*bell(Y-.43,.29))
    c=mix(c,petal,ramp(h,1.09,.9))
    return mix(c,metal(x,y,.29),ramp(p,.32,.24))
def teal():
    val=.80+.27*nz+.17*nd-.065*nx
    c=tint([59,169,162],val)
    c=add(c,14*bell(nz-.76,.31)+7*rim-50*ao)
    return c
def headpaint():
    a=abs(u)
    # lightly wash out at temple and chin so no background from the painted guide is caught
    fx=286+x/1.72
    fy=332-(z-1111)/1.737
    # the guided UV at each edge of the forehead follows the actual scalloped silhouette
    topx=interp(a,[0,27,49,74,99,113,131,164,177])
    topy=interp(a,[185,184,215,240,256,261,278,287,315])
    w=ramp(v,9.1,10)
    fx=fx+(286+np.sign(u)*topx-fx)*w
    fy=fy+(topy-fy)*w
    fx=286+np.clip(fx-286,-145,145)
    fy=np.minimum(fy,423-38*(np.minimum(abs(x)/242,1))**2)
    c=skin(sample(fx,fy))
    c=mix(c,[239,147,105],ramp(a,5.2,6.32)*.66+ramp(v,2,.2)*.3)
    c=tint(c,.91+.11*nd+.03*nz-.25*ao)
    # Additional warm freckles, tiny lower catchlight and enamel glints
    X=np.abs(fx-286);Y=fy
    for dx,dy,r in [(84,352,2.25),(93,345,1.9),(98,354,1.45),(74,343,1.28)]:
        c=mix(c,[191,78,51],.62*bell(length(X-dx,Y-dy),r))
    # warm blackberry irises with a small reflected sky light
    eye=ramp(c[:,0],132,80)*bell(X-64,17)*bell(Y-325,13)
    c=mix(c,[125,77,139],.71*eye)
    c=mix(c,[255,240,198],.85*bell(length(X-69,Y-329),1.94))
    c=add(c,6*bell(z-1167,94)-15*bell(v-10,.7)-27*bell(a-6,.41))
    # swept hair from temple to the parting
    uu=abs(u)
    def spline(lines):
        return sum(interp(uu,guide)*sat(1-abs(tt-i)) for i,guide in enumerate(lines))
    tt=np.clip(v-10,0,4)
    hx=spline([[0,28,52,78,105,131,156,173,178],
               [0,28,55,82,107,137,158,178,175],
               [0,31,59,91,119,144,165,174,169],
               [0,27,57,86,109,134,154,166,162],
               [0,28,55,83,109,131,146,156,160]])
    hy=spline([[185,182,215,242,257,261,258,245,232],
               [171,162,201,228,248,254,250,238,223],
               [150,145,173,203,222,230,227,221,217],
               [139,141,161,188,205,215,217,216,215],
               [135,140,153,174,191,207,208,212,214]])
    lock=silver(sample(286+np.where(u<0,-1,1)*hx,hy))
    lock=add(lock,8*bell(v-12.15,.6)-20*bell(v-10.2,.45)-23*bell(v-14,.94)-12*bell(a,.32))
    lock=tint(lock,1-.22*ao)
    # cheek curls below the quiff, brushed towards the ear
    q=np.clip((a-5.94)/2.06,0,1)
    f=np.clip((v-5.82)/4.18,0,1)
    sideX=149+q*60-34*f+18*np.sin(f*pi)*q
    sideY=326-65*f-22*q*q-2*q
    side=silver(sample(285+sideX,sideY))
    side=add(side,-26*bell(f,.15)-22*bell(f-1,.16)-25*bell(q,.14))
    side=tint(side,1-.28*ao)
    prev=hairpaint(True)
    side=mix(prev,side,ramp(v,5.28,6.62)*ramp(a,8,7.44))
    # warmth from the cheeks reflects onto the lowest curl
    c=mix(c,side,ramp(a,5.91,6.08))
    c=mix(c,mix(lock,prev,ramp(a,7.0,8.0)),ramp(v,9.93,10.06))
    # kerchief tie under cheeks
    delta=(a-5.74)*47-15*ramp(v,4,6.56)
    delta=np.where(v>3,delta,length((a/5.74)*270,(v-3)*115)-270)
    td=delta/np.where(v<3,15+13*ramp(a,5.5,1),15)
    m=pulse(td,1,.32)*ramp(v,6.6,6.14)
    c=tint(c,1-.27*bell(abs(td)-1.06,.55)*ramp(v,6.3,5.7))
    return mix(c,tint([46,138,132],.65+.28*bell(td+.14,.84)+.16*nz),m)
def hairpaint(side=False):
    # Comb the locks in physical space so the stroke continues over both charts.
    a=np.arctan2(abs(x),-d)
    t=v/14
    dip=60*np.sin(np.clip(a*1.87,0,pi))**2
    rise=135*smooth((a-1.05)/1.35)
    sweep=(z-1073+dip*.58-rise)/(115+21*np.cos(2.7*a))
    wave=sweep+.045*np.sin(12*a+1.5*sweep)
    stream=sweep+.05*np.sin(5*a+3*sweep)+.008*np.cos(17*a)
    q=np.cos(2*pi*wave)
    p=(1+q)*.5
    root=bell(a,.53)*bell(z-1067,122)
    lig=.84+.146*nz+.112*nd+.05*rim-.26*root+.06*bell(z-1115,96)
    c=tint([222,203,209],lig-.35*ao)
    c=add(c,30*p-35*(1-p)**5-44*bell(v-14,1.58)-23*bell(v-.4,1.47))
    c=add(c,10*np.sin(2*pi*wave)*np.sin(a*3.5)+8*np.cos(2*pi*stream*3.0)*p)
    c=add(c,strands(stream*1.75)+4*np.sin(31*stream))
    return c
def scarfpaint():
    # distance along the curve of the fabric. Distinct double running stitch.
    a=abs(u)
    y=(v-2)*interp(a,[43,47,59,72,95,105,91,85,76],[0,2,4,6,8,12,14,15,16])
    x=u*71*(1-.03*(v-2))
    c=teal()
    softfold=np.cos(2*pi*(u*.53+.11*np.sin(.8*v)+.12))
    c=add(c,(4*softfold-12*(.5+.5*softfold)**5)*ramp(a,4,9)*ramp(v,7,1))
    c=add(c,-34*bell(v,1.1)+10*bell(v-2,.28)-9*bell(v-2.24,.12))
    c=add(c,cloth(x,y))
    for offset in [15,31]:
        dx=(u*2.875+.3*(offset==31)+.5)%1-.5
        d=length(np.maximum(abs(dx)*24-7.2,0),y-offset)
        c=tint(c,1-.28*bell(d-3.5,2.5))
        c=mix(c,tint([251,234,166],.86+.13*nd+.16*nz-.15*bell(y-offset+2,1.7)),ramp(d,4.7,1.6))
    # daisies and the little knots of gold thread
    xx=abs(x)-162
    yy=y-104
    c=daisy(c,xx+.22*yy,yy,56)
    for tx,ty,sz in [(-78,0,10),(-87,22,7.5),(76,-7,10),(97,6,8),(112,-14,6)]:
        X=xx-tx;Y=yy-ty
        r=length(X,Y)
        c=tint(c,1-.34*bell(r-sz,4))
        c=mix(c,metal(X,Y,sz),ramp(r,sz+2,sz-2))
    return c
script("cloth")
def paint(key):
    if key=='face':return headpaint()
    if key=='scarf':return scarfpaint()
    if key=='hair':return hairpaint()
    if key=='bun':
        r=length(u,v)
        return add(silver(sample(1259+u*68,374-v*64)),-49*ramp(r,.65,.96)+20*nz-34*ao)
    if key=='nose':
        r=length(u,v)
        return add(skin(sample(286+x/1.72,332-(z-1111)/1.737)),10*nz+26*bell(length(u+.21,v-.25),.12))
    if key=='neck':return teal()
    if key=='dress':return dresspaint()
    return limbpaint(key)
canvas=np.zeros((size,size,3),'f')
rng=np.random.default_rng(77)
for key,(left,top,width,height,low,high,steps) in chart.items():
    j,i=np.nonzero(mask[top:top+height,left:left+width])
    u=low+(high-low)*(i+.5)/width
    v=1-(j+.5)/height
    v=v*2-1 if steps[0]==-1 else interp(v*steps[-1],np.arange(len(steps)),steps)
    i+=left;j+=top
    x,d,z,nx,nd,nz,ao=buf[j,i].T
    norm=np.sqrt(nx**2+nd**2+nz**2)
    nx=nx/norm;nd=nd/norm;nz=nz/norm
    rim=sat(.5-.6*nd+.45*nz)
    col=paint(key)
    canvas[j,i]=add(col,rng.normal(size=len(j))*1.55)
# extend beyond islands so the base level and mipmaps never sample bare paper
for it in range(14):
    fall=mask.copy()
    for step,axis in [(1,1),(-1,0),(-1,1),(1,0)]:
        m=np.roll(mask,step,axis)&~fall
        canvas[m]=np.roll(canvas,step,axis)[m]
        fall|=m
    mask=fall
canvas[~mask]=[128,90,130]
def save_colors(name,im,path,kind='PNG'):
    h,w=im.shape[:2]
    pic=bpy.data.images.new(name,width=w,height=h,alpha=False)
    rgba=np.ones((h,w,4),'f');rgba[:,:,:3]=np.clip(im[::-1]/255,0,1)
    pic.pixels.foreach_set(rgba.ravel())
    pic.file_format=kind
    pic.filepath_raw=os.path.abspath(path)
    pic.save(quality=98)
    return pic
atlas=save_colors('Primrose',canvas,'tmp/oto.jpg','JPEG')
mat=bpy.data.materials['wax'];me.materials.append(mat)
mat.use_nodes=True;ndtree=mat.node_tree
ndtree.nodes.clear()
bs=ndtree.nodes.new('ShaderNodeBsdfPrincipled');out=ndtree.nodes.new('ShaderNodeOutputMaterial')
imnode=ndtree.nodes.new('ShaderNodeTexImage');imnode.image=atlas
ndtree.links.new(imnode.outputs['Color'],bs.inputs['Base Color'])
ndtree.links.new(bs.outputs['BSDF'],out.inputs['Surface'])
ndtree.nodes.active=imnode
