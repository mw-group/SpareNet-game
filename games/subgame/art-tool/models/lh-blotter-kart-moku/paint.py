import os,sys,math,bpy,mathutils,hashlib
from mathutils import Vector
import numpy as np
from numpy import sin,cos,exp,arctan2,pi,sqrt,abs,minimum as mn, maximum as mx,hypot as length
import model as m
def raster(ob,S):
    N=S*1024
    masks=np.full((N,N),-1,np.int32)
    data=np.zeros((N,N,9),dtype=np.float32)
    normals=np.array([v.normal[:] for v in ob.data.vertices])
    attr=np.concatenate((np.array(m.V),normals,np.array(m.extra)),axis=1).astype('f')
    overlap=[]
    for l,(f,tri) in enumerate(zip(m.F,m.UV)):
        t=np.array(tri,dtype='f')*S-.5
        x0,y0=np.ceil(t.min(0)).astype(int);x1,y1=np.floor(t.max(0)).astype(int)
        if x0>x1 or y0>y1:continue
        a,b=t[1]-t[0],t[2]-t[0]
        det=a[0]*b[1]-a[1]*b[0]
        y,x=np.mgrid[y0:y1+1,x0:x1+1].astype('f')
        x-=t[0,0];y-=t[0,1]
        u=(x*b[1]-y*b[0])/det
        v=(y*a[0]-x*a[1])/det
        w=1-u-v
        loc=(u>=-1e-5)&(v>=-1e-5)&(w>=-1e-5)
        mask=masks[y0:y1+1,x0:x1+1]
        dupe=mask[(mask>=0)&(u>.001)&(v>.001)&(w>.001)]
        if dupe.size:overlap.append((m.ID[l],l,dupe[0],len(dupe)))
        mask[loc]=l
        data[y0:y1+1,x0:x1+1][loc]=np.stack([w[loc],u[loc],v[loc]],1)@attr[list(f)]
    data[:,:,3:6]/=(np.linalg.norm(data[:,:,3:6],axis=2,keepdims=True)+1.e-8)
    print('overlaps',len(overlap),sum(q[-1] for q in overlap),overlap[:12],flush=True)
    assert not overlap
    return masks,data
