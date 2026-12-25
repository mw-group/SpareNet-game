"""Gouache and edge work in UV space, with Blender geometry for lighting."""
import bpy,bmesh,numpy as np,os,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from numpy import sin,cos,exp,pi,arctan2,sqrt,abs
import sculpt,bake

def norm(t):
    return t/np.maximum(np.linalg.norm(t,axis=-1,keepdims=True),.00001)
def sat(x):return np.clip(x,0,1)
def smooth(a,b,t):
    x=sat((t-a)/(b-a))
    return x*x*(3-2*x)
def mix(a,b,t):
    f=np.asarray(t)[...,None]
    return (1-f)*a+f*b
def rgb(r,g,b):return np.stack([r,g,b],-1)
def col(x):return np.array(x,dtype='f')
def gauss(t):return exp(-t*t)
def amount(t,c):return t[...,None]*c
def ramp(t,*colors):
    u=sat(t)*(len(colors)-1)
    res=col(colors[0])
    for i,b in enumerate(colors[1:]):
        res=mix(res,b,sat(u-i))
    return res
noisegrid=np.random.default_rng(24).standard_normal((256,256),dtype=np.float32)
def noise(x,y):
    a=np.floor(x).astype(int);b=np.floor(y).astype(int)
    u=x-a;v=y-b
    u=u*u*(3-2*u);v=v*v*(3-2*v)
    def q(i,j):return noisegrid[(b+j)%256,(a+i)%256]
    return (1-v)*((1-u)*q(0,0)+u*q(1,0))+v*((1-u)*q(0,1)+u*q(1,1))
def occlusion(o,samples=68):
    m=o.data
    tree=BVHTree.FromPolygons([v.co for v in m.vertices],[p.vertices[:] for p in m.polygons],all_triangles=True)
    dirs=[]
    for k in range(samples):
        z=(k+.5)*2/samples-1
        a=2*pi*.618033989*k
        dirs.append(Vector((math.cos(a)*sqrt(1-z*z),math.sin(a)*sqrt(1-z*z),z)))
    vals=[]
    for v in m.vertices:
        n=v.normal;p=v.co+n*.005
        occ=total=0.
        for d in dirs:
            l=d.dot(n)
            if l<0:continue
            total+=l
            q,nn,ii,t=tree.ray_cast(p,d,.61)
            if q:occ+=l*(1-t/.61)**1.68
        vals.append((*n,occ/max(.001,total),*v.co))
    return np.array(vals,'f')
def rasterize(body):
    # Barycentric interpolation of the low mesh and its bent normal field.
    val=occlusion(body)
    result=np.zeros((1024,1024,10),'f')
    for f in body.data.polygons:
        i=f.index;rect=sculpt.slots[sculpt.roles[i]][0]
        tri=col(sculpt.charts[i])*rect[2:]+rect[:2]
        a,b,c=tri
        x0,y0=np.floor(tri.min(0)).astype(int);x1,y1=np.ceil(tri.max(0)).astype(int)
        y,x=np.ogrid[y0:y1,x0:x1]
        u=x+.5-a[0];v=y+.5-a[1]
        j,k=b-a;l,m=c-a
        det=j*m-k*l
        assert det>0,(i,det,sculpt.roles[i],tri)
        bx=(u*m-v*l)/det;by=(v*j-u*k)/det
        mask=(bx>=-1e-6)&(by>=-1e-6)&(bx+by<=1.000001)
        pts=result[y0:y1,x0:x1]
        data=val[list(f.vertices)]
        pts[mask,:7]=data[0]+amount(bx[mask],data[1]-data[0])+amount(by[mask],data[2]-data[0])
        pts[mask,7]=1
        tag=sculpt.roles[i]
        if tag in sculpt.bdata:
            m,default=sculpt.bdata[tag]
            co=np.asarray([m.get(idx,default) for idx in sculpt.faces[i]])
            pts[mask,8:10]=co[0]+amount(bx[mask],co[1]-co[0])+amount(by[mask],co[2]-co[0])
    print('painted area',round(100*result[:,:,7].mean(),2))
    return result

def timber(u,v,N,ao,is_tip):
    s=u*18
    z=40+v*12 if is_tip else v*40
    # Three intertwined stems. Accent the outer curve of each with broken,
    # hand laid strokes. Vary the taper of the troughs along their length.
    s=s+.22*sin(1.02*z+.48*sin(2*pi*u))+.13*sin(2*pi*u*4+.55*z)
    s=s+.093*noise(s*.83,z*.42)
    s=s%18
    idx=np.where(s<5,0,np.where(s<11,1,2))
    f=np.where(s<5,s/5,np.where(s<11,(s-5)/6,(s-11)/7))
    arc=sin(pi*f)**.68
    if is_tip:arc=arc*(1-.74*smooth(0,.325,v))+.74*smooth(0,.325,v)
    # The woodgrain is mostly painted along the flow, with a few broken
    # horizontal marks in the light. Short strokes are deliberately sparse.
    x=s*10+1.3*sin(z*1.27+s*.9)+noise(s*2,z)*.77
    grain=noise(x*.22,z*.71)*3.2+noise(x*.78,z*1.66)*3.7+noise(x*1.67,z*4)*2.3
    warm=np.array([1.,.77,.54])
    L=N@norm(col([-.51,-.41,.775]))
    fill=N@norm(col([.68,.63,.36]))
    light=sat(.4+.5*L+.18*fill)
    key=norm(col([-.56,-.77,.44]))
    shin=gauss((f-.448+.126*sin(.73*z+1.1*idx))/.139)
    shine=sat(.04+.91*light+.15*gauss((f-.56)/.34))
    foot=smooth(.1,8,z)
    vshade=1.0 if is_tip else .46+.47*foot+.096*smooth(22,37,z)
    t=sat((.46+.235*light+.092*cos(.7*z)+.134*arc)*arc)
    t*=vshade
    dark=[[42,8,33],[28,6,32],[39,8,31]]
    loud=[[204,64,59],[125,54,107],[166,46,71]]
    mid=[[125,30,48],[71,24,63],[103,24,53]]
    if is_tip:t+=.075*smooth(.01,.29,v)
    base=mix(np.array(dark)[idx],np.array(mid)[idx],sat(2*t))
    base=mix(base,np.array(loud)[idx],sat(2*t-1))
    if is_tip:
        base=mix(base,ramp(t,[62,19,47],[121,28,51],[193,54,58]),smooth(.02,.28,v))
    base+=amount(arc*(light-.41),[76,44,28])
    base+=amount(arc*sat(fill)**3,[11,11,25])
    base+=amount(arc*grain,warm)
    base+=amount(shin*(.29+.85*shine**2)*vshade,[51,32,23])
    base+=amount((sat(N@key)**8+.31*sat(fill)**9)*arc,[23,15,19])
    base-=amount(gauss((f-.243-.063*sin(z*.96))/.038)*arc,[12,7,6])
    if not is_tip:
        # Smaller twisting rib on the broadest of the vines
        groove=f-.671-.096*sin(z*.61)-.017*noise(f*6,z)
        base+=amount((idx==2)*(gauss((groove-.076)/.056)*12-gauss(groove/.032)*22),[1,.6,.49])
    path=f-.404+.135*sin(.73*z+1.1*idx)-.023*noise(f*6,z)
    sparks=noise(f*7+idx*10,z*.63)
    brush=sat(.21+.6*sparks+.32*sin(z*2.1+idx*4))
    base+=amount(gauss(path/.03)*brush*vshade*shine,[58,45,30])
    base+=amount(gauss((path-.052)/.015)*brush*vshade*shine,[35,26,19])
    base+=amount(gauss((f-.108)/.024)*smooth(.18,1.6,noise(s*2,z))*vshade,[26,12,13])
    # Glints, short nicks, and small golden freckles.
    for k in range(3):
        d=noise(x*.545+k*31,z*(3+k*3))
        m=smooth(1.65,2.72,d)*smooth(.19,.83,arc)*shine
        base+=amount(m,[49,32,16])
    # Warm reflected bands on each polished ridge.
    d=f-.382+.086*sin(z*.53+idx*1.52)+.032*noise(x*.04,z*.5)
    eyes=gauss(d/.112)*(.61+.35*sin(.88*z+2*idx)+.31*noise(x*.074,z*.66))
    base+=amount(eyes*sat(.28+light)*vshade,[34,27,19])
    stroke=(gauss(d/.021)+.51*gauss((d-.033)/.011))*sat(eyes*1.2)
    base+=amount(stroke*vshade,[63,46,24])
    # Pair a higher broken reflection with a softer reflected edge on the
    # shadow side. Let the paint taper out rather than outlining every ridge.
    crest=f-.483+.107*sin(.73*z+1.1*idx)+.021*sin(s*2.2+z)
    lit=gauss(crest/.074)*sat(.24+.51*light+.29*cos(.94*z+idx))
    base+=amount(lit*arc,[38,26,14])
    m=gauss((crest-.016)/.018)*sat(.45+.9*cos(.94*z+idx)+.28*noise(x*.19,z))
    base+=amount(m*shine*vshade,[76,60,33])
    # Paired copper flecks and tiny reflective beads of sap.
    if not is_tip:
        for j,k,r in [(1.95,6.2,.115),(3.77,10.9,.082),(13.,13.71,.104),
                (8.23,18.86,.102),(3.3,23.85,.125),(9.2,26.11,.11),
                (13.18,31.45,.113),(2.03,31.03,.125),(14.41,34.38,.078),
                (7.46,37,.099),(17.04,37.71,.082)]:
            left=s-j;h=z-k
            ok=(abs(left)<.51)&(abs(h)<.55)
            if not np.any(ok):continue
            q=left[ok];p=h[ok]
            dot=(gauss(q/r)*gauss(p/(1.46*r))+
                  .79*gauss((q+.157)/(r*.83))*gauss((p-.196)/r)+
                  .71*gauss((q-.203)/(r*.67))*gauss((p-.222)/(r*.8)))
            base[ok]+=amount(dot,[139,107,61])
    base+=amount(gauss((f-.773+.046*sin(z*.95))/.046)*sat(.52+.53*cos(z*.8+idx))*arc,[18,8,11])
    base+=amount((noise(x*.43,z*.84)*6+noise(x*.79,z*.57)*2.7)*arc,[1,.81,.58])
    base+=amount(gauss((f-.86+.023*sin(z))/.046)*arc,[28,12,16])
    if is_tip:
        # One continuous reflection wraps around the curl.
        gleam=sat(N@norm(col([-.4,-.36,.89])))
        base+=amount(smooth(0,.18,v)*(gleam**4+.52*gleam**26),[48,37,20])
    return mix(base,[31,8,33],sat(ao*1.38))