def occlusion(ob):
    # Collect diffuse visibility at a lower density. Smooth across nearby texels.
    key=hashlib.sha256(str((m.V,m.F,m.UV)).encode()).hexdigest()[:12]
    path='tmp/shadow'+key+'.npy'
    if os.path.isfile(path):return np.load(path)
    ids,attr=raster(ob,1)
    tree=mathutils.bvhtree.BVHTree.FromPolygons(m.V,m.F,all_triangles=True)
    dirs=[]
    for i in range(64):
        z=(i+.5)/32-1
        l=math.sqrt(1-z*z)
        dirs.append(Vector((l*math.cos(i*2.3999632),l*math.sin(i*2.3999632),z)))
    out=np.zeros((1024,1024),'f')
    count=np.zeros_like(out)
    def vis(d):
        if d is None:return 0
        return (1-d/275)/(1+d/125)
    ray=tree.ray_cast
    for j in range(0,1024,2):
        for i in range(j%4//2,1024,2):
            if ids[j,i]<0:continue
            v=attr[j,i]
            n=Vector(v[3:6])
            P=Vector(v[:3])+1.65*n
            L=sum(q*vis(ray(P,d,275)[3]) for d in dirs if (q:=n.dot(d))>.05)
            out[j,i]=L/16
            count[j,i]=1.
    def smooth(x):
        for j in range(3):
            for a in (0,1):x=(2*x+np.roll(x,1,a)+np.roll(x,-1,a))*.25
        return x
    ao=smooth(out)/(smooth(count)+1.e-6)
    np.save(path,ao)
    return ao
def c(x):return np.asarray(x,dtype='f')
def sat(x):return np.clip(x,0,1)
def sm(x):t=sat(x);return t*t*(3-2*t)
def step(a,b,x):return sm((x-a)/(b-a))
def inside(d,w=1.8):return step(w,-w,d)
def g(d,w=1):return exp(-(d/w)**2)
def mix(a,b,t):
    t=np.asarray(t)[...,None]
    return a*(1-t)+b*t if isinstance(a,np.ndarray) and isinstance(b,np.ndarray) else c(a)*(1-t)+c(b)*t
def add(a,b,t):return a+c(b)*np.asarray(t)[...,None]
def mul(a,t):return a*t[...,None]
def grad(t,*ramp):
    return np.stack([np.interp(t,[a[0] for a in ramp],[a[1][j] for a in ramp]) for j in range(3)],1).astype('f')
def capsule(x,y,x1,y1,x2,y2,r=1,r2=None):
    u=x2-x1;v=y2-y1
    t=sat(((x-x1)*u+(y-y1)*v)/(u*u+v*v))
    return length(x-x1-u*t,y-y1-v*t)-(r+(0 if r2==None else (r2-r)*t))
def ellipse(x,y,a,b):return (length(x/a,y/b)-1)*min(a,b)
def star(x,y,R):
    # star with a faceted gold bevel
    t=abs((arctan2(x,y)+pi/5)%(2*pi/5)-pi/5)
    a=length(x,y)*sin(t)
    b=length(x,y)*cos(t)
    k=.48*sin(pi/5);h=1-.48*cos(pi/5)
    q=sat((a*k+(R-b)*h)/(R*(h*h+k*k)))
    return length(a-R*q*k,b+R*q*h-R)*np.sign(a*h+k*(b-R))
def gold(col,d,y,k=1,facet=0,light=0):
    d=d/k;y=y/k
    col=mix(col,[54,16,45],.64*inside(d-4,3))
    col=mix(col,[101,40,37],inside(d-2,1.25))
    metal=grad(y,(-27,[209,93,14]),(-11,[243,136,16]),(9,[255,196,36]),(21,[255,230,88]),(40,[255,210,42]))
    metal=add(metal,[1,.91,.54],facet+light)
    metal=mix(metal,[255,247,174],g(d+2,1.9)*.85)
    metal=add(metal,[28,29,62],g(d+3,4))
    return mix(col,metal,inside(d,1.25))
def badge(col,x,y,R,rays=True):
    x=x*38/R;y=y*38/R
    if rays:
        for i in (-1,0,1):
            d=capsule(abs(x),y,46,i*17,60+9*(i==0),i*23,3.6,4.5)
            col=gold(col,d,y-i*20,.7)
    t=arctan2(x,y)
    facet=11*cos(t*5)+np.sign(sin(5*t))*21*sin(t-.9)+50*g(length(x+8,y-16),8)
    return gold(col,star(x,y,38),y,1,facet)
def save_img(sc,name,pixels,jpg=True):
    h,w=pixels.shape[:2]
    im=bpy.data.images.new('surface',width=w,height=h,float_buffer=True,alpha=False)
    rgb=sat(pixels/255)
    buf=np.ones((h,w,4),'f')
    buf[:,:,:3]=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
    im.pixels.foreach_set(buf.ravel())
    im.update()
    sc.render.image_settings.file_format='JPEG' if jpg else 'PNG'
    sc.render.image_settings.quality=98
    sc.render.image_settings.color_mode='RGB'
    sc.render.dither_intensity=.35
    im.save_render(filepath=os.path.abspath(name),scene=sc)
    bpy.data.images.remove(im)
def bake(sc,ob,S=2):
    ao=occlusion(ob)
    ids,data=raster(ob,S)
    rgb=np.zeros((1024*S,1024*S,3),'f')
    for name in dict.fromkeys(m.ID):
        mask=np.array([t==name for t in m.ID]+[False])[ids]
        yp,xp=mask.nonzero()
        a=ao[yp//S,xp//S]
        arr=data[mask]
        rgb[mask]=brush(name,*arr.T,a)
    valid=(ids>=0).astype('f')
    pic=rgb.reshape(1024,S,1024,S,3).sum(axis=(1,3))
    n=valid.reshape(1024,S,1024,S).sum(axis=(1,3))
    pic/=mx(n[:,:,None],1)
    # extend each painted chart into the mip guard band
    for _ in range(12):
        good=n>0
        more=np.zeros_like(n)
        temp=np.zeros_like(pic)
        for axis in (0,1):
            for k in (-1,1):
                more+=np.roll(good,k,axis)
                temp+=np.roll(pic,k,axis)
        new=(~good)&(more>0)
        pic[new]=temp[new]/more[new,None]
        n[new]=1
    pic[n==0]=[63,35,84]
    save_img(sc,'tmp/Moku.jpg',pic)
    return bpy.data.images.load(os.path.abspath('tmp/Moku.jpg'))
def wood(x,y,z,nx,ny,nz,head=False):
    # Sliced maple with growth rings, fine fleck, and soft amber lacquer
    key=nz*.74-ny*.48-nx*.36
    fill=nz*.42+ny*.62+nx*.37
    lum=key*.58+fill*.39+nz*.21+.14
    if head:lum+=.145
    col=grad(lum,(-1,[141,57,24]),(-.5,[189,93,36]),(-.16,[222,131,49]),(.14,[244,161,68]),(.52,[255,191,97]),(.84,[255,207,124]),(1.3,[255,218,151]))
    col=add(col,[52,51,52],g(key-.98,.105)+.45*g(fill-.84,.08))
    col=add(col,[48,37,14],g(nz+.45,.24)*(.65+.35*ny))
    u=x+12*sin(z*.013+y*.012)+6*sin(y*.03+x*.012-z*.02)
    v=y+9*sin(z*.02+x*.006)+4*sin(x*.04+y*.03)
    q=length((u+38)*1.24,v*.9-46)+.011*(z-1240)+1.5*sin(z*.053+x*.012)+.7*sin(y*.15)
    # fine vertical grain broken into small, slightly wavy arcs
    l=q*.318+sin(q*.08)*1.7+.52*sin(z*.025+x*.05)
    f=q*1.69+.62*sin(q*.6)+sin(z*.12+q*.3)
    w=3.8*sin(l)+4*sin(.42*l)-13*g(sin(l*.5),.126)+7*g(sin((l-.46)*.5),.14)+1.9*sin(f)-4*g(sin(f*.5),.22)
    return add(col,[.68,.84,.64],w*(.68+sin(z*.021+q*.024)**2*.48))
def facepaint(col,x,z,front):
    X=abs(x)
    src=col
    # cheeks, nose, little freckles
    cheek=ellipse(X-144,z-1196,48,34)
    col=mix(col,[253,87,48],.355*g(cheek+19,39))
    col=mix(col,[255,113,66],.34*inside(cheek,5))
    for i,j,r in [(123,1201,4),(149,1212,4.5),(144,1190,3)]:
        spot=length(X-i,z-j)-r
        col=mix(col,[255,201,115],inside(spot-2))
        col=mix(col,[200,78,35],inside(spot,1.2))
    d=ellipse(x,z-1201,21,11)
    col=mix(col,[212,101,21],inside(d,4)*step(1210,1186,z)*.82)
    col=add(col,[36,33,21],g(x+7,10)*g(z-1215,11))
    # cut smile
    t=mn(X,77)
    w=1156+.00455*t*t
    d=length(X-t,z-w)-5.4
    col=mix(col,[247,138,39],.62*inside(d-5,5))
    col=mix(col,[255,229,143],inside(length(X-t,z-w+7)-5.8,3))
    col=mix(col,[122,45,19],inside(d-1.4,1.5))
    col=mix(col,[63,20,15],inside(d+1.5,1.45))
    col=mix(col,[112,37,9],inside(length(X-77,z-1183)-7.8))
    # carved eye cups and upper eyelid
    e=X-95;h=z-1260
    d=ellipse(e-.065*h,h,58,56)
    col=mix(col,[192,84,22],.67*inside(d-8,12))
    col=mix(col,[255,234,160],inside(d-4,2)*step(5,-32,h))
    col=mix(col,[115,45,14],inside(d-2.4,1.6))
    col=mix(col,[59,20,13],inside(d-4,1.6)*step(0,33,h))
    white=grad(h,(-52,[255,235,180]),(-25,[255,250,224]),(8,[255,250,229]),(34,[247,216,168]),(57,[188,118,75]))
    white=mul(white,1-.2*exp(mn(d,0)*.114))
    col=mix(col,white,inside(d,1.5))
    ix=X-84;iz=z-1256
    eye=ellipse(ix,iz,36,44)
    iris=grad(iz,(-42,[137,50,8]),(-33,[213,103,15]),(-15,[117,47,8]),(9,[50,20,20]),(38,[27,14,28]))
    iris=add(iris,[48,42,14],g(iz+29,7)*g(ix,24))
    iris=mix(iris,[28,15,24],inside(ellipse(ix,iz-8,27,31)))
    iris=add(iris,[53,43,51],g(iz-22,12))
    col=mix(col,[52,23,20],inside(eye-3.8,1.4))
    col=mix(col,iris,inside(eye))
    side=np.sign(x)
    glint=length(ix+11*side,iz-18)
    col=add(col,[98,84,94],g(glint,16))
    col=mix(col,[255,255,252],inside(glint-10.4,1.4))
    col=mix(col,[255,231,169],inside(length(ix-14*side,iz+15)-4,1.2))
    # curved tapered brows
    e=X;h=z-1297-7*g(X-91,37)
    d=capsule(e,h,48,0,132,42,9.5,15.8)
    col=mix(col,[127,49,16],.53*inside(d-5,6))
    col=mix(col,[39,14,18],inside(d-1,1.25))
    stroke=grad(h-.5*(X-48),(-11,[50,18,16]),(1,[84,34,20]),(9,[117,58,26]),(16,[75,28,20]))
    col=mix(col,stroke,inside(d+2,1.25))
    return mix(src,col,front)
def fabric(nz,ny,nx,x,y,t):
    col=grad(.48*nz-.25*ny-.31*nx,(-.8,[51,17,83]),(-.45,[75,24,115]),(-.03,[105,42,154]),(.36,[134,55,185]),(.67,[161,83,204]),(.87,[201,115,231]))
    h=y+4*sin(x*.029)+3*sin(t*3.3+x*.014)
    col=add(col,[28,14,27],g(h-18,12)-.65*g(h-4,8)-.7*g(h+25,9))
    col=add(col,[6,4,5],sin(h*2.2)+.45*sin(x*2.7+h*.38))
    return col
def brush(name,x,y,z,nx,ny,nz,a,b,t,ao):
    X=abs(x)
    if name=='head':
        Y=y-250
        # turn a smooth directional gradient across the forehead
        ax=x/237;ay=Y/226;az=(z-1310)/269
        col=wood(x,Y,z,ax,ay,az,True)
        col=add(col,[10,4,-3],g(ax+.43,.3)*g(az-.69,.28))
        col=add(col,[22,16,11],g(ax-.48,.38)*g(az-.68,.34))
        col=mix(col,[249,154,56],.23*g(az+.4,.31)*g(ax,.73))
        col=mul(col,1-.38*g(a-7.12,.61)-.18*g(a-11.88,.46))
        col=facepaint(col,x,z,step(208,126,y))
        d=z-1382+Y*.144
        # creases running away from knot
        r=length(x-118,y-462)
        zz=d+6*g(r,156)*sin(.036*r+1)
        band=fabric(az,ay,ax,Y-x,zz,r*.022)
        band=add(band,[62,33,54],g(r,202)*sin(zz/(3.2+.043*r))-.97*g(r,66))
        band=mul(band,1-.38*g(a-7.6,.82)-.20*g(a-11.46,.5))
        edge=np.interp(a,[7,8,9,10,11,12],[0,6,20,78,93,100])
        edge=mn(edge,100-edge)
        band=mix(band,[53,19,80],inside(abs(edge-10)-6))
        band=mix(band,[255,159,38],inside(abs(edge-11)-3.5,1.15))
        band=mix(band,[255,232,129],inside(abs(edge-12)-1.4,1.2))
        band=add(band,[34,27,38],g(edge-5,2.5))
        band=mix(band,badge(band,x,d-1,33),step(120,82,y))
        col=mix(col,band,step(7.27,7.48,a)*step(11.8,11.56,a))
        return mul(col,1-.44*ao)
    if name in ('tail','knot'):
        if name=='tail':
            u=x-155
            col=fabric(.21+.25*t,ny,nx,u,t*38,.03*x)
            col=add(col,[39,26,40],sin(5.2*t+.015*u)*g(u,168)+.58*g(t-.78,.23))
            col=mul(col,.72+.29*step(0,2,a))
            d=mn((1-abs(t))*38,(5-a)*45)
            col=mix(col,[248,143,31],inside(abs(d-5)-3.1,1.6))
            col=add(col,[86,82,52],g(d-5,1.6))
        else:
            col=fabric(nz,ny,nx,x,z-1352,a*.1)
            u=x-132+(z-1353)*.13
            h=z-1353
            col=mul(col,.72+.45*g(u,27)+.16*g(h-25,16)-.14*g(a-2,7))
            col=add(col,[43,33,51],g(h-19,14)*(g(u-14,13)+g(u+14,10))-.64*g(u-1,4))
    elif name=='thumb':
        col=wood(x,y-250,z,nx,ny,nz)*c([.81,.60,.45])
        col=mul(col,.88+.12*step(0,1,a))
    elif name in ('arm','body'):
        col=wood(x,y-250,z,nx,ny,nz)
        if name=='body':
            col=mul(col,1-.17*g(z-997,34)-.15*g(z-766,27))
            col=add(col,[32,10,2],g(z-994,37))
            joint=mx(step(704,720,z)*step(757,749,z),step(1015,1024,z))
            col=mix(col,[136,54,17],joint*.7)
            col=mul(col,1-.46*g(z-715,4)-.53*g(z-752,5)-.6*g(z-1021,4))
            col=add(col,[68,50,27],g(z-708,4)+g(z-760,5)+.45*g(z-822,22))
        else:
            col=mul(col,.96+.065*sin(a*3+b*12+t*6)+.055*sin(b*22+t*9+.5*a))
            joint=mx(mx(step(3.25,2.9,a),step(5.38,5.88,a)*step(8.42,7.96,a)),step(10.75,11.13,a))
            col=mix(col,col*c([.88,.69,.51]),joint)
            for k in (.32,3.13,5.53,8.23,10.88,12.78):
                w=.11 if k<10 else .16
                col=mul(col,1-.58*g(a-k,w)-.17*g(a-k,3*w))
                col=add(col,[52,45,34],g(a-k-1.8*w,w))
            # shallow carving separating fingers around the wheel
            h=t*67+4*sin((a-14)*1.12)-4*b-3*g(a-16,.42)
            edge=mn(abs(h-21),abs(h+22))
            hand=step(13.58,15.02,a)
            col=mul(col,1-hand*(.34*g(edge,7)+.43*g(edge,1.85)))
            col=add(col,[32,26,21],hand*g(a-16.9,.6)*(g(h,17)+g(h-41,16)+g(h+41,14)))
            col=add(col,[55,37,22],hand*(g(h-14,6)+g(h+28,6))+.32*g(t-.82,.13))
            col=mul(col,1-.115*step(13,14,a))
            col=add(col,[59,45,29],hand*g(a-16.4,.58)*(.72+.25*sin(t*10)))
    else:
        col=kartpaint(name,x,y,z,nx,ny,nz,a,b,t)
    return mul(col,1-mn(.63,ao*.77))
def wings(col,x,y,s=1):
    X=abs(x)/s;Y=y/s
    for i in range(3):
        a=64-6*i;b=241-i*34;h=32-i*30
        dy=Y-h
        d=mx(mx(a-X-abs(h)*.1-dy*.24,X-b-dy*.6),abs(dy)-10)
        col=gold(col,d,dy*2,1.6,0,24*g(dy-6,1.7)+22*g(X-122,26))
    return badge(col,x,y,49*s,False)
def light(col,x,y,r,red=False):
    u=x*65/r;h=y*65/r
    rho=length(u,h)
    col=mul(col,1-.39*inside(rho-71,8))
    col=gold(col,rho-64,h,1.6,0,60*g(h-26,17)*g(u+50,14))
    col=mix(col,[128,48,15],inside(rho-51,1.6))
    if red:
        lamp=grad(h,(-42,[255,134,84]),(-17,[247,37,45]),(8,[220,12,40]),(30,[255,63,55]),(43,[255,131,96]))
        lamp=add(lamp,[60,55,49],g(rho-38,3)+g(h-19,7)*g(u,29))
    else:
        lamp=grad(rho,(0,[255,255,255]),(21,[255,255,219]),(39,[255,221,68]),(45,[255,165,14]),(48,[251,125,16]))
    lamp=add(lamp,[95,130,158],g(u+14,13)*g(h-23,9)+.67*g(rho-40,3))
    col=mix(col,lamp,inside(rho-47,1.6))
    return add(col,[52,21,5],g(rho,76))
def kartpaint(name,x,y,z,nx,ny,nz,a,b,t):
    X=abs(x)
    if name in ('base','under'):
        if name=='under':
            col=add([26,25,42],[13,12,16],(1-(x/600)**2))
            return mix(col,[67,67,84],step(730,770,abs(y)))
        # polished nickel with reflected horizon and a warm bounce from the desk
        Y=abs(y)
        d=mx(X-295,0)
        f=(z-301)+8*sin(x*.014)*g(d-126,53)
        chrome=grad(f,(-71,[78,62,75]),(-61,[179,144,132]),(-45,[225,209,206]),(-18,[142,139,163]),(-3,[97,100,131]),(6,[106,114,149]),(17,[203,211,234]),(31,[255,253,245]),(46,[249,248,255]),(63,[148,151,175]),(70,[115,105,133]))
        band=62*g(X-470,23)+21*g(X-456,61)+34*g(x+.24*f+286,61)-25*g(x+.41*f+345,28)
        chrome=add(chrome,[1,.96,.93],band-34*abs(nx)+44*g(Y-809,32)-16)
        col=grad(z,(230,[17,17,31]),(248,[55,49,63]),(273,[33,29,49]),(321,[45,43,62]),(342,[75,72,89]),(354,[53,52,72]),(365,[28,24,48]))
        col=add(col,[12,12,19],g(z-269,6)+g(z-337,7))
        groove=length(X-401,z-299)
        chrome=mul(chrome,1-.50*inside(groove-21,3)*step(816,851,Y))
        chrome=add(chrome,[91,91,84],inside(groove-14,2)*step(816,851,Y)*(.56+.52*step(305,284,z)))
        return mix(col,chrome,step(738,758,Y))
    if name=='blade':
        d=abs((x+54)%108-54)
        edge=(594+(54-d)*2.06-z)*.46
        steel=grad(z,(500,[63,49,81]),(527,[102,94,122]),(557,[208,194,196]),(572,[92,91,123]),(584,[248,240,221]),(599,[164,168,191]),(635,[206,217,244]),(689,[253,253,252]))
        steel=add(steel,[77,74,71],g(d-14-.19*(z-650),7)*.55+g(edge-3,3)-.8*g(edge-9,3)+.5*g(z-597,4))
        steel=mul(steel,1-.44*abs(nx))
        edge=grad(z,(487,[64,21,96]),(509,[113,43,163]),(527,[162,68,193]),(543,[70,33,106]),(548,[112,63,23]),(555,[245,146,19]),(575,[255,221,57]),(581,[255,245,146]),(585,[148,83,42]))
        edge=mul(edge,1-.36*g(X-322,16))
        return mix(edge,steel,step(580,589,z))
    if name in ('wheel','hub'):
        col=grad(nz,(-1,[29,19,34]),(-.61,[62,50,64]),(-.12,[42,31,52]),(.3,[58,47,66]),(.72,[84,69,80]),(1,[64,55,73]))
        col=add(col,[68,62,52],g(nz-.79,.15)*(.72-.3*nx))
        h=(z-821)*.7924-(y+200)*.61
        u=(y+200)*.7924+(z-821)*.61
        if name=='wheel':
            col=mix(col,[246,177,37],inside(X-13)*step(60,90,h))
            col=mul(col,1-.3*g(X-17,3)*step(60,100,h))
        else:
            d=length(x,h)
            col=mix(col,badge(col,x,h,22,False),step(12,24,u))
        return col
    # violet candy enamel with broad warm reflected light in the bottom edge
    lightness=nz*.67-.14*nx-.1*ny+.1
    col=grad(lightness,(-.9,[39,16,75]),(-.32,[71,30,117]),(-.14,[78,32,134]),(.2,[94,29,149]),(.48,[127,47,179]),(.89,[160,61,201]),(1.2,[199,114,221]))
    col=add(col,[27,20,33],g(z-435,41)-.6*g(z-382,33))
    col=add(col,[1,.79,.98],30*g(y-526,82)*g(z-720,244)+35*g(y+605,146)*g(z-581,122))
    col=add(col,[68,54,47],g(abs(nx)-.62,.11)*step(.38,.83,nz-ny*.38))
    if name=='side':
        # paint a continuous coachline following the rounded outside profile
        pts=np.array([(-873,450),(-868,515),(-827,565),(-699,593),(-499,623),(-362,636),(-261,638),(-167,620),(-78,584),(6,562),(88,556),(286,556),(365,566),(401,601),(417,681),(429,769),(455,842),(499,892),(555,916),(626,919),(691,893),(739,839),(766,773),(777,688),(778,596),(777,513),(773,451),(764,414),(750,388)])
        D=10000.
        for (j,k),(l,h) in zip(pts,pts[1:]):D=mn(D,capsule(y,z,j,k,l,h,0))
        d=mn(D+10*g(y,302),z-352)
        col=add(col,[78,65,66],g(D-21,9)*(.85+.51*sin(y*.013))+.42*g(D-23,26))
        col=add(col,[14,11,22],g(z-471,69))
        col=mul(col,1-.26*g(d-58,9))
        col=mix(col,[255,200,110],inside(abs(d-56)-6,2.5))
        col=mix(col,[255,244,192],.8*g(d-53,3.3))
        col=mul(col,1-.39*g(z-375,19))
        col=wings(col,y+113,z-463,.875)
        return col
    # bonnet, side bolsters and nose
    col=add(col,[56,45,56],g(X-273,18)*g(z-616,60)+.63*g(ny+.5,.13)*step(420,540,z))
    edge=g(X-314,5)
    col=mix(col,[253,202,126],edge*.96)
    col=mul(col,1-.32*g(z-377,23))
    front=y<-787
    if np.any(front):
        ce=col[front]
        H=z[front]
        U=x[front]
        ce=wings(ce,U,H-445,.748)
        ce=light(ce,abs(U)-266,H-455,59)
        col[front]=mix(col[front],ce,step(-833,-884,y[front])*step(560,516,H))
    # bonded yellow strip of tape, ending at the steering column
    d=mx(X-293,y+365)
    fence=step(-68,-132,y)*step(511,560,z)
    col=mul(col,1-.48*inside(d-8,5)*fence)
    tape=grad(y,(-901,[255,139,19]),(-776,[255,196,27]),(-693,[255,238,107]),(-624,[255,223,62]),(-402,[251,182,18]),(-336,[228,146,13]))
    tape=add(tape,[28,29,35],g(d+5,5)+g(X-258,4)+.57*g(d+1,4)+.10*sin(x*1.12))
    tape=mix(tape,[255,246,169],.83*inside(abs(X-236)-6,2))
    col=mix(col,tape,inside(d,2)*fence)
    # padded cockpit
    d=mx(X-200,mx(-y-14,y-391))
    col=mul(col,1-.24*inside(d,12))
    col=mix(col,[52,27,73],.76*inside(d+1,4))
    # rear running lamps
    aisle=(y>710)&(t<.001)&(X>219)
    col[aisle]=light(col[aisle],abs(x[aisle])-273,z[aisle]-515,42,True)
    # tape roll across the back and under the seat
    reveal=step(15.88,16.3,a)
    if np.any(reveal):
        ring=length(y-620,z-680)
        disk=grad(z,(366,[190,84,10]),(476,[231,134,9]),(594,[248,172,8]),(726,[255,203,24]),(891,[255,226,55]),(1019,[255,242,116]))
        disk=add(disk,[9,11,17],.56*sin(ring*.38)+.35*sin(ring*.97)+g(ring-303,3))
        reel=grad(z,(366,[202,104,8]),(450,[236,139,3]),(615,[255,183,3]),(799,[255,219,28]),(938,[255,232,94]),(1019,[255,222,63]))
        reel=add(reel,[48,46,80],g(z-859,56)+g(z-891,15)*.46+g(X-187,6)+g(X-172,4)+.016*sin(x*.83)+.022*sin(x*.37))
        reel=mul(reel,1-.15*g(X-198,8)-.14*g(y-441,45))
        stripe=inside(abs(X-154)-7,2)
        reel=mix(reel,[255,244,152],stripe*.65)
        # Gold foil racing seal
        u=x;h=z-650
        D=length(u,h)
        printmark=mix(reel,[179,82,21],inside(D-99,2))
        printmark=mix(printmark,[255,247,183],inside(D-94,2))
        printmark=mix(printmark,[71,27,109],inside(D-86,2))
        printmark=badge(printmark,u,h,64,False)
        reel=mix(reel,printmark,step(840,878,y))
        reel=mix(disk,reel,step(1,1.74,t))
        col=mul(col,1-.32*reveal*g(X-218,10))
        col=mix(col,reel,step(.07,.24,t)*reveal)
    return col