def wax(x,y,k):
    x=(x+.018*sin(k))*1.65
    y=y-.041
    a=arctan2(y,x)
    r=np.hypot(x,y)*(1+.026*cos(a*5+.7*k)+.028*sin(a*3)+.019*cos(7*a))
    outer=.388
    fall=np.hypot(x-.032,y+.059)
    north=-.52*cos(a)+.794*sin(a)
    bg=ramp(.63+.23*y-.12*x,[201,116,53],[255,213,146],[255,248,215])
    edge=np.maximum(abs(x-.018*sin(k)*1.65)/1.65,abs(y+.041))
    # Mitred paper folds, soft shadow from the flap and the returned lower seam
    seam=(y+.041)+.89-.98*abs(x)
    bg+=amount(-gauss((seam+.032)/.049)*63+gauss((seam-.024)/.048)*20,[.82,1,.84])
    f=(y+.041)+.11-.675*abs(x)+.006*cos(x*5)
    bg+=amount((-79*gauss((f+.026)/.05)-38*gauss((f+.08)/.12)),[.82,1,.92])
    flap=ramp(.6+.15*y-.12*x,[229,165,83],[255,225,176],[255,252,228])
    flap+=amount(gauss((f-.072)/.042)*21-gauss((f-.009)/.022)*31,[.76,.9,1])
    bg=mix(bg,flap,smooth(-.014,.012,f))
    bg=mix(bg,[117,46,40],.68*gauss(np.maximum(fall-.358,0)/.092))
    bg+=amount(gauss((edge-.923)/.045)*18-gauss((edge-1)/.041)*36,[.6,1,.99])
    bg=mix(bg,[161,74,37],smooth(.975,1.048,edge))
    wax=ramp(.48+north*.17+.08*cos(r*10),[101,11,27],[202,31,39],[255,99,64])
    wax+=amount(gauss((r-.323)/.042)*(16+60*north),[1,.79,.51])
    wax+=amount(gauss((r-.275)/.028)*(-12-44*north)-gauss((r-.39)/.039)*58,[.89,.62,.46])
    wax+=amount(gauss((r-.337)/.019)*sat(north)**4,[50,82,61])
    # The stamp is a tiny heart pressed into the wax.
    def heart(x,y):return np.hypot(x*.9,y-.08*sqrt(abs(x)*11))-.118
    mark=heart(x,y+.047)
    wax+=amount(gauss((mark-.013)/.028)*41-gauss((heart(x-.017,y+.082))/.037)*57,[1,.75,.55])
    return mix(bg,wax,smooth(.402,.374,r))
def paper(u,v,N,ao,k):
    x=(2*u-1)/.81;y=(2*v-1)/.81
    t=np.maximum(abs(x),abs(y))
    color=wax(x,y,k)
    depth=1-smooth(1.,1.18,t)
    edge=ramp(depth,[52,14,38],[93,32,39],[194,108,54])
    color=mix(edge,color,smooth(1.103,1.012,t))
    return mix(color,[77,26,39],sat(ao*.74))
def bloom(u,v,N,ao,k):
    x=(2*u-1);y=(2*v-1)
    rad=np.hypot(x,y);a=arctan2(y,x)
    face=sat(.51+N@norm(col([-.4,-.33,.83]))*.46)
    leaves=sin(5*a+.4+rad*5)
    base=ramp(sat(.24+leaves*.17+.7*(1-rad)+.15*face),[39,11,41],[98,29,54],[145,43,60])
    # Folded petals, painted from the outside in. Every whorl has a cast
    # shadow, a cool velvety heel, a warm turned lip and two hairline glints.
    blush=1 if k==0 else .52
    for j,(n,ph,r,w) in enumerate([(5,.32,.773,.103),(5,3.6,.602,.124),(4,1.25,.412,.106),
                                 (3,3.91,.272,.071),(3,.92,.159,.065),(2,3.35,.081,.034)]):
        phi=n*a+ph-.47*k+6.1*(rad-r)
        arc=(phi+pi)%(2*pi)-pi
        edge=r+w*(.778*cos(phi)+.27*sin(phi)-.21*sin(2*phi+.7))+.012*sin(3*a+2*j)+.022*cos(2*a-j)
        t=edge-rad
        curl=smooth(.12,0.,t)
        lip=gauss((t-.016)/.025)
        turn=gauss((t-.048)/.064)
        key=sat(.49+.19*cos(phi-.3)+.186*y-.128*x+.13*face)
        tone=sat(.077+j*.092*blush+.268*key+.28*curl+.148*turn+.089*lip+.067*gauss((arc+.45)/.85))
        shade=gauss((t-.018)/.052)*sat(.44+.54*sin(phi+1.8))
        petal=ramp(tone,[95,17,47],[187,42,62],[238,85,91],[255,143,120],[255,201,157])
        petal+=amount(shade,[26,27,19])
        base=mix(base,[103,21,46],gauss(np.minimum(t,0)/(.071/(1+j*.32)))*.71)
        base=mix(base,petal,smooth(-.004,.009,t))
    core=gauss(rad/.266)
    if k==0:
        base=mix(base,[255,241,170],.936*core)
        base+=amount(gauss((rad-.19)/.225),[16,11,4])
        base+=amount(gauss((rad-.626)/.198)*sat(.54+.6*cos(5*a+rad)),[19,5,3])
    else:base=mix(base,[124,28,54],.37*core)
    return mix(base,[40,8,32],sat(ao*.77))
def thorn(u,v,N,ao,k):
    l=N@norm(col([-.56,-.34,.76]))
    f=N@norm(col([.72,.57,.32]))
    shade=.247+.22*l+.074*f+.409*v
    shade+=.134*sin(2*pi*u+.57*k)
    c=ramp(shade,[104,43,30],[171,76,31],[238,146,42],[255,198,78],[255,238,161])
    c+=amount((sat(l)**7+gauss((u-.36+.052*v)/.036))*sin(v*pi),[43,57,41])
    c+=amount(gauss((u-.408+.051*v)/.018)*sin(v*pi),[31,25,15])
    c+=amount(gauss((v-.299)/.042)*.83,[34,23,12])
    c+=amount(gauss((u-.263+.094*v)/.024)*gauss((v-.677)/.335),[67,59,41])
    c+=amount(gauss((u-.289+.087*v)/.014)*gauss((v-.638)/.188),[59,57,32])
    c+=amount(gauss((v-.207)/.022),[21,8,0])
    heel=ramp(sat(v*4),[59,15,38],[108,33,45],[102,39,32])
    c=mix(heel,c,smooth(.144,.225,v))
    return mix(c,[62,23,31],sat(ao))
def leaf(u,v,N,ao,k):
    x=abs((u*4)%2-1);t=v-.26*x-.068*sin(x*3.6)
    c=ramp(.41+.26*(1-x)+.18*v+.23*(N@norm(col([-.54,-.43,.86])))+.083*sin(4*pi*u),
      [21,22,37],[22,61,64],[47,107,92],[126,162,102])
    veins=gauss(x/.071)+.52*gauss((((t+.072)%.225)-.112)/.023)*(1-x)
    c+=amount(veins,[69,54,33])
    c+=amount(gauss((x-.779)/.138)*v,[12,19,11])
    return mix(c,[35,14,36],sat(.98*smooth(.3,.015,v)+ao))
def paint(body):
    attr=rasterize(body)
    mask=(attr[:,:,7]>0)
    pic=np.zeros((1024,1024,3),'f')
    for name,(rect,k) in sculpt.slots.items():
        x0,y0,w,h=rect
        part=np.s_[y0:y0+h,x0:x0+w]
        m=mask[part]
        y,x=np.where(m)
        u=(x+.5)/w;v=(y+.5)/h
        data=attr[part][m]
        N=norm(data[:,:3]);ao=data[:,3]
        if name in ['wood','curl']:c=timber(u,v,N,ao,name=='curl')
        elif name=='root':c=col([55,23,46])
        elif name.startswith('post'):c=paper(u,v,N,ao,k)
        elif name.startswith('bloom'):c=bloom(u,v,N,ao,k)
        elif name.startswith('gold'):c=thorn(u,v,N,ao,k)
        else:c=leaf(u,v,N,ao,k)
        if name in sculpt.bdata:
            orig=timber((data[:,8]/18)%1,data[:,9]/40,N,ao,False)
            if name.startswith('post'):
                fade=smooth(1,.855,2*np.maximum(abs(u-.5),abs(v-.5)))
                c=mix(orig,c,fade)
            elif name.startswith('bloom'):
                press=2*np.hypot(u-.5,v-.5)
                c=mix(orig,c,smooth(.967,.805,press))
            elif name.startswith('gold'):
                c=mix(orig,c,smooth(.012,.162,v))
            else:c=mix(orig,c,smooth(.005,.239,v))
        patina=noise(x*.15,y*.199)*1.43+noise(x*.86,y*.72)*1.63
        pic[part][m]=c+amount(patina,[1,1,.87])
    pic=bake.expand(pic,mask.copy(),9)
    pic[~np.any(pic,axis=-1)]=[62,22,44]
    material(body,np.clip(pic/255,0,1))
def material(body,p):
    im=bpy.data.images.new('Paint',width=1024,height=1024,alpha=False)
    arr=np.ones((1024,1024,4),'f');arr[:,:,:3]=p
    im.colorspace_settings.name='sRGB';im.pixels.foreach_set(arr.ravel())
    path=os.path.abspath('tmp/briar.jpg')
    sc=bpy.context.scene;sc.render.image_settings.quality=94
    im.filepath_raw=path;im.file_format='JPEG';im.save(quality=94)
    bpy.data.images.remove(im)
    im=bpy.data.images.load(path,check_existing=False);im.pack()
    mat=bpy.data.materials.new('body');mat.use_nodes=True
    mat.use_backface_culling=True
    nodes=mat.node_tree.nodes
    tex=nodes.new('ShaderNodeTexImage');tex.image=im;nodes.active=tex
    mat.node_tree.links.new(tex.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
    body.data.materials.append(mat)
    print('JPEG bytes',os.path.getsize(path))
