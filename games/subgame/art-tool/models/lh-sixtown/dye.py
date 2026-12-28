import bpy,os
import numpy as np
from numpy import pi,sin,cos,exp,sqrt,arctan2,maximum,minimum
import sculpt as sc
tau=2*pi
def clip(t):return np.clip(t,0,1)
def sm(t):
    t=clip(t)
    return t*t*(3-2*t)
def grad(t,a,b):return sm((t-a)/(b-a))
def fall(x,w):return exp(-(x/w)**2)
def spot(x,y,w,h):return exp(-((x/w)**2+(y/h)**2))
def mix(a,b,t):
    return np.asarray(a)+(np.asarray(b)-a)*np.asarray(t)[...,None]
def add(a,t):return a+np.asarray(t)[...,None]
def mul(a,t):return a*np.asarray(t)[...,None]
def picture(x,y):
    x=np.clip(x-.5,0,2170.99); y=np.clip(y-.5,0,722.99)
    i=x.astype(int);j=y.astype(int)
    k=x-i;l=y-j
    return mix(mix(ref[j,i],ref[j,i+1],k),mix(ref[j+1,i],ref[j+1,i+1],k),l)
def coin(C,x,y,r):
    # shadow, bevel, rolled edge and domed brass
    a=x/r;b=y/r
    d=np.hypot(a,b)
    C=mul(C,1-.54*fall(np.hypot(a-.035,b+.12),1.19))
    g=add(mix([169,79,24],[255,212,83],clip(.47+.55*b-.21*a)),34*fall(d-.85,.08)-53*fall(d-.71,.058)+66*spot(a+.32,b-.35,.36,.31)+25*fall(d-.97,.035))
    return mix(C,g,grad(d,1.06,.95))
def blue(h):
    return mix(mix([20,26,74],[38,89,189],clip(h)),[85,159,255],clip(h-1))
def earpaint(x,y,z,light):
    X=abs(x)
    r=np.sqrt(((z-1.35)/.098)**2+((y+.067)/.073)**2)
    skin=add([241,164,120],18*light+7*fall(z-1.32,.082)-12*grad(z,1.32,1.19))
    hair=add([90,40,24],21*light+6*cos(132*(z+y*.32))+5*sin(62*(z+y*.57)))
    edge=y+.025+.052*grad(z,1.31,1.18)+.018*sin((z-1.3)*16)+.123*grad(z,1.37,1.48)
    base=mix(skin,hair,grad(edge,-.024,.018))
    inside=grad(r,1.115,.923)
    shell=add([251,153,107],24*light+31*fall(r-.802,.159)-44*fall(r,.693))
    e=sqrt(((z-1.353)/.079)**2+((X-.503)/.054)**2)
    f=grad(y,-.059,-.12)
    shell=add(shell,(-51*fall(e,.63)+24*fall(e-.96,.23)+11*fall(e-.193,.21))*f)
    shell=add(shell,-11*fall(r-1,.12)+22*spot(y+.094,z-1.326,.027,.033))
    shell=mix(shell,[166,65,39],.56*spot(y+.070,z-1.37,.037,.041))
    shell=add(shell,18*fall(r-.49,.14)*grad(z,1.38,1.32))
    return mix(base,shell,maximum(inside,grad(X,.466,.519)*grad(z,1.47,1.418)))
def paint_part(ch,points):
    x,y,z,nx,ny,nz,u,v,dx,dy,ao=points.T
    a=arctan2(x,-y)
    t=abs(a)
    X=abs(x)
    light=-.36*nx-.34*ny+.76*nz
    if ch=='head':
        # the pigment of the face follows the loft, with source-space
        # coordinates running on the cheeks right over the sculpted nose
        r=abs(dx)
        lower=grad(dy,342,388)
        col=picture(459.5+dx*(1-.35*lower),minimum(383.,dy))
        peach=add(mix([208,113,73],[255,201,155],clip(.78+.47*light-.65*lower)),10*fall(z-1.34,.081))
        C=mix(col,peach,maximum(grad(r,111,135),grad(dy,367,384)))
        # back and sides of swept chocolate hair
        f=grad(t,1.42,2.75)
        hy=clip((z-1.13)/(.483+.061*cos(a)))
        back=picture(1713-x*276,374-101*hy+16*abs(sin(a))**2)
        side=picture(1124+np.clip(y*202,-83,100),np.clip(349-103*hy+14*sin(t+1),255,338))
        warm=add([106,52,32],14*sin(36*hy+6*sin(a*4))+5*sin(153*hy+a*9)+19*light)
        # back hair base near neck, highlights on locks
        back=mix(warm,back,grad(hy,.025,.3)*grad(abs(x),.49,.405))
        Cback=mix(warm,back,grad(t,1.61,2.19))
        wave=.45-.39*grad(t,1.44,1.95)-.2*grad(t,1.87,2.3)+.13*fall(t-1.34,.105)
        hair=grad(hy,wave-.018,wave+.015)*grad(t,1.14,1.39)
        C=mix(C,Cback,hair)
        # locks over ears and temples
        sy=clip((z-1.407)/(.213+.054*cos(a)))
        sx=np.clip((t-.77)/1.14,0,1)
        lock=picture(557+71*sx,282-sy*53-9*sx+10*sx*sy)
        edge=.26+.51*grad(t,1.43,.68)-.14*fall(t-1.15,.16)
        mask=grad(sy,edge-.04,edge+.025)*grad(t,.72,.93)*grad(t,2.07,1.6)
        lock=mix(lock,warm,maximum(grad(lock[:,2]-lock[:,0],-49,-21),grad(lock[:,2],62,85)))
        C=mix(C,lock,mask)
        C=mix(C,peach,grad(t,1.16,1.35)*grad(t,1.56,1.41)*grad(z,1.446,1.38))
        C=add(C,-15*fall(z-1.128,.039)-6*grad(z,1.54,1.66))
        m=grad(t,.955,1.235)*grad(t,2.27,1.89)*grad(z,1.51,1.45)*grad(z,1.13,1.169)
        C=mix(C,earpaint(x,y,z,light),m)
        C=add(C,24*spot(r-54,dy-269,3.4,4.3)+37*spot(r-6-52,dy-287,2.75,2.75))
        # stippled warm cheeks just below the lower eyelid
        C=mix(C,[250,117,77],.18*spot(r-99,dy-312,17,14)*grad(t,1.11,.81))
        C=add(C,12*spot(r-12,dy-287,9,6))
        # triangular sideburns
        b=grad(z,1.321,1.468)
        w=grad(abs(y+.168+.035*b),.006+.069*b,.066*b-.007)*grad(z,1.33,1.404)*grad(z,1.53,1.45)*grad(t,.88,1.221)
        C=mix(C,add([101,47,28],13*cos(139*y+z*37)+21*light),w)
        C=mul(C,1-.18*grad(t,1.04,1.28)*grad(t,1.91,1.412)*fall(z-1.427,.023))
        C=mul(C,.99+.056*light-.21*grad(v,.92,1)-.11*grad(v,.086,0))
    elif ch.startswith('ear'):
        # use the shell of the outer ear for the helix highlight
        a=(u-1/14)*tau
        C=mul(earpaint(x,y,z,light),.99+.056*light)
    elif ch=='hat':
        # seams, pressed radial folds, velvet sheen
        l=1.00+.582*nz-.18*nx-.105*ny
        l+=.25*sin(6*a+.93)*fall(v-.46,.15)+.07*sin(11*a-v*8)*fall(v-.31,.13)
        l-=.42*grad(v,.396,.21)+.15*grad(v,.7,1)
        l+=.38*spot(x+.22,y+.31,.147,.178)
        C=blue(l)
        dist=abs(sin(3*a+pi/2+.08*sin(v*7)))
        seam=(fall(dist,.02)*-15+fall(dist-.047,.026)*7)*grad(v,.485,.61)*grad(v,.9,.78)
        C=add(C,seam)
        C=add(C,9*spot(x+.189,y+.101,.167,.159)-12*spot(x-.334,y-.11,.094,.15))
        C=add(C,(6*sin(a*21-v*8)+2*sin(a*34+v*13))*fall(v-.331,.059))
        band=add([26,39,78],light*12+16*fall(v-.059,.016)+16*fall(v-.156,.011)-16*fall(v-.18,.022))
        b=(v-.12)/.024
        braid=sin(a*78-2.1*b)+.25*sin(2*a*78-4.2*b+.6)
        G=add(mix([171,88,21],[255,208,73],clip(.59+b*.46)),25*braid+47*fall(b-.46,.25))
        band=mul(band,1-.49*fall(b+.27,1.37))
        band=mix(band,G,grad(abs(b)-.07*braid,1.07,.88))
        C=mix(C,band,grad(v,.231,.183))
        C=coin(C,(t-1.11)*.492,(v-.118)*1.14,.045)
        # Enamel winged-post insignia taken from the concept art.
        ex=a*136;ey=(v-.299)*309
        badge=picture(np.clip(459+ex,372,546),np.clip(122-ey,85,166))
        gold=grad(badge[:,0]-badge[:,2],-5,21)*grad(abs(ex),86,81)*grad(abs(ey),40,36)
        C=mul(C,1-.42*spot(ex-2,ey+15,59,29))
        C=mix(C,badge,gold*grad(ey,-38,-30)*grad(ey,-24,-17)**(grad(abs(ex),38,43)))
    elif ch=='bill':
        T=grad(v,.4,.62)
        C=add([29,32,63],(16+14*nx)*T+21*fall(v-.515,.036)-19*fall(v-.585,.029)+7*fall(v-.621,.026)-14*grad(v,.82,.93))
        C=add(C,28*spot(x+.13,v-.657,.115,.138)+29*fall(v-.516,.024)+12*fall(v-.596,.012))
        C=add(C,12*fall(v-.616,.01)*grad(cos(195*x),-.37,.18))
    elif ch=='coat':
        l=1.09+.46*light+.128*cos(6*a+.25)*grad(z,.88,.43)
        l-=.3*grad(v,.135,0)+.23*grad(z,.84,1.05)
        # hanging folds and occlusion at sleeve seam
        l-=.24*fall(sin(a*4.5+z-.6),.24)*grad(z,.8,.44)
        l+=.19*fall(sin(4*a+.39*z+1.04),.33)*grad(z,.73,.45)
        l-=.11*fall(sin(7*a+z+.36),.29)*fall(z-.602,.164)
        l-=.63*spot(t-1.55,z-.803,.343,.158)
        l-=.4*spot(x-.122,z-.63,.31,.28)*grad(y,.05,.26)
        C=blue(l)
        # hem
        h=(v-.099)/.041
        C=add(C,-46*fall(h-1.12,.17)+17*fall(h-1.39,.13))
        C=mix(C,add([232,166,44],light*28+48*fall(h-.36,.44)-28*fall(h+.94,.23)+25*fall(h-.89,.1)),grad(h,1.05,.89))
        C=mul(C,1-.53*grad(v,.072,.01))
        front=grad(y,0,-.14)
        C=add(C,front*(-38*fall(x+.097,.008)+17*fall(x+.087,.007))*grad(v,.135,.155))
        for zz in [.575,.735]:
            C=coin(C,x,z-zz+1-front,.048)
        # the leather shoulder strap winds around to the satchel
        length=minimum(t,pi/2)
        center=.86-.19*a+.035*a**2
        center=np.where(a>1.47,.651,center)
        ds=(z-center)/sqrt(1.28)
        sb=grad(a,-1.19,-.69)*grad(a,2.50,2.24)
        # back strap
        ds=np.where((y>0)&(x<0),x+.157-.56*(1.-z),ds)
        sb=np.where((y>0)&(x<0),grad(z,.9,.951)*grad(t,1.9,2.35),sb)
        C=mul(C,1-.48*fall(ds+.016,.052)*sb)
        d=abs(ds)
        G=add([149,74,35],light*18-38*fall(d-.033,.005)+22*fall(d-.029,.004)+20*ds/.04)
        G=add(G,81*fall(d-.024,.0026)*grad(cos(121*a+87*z),-.64,.02))
        C=mix(C,G,grad(d,.041,.035)*sb)
        # buckle
        p=(a-.48)*.36-.414*ds
        b=maximum(abs(p)-.046,d-.04)
        C=mix(C,add([238,164,48],34*fall(b,.002)),grad(abs(b),.009,.004)*grad(a,0,.35))
        C=mix(C,[66,30,21],grad(np.hypot(((p+.018)%.045)-.0225,ds),.006,.003)*grad(a,.57,.63)*grad(a,1.05,.92))
        C=mix(C,[252,194,80],grad(d,.005,.001)*grad(p,-.054,-.047)*grad(p,.009,.002))
        # knotted scarf
        red=add([200,25,37],22*light+23*sin(69*(v-.87)+sin(a*4))-32*fall(v-.877,.009))
        red[:,0]+=21+13*cos(a*3)
        C=mix(C,red,grad(v,.786,.813))
        xx=459+x*311;yy=409-(z-1.022)*301
        bow=picture(np.clip(xx,383,535),np.clip(yy,390,476))
        redmask=grad(bow[:,0]-bow[:,2],42,85)*grad(abs(x),.238,.182)*grad(yy,476,469)*front
        C=mul(C,1-.34*spot(X-.103,z-.918,.102,.12)*front)
        redmask*=grad(bow[:,0]-bow[:,1],66,97)*grad(yy,391,402)
        C=mix(C,bow,redmask)
        C=add(C,12*spot(x+.21,z-.54,.06,.14)*front)
        # narrow topstitch along the envelope opening
        C=add(C,12*fall(v-.168,.005)*grad(cos(a*69),-.25,.2))
    elif ch.startswith('arm') or ch.startswith('thumb'):
        thumb=ch.startswith('thumb')
        l=1.08+.56*light-.30*grad(X,.418,.31)-.18*fall(v-.287+.07*cos(u*12+.91),.029)*grad(X,.45,.35)
        C=blue(l-.18*fall(v-.377,.02))
        p=(v-.47)/.061
        band=add([56,104,176],29*light+17*fall(p,.54))
        tri=grad((u*12)%1,.04,.13)*grad((u*12)%1,.96,.87)
        tr=abs(((u*12)%1)-.5)*2
        braid=grad(.7-p-tr*1.4,-.05,.08)
        b=maximum(braid,grad(abs(p),.58,.65))
        band=mix(band,add([245,185,61],light*21+25*fall(p+.59,.18)-56*fall(abs(p)-1,.19)),b)
        C=mix(C,band,grad(v,.388,.409))
        gel=add([242,235,219],38*light)
        if thumb:
            gel=add(gel,-45*grad(v,.5,0))
            C=gel
        else:
            gel=add(gel,-48*grad(v,.621,.551)-12*spot(X-.53,y+.12,.056,.044))
            fingers=grad(v,.75,.78)
            g=abs(((u*4)%1)-.5)
            gel=add(gel,(-27*fall(v-.8,.038)-27*grad(g,.27,.395)-19*fall(g,.07))*fingers)
            C=mix(C,gel,grad(v,.54,.556))
            C=add(C,-24*fall(v-.595,.009)+17*fall(v-.578,.01))
    elif ch.startswith('leg'):
        C=add([55,46,90],light*15+11*fall(v-.317,.055)-22*fall(v-.14,.11)-23*fall(v-.274,.018))
        boot=add([114,58,37],light*24+21*fall(v-.6,.076)+36*spot(y+.226,z-.126,.05,.026)-19*fall(v-.727,.016))
        seam=y+.139-.65*(X-.195)**2
        boot=add(boot,-28*fall(seam,.008)+18*fall(seam+.01,.006))
        boot=mix(boot,add([67,33,27],light*16+35*fall(v-.797,.017)),grad(v,.742,.758))
        boot=add(boot,44*spot(X-.159,z-.124,.04,.021)*grad(y,-.13,-.242))
        boot=add(boot,18*fall(v-.566,.023)*grad(-y,.06,.16))
        boot=add(boot,-20*fall(v-.711,.009)+21*fall(v-.682,.014))
        shine=spot(X-.171,z-.117,.046,.023)
        boot=add(boot,(-15*fall(z-.114,.038)+38*shine+13*fall(z-.138,.021))*grad(-y,.13,.24))
        boot=add(boot,32*fall(v-.778,.007)*grad(sin(117*u),-.56,.25))
        C=mix(C,boot,grad(v,.39,.421))
    elif ch in ['belt','sling']:
        mid=.305 if ch=='belt' else .195
        D=abs((u-mid+.25)%.5-.25)
        C=add([142,65,27],light*15-28*grad(D,.148,.213)+48*fall(D-.128,.032)*grad(sin(v*41),-.57,.3))
    elif ch=='bag':
        C=add([149,74,34],light*26-29*grad(v,.25,.076)+12*cos(a*16+z*7))
        q=(u-.5)*tau
        seam=abs(q)-1.24
        C=add(C,-25*fall(seam,.062)-32*fall(v-.444,.052))
        flap=add([156,76,34],light*29+18*fall(v-.612,.137)-44*fall(v-.496,.037)+26*fall(v-.531,.02)-28*fall(seam,.09))
        C=mix(C,flap,grad(v,.468,.497))
        d=minimum(1.06-abs(q),np.where(v>.46,(v-.552)*4,(v-.173)*4))
        C=add(C,66*fall(d,.028)*grad(cos(q*42+v*121),-.61,.21)*grad(v,.809,.737))
        C=coin(C,q*.30,z-.642,.045)
        C=mul(C,1-.32*spot(q+.16,v-.856,.42,.086))
    else:
        C=add([255,226,171],14*light-29*grad(minimum(v,1-v),.21,0))
        d=abs(u-.5)*.58+.03
        C=add(C,-66*fall(v-d,.024)+21*fall(v-d-.034,.023))
        C=mix(C,add([193,32,35],32*fall(v-.228,.07)),grad(np.hypot((u-.5)*1.2,v-.116),.14,.104))
    C=mul(C,1.-ao*.74)
    grain=1.4*sin(x*977+z*781+sin(345*y))+1.1*cos(y*721+z*842+x*133)
    return np.clip(add(C,grain),0,255)
def paint():
    global ref
    source=bpy.data.images.load(os.path.abspath('concept.png'))
    data=np.empty(2172*724*4,dtype='f')
    source.pixels.foreach_get(data)
    ref=data.reshape(724,2172,4)[::-1,:,:3]
    ref=255*ref
    T=np.zeros((1024,1024,3),dtype=np.float32)
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    tree=BVHTree.FromPolygons(sc.P,[t[1] for t in sc.tri],all_triangles=True)
    ao=np.zeros(len(sc.V))
    i=np.arange(144)
    dz=1-2*(i+.5)/len(i);phi=2.399963*i
    D=np.stack([np.sqrt(1-dz**2)*cos(phi),np.sqrt(1-dz**2)*sin(phi),dz],axis=-1)
    dirs=list(map(Vector,D))
    for k,(p,n) in enumerate(zip(sc.P,sc.N)):
        base=Vector(p+n*.003)
        wt=D@n
        for i in np.flatnonzero(wt>0):
            d=tree.ray_cast(base,dirs[i],.388)[3]
            if d:ao[k]+=wt[i]*(1-d/.388)**1.2/36
    parts={ch:[] for ch in sc.charts}
    for kind,q,ch,uv,at in sc.tri:
        A=np.array(sc.uvs(ch,uv))
        mn=A.min(0).astype(int);mx=np.ceil(A.max(0)).astype(int)
        y,x=np.mgrid[mn[1]:mx[1],mn[0]:mx[0]]
        M=np.array([x.ravel()+.5,y.ravel()+.5,np.ones(x.size)]).T
        w=M@np.linalg.inv(np.column_stack((A,np.ones(3))))
        hit=w.min(1)>=-1e-6
        if not np.any(hit):continue
        feat=np.column_stack((sc.P[q],sc.N[q],uv,at,ao[q]))
        parts[ch].append(np.column_stack((M[hit,:2],w[hit]@feat)))
    mask=np.zeros((1024,1024),dtype=bool)
    for ch,blocks in parts.items():
        a=np.concatenate(blocks)
        col=paint_part(ch,a[:,2:])
        x,y=a[:,:2].astype(int).T
        T[y,x]=col
        mask[y,x]=True
    print('uv coverage %.3f'%mask.mean())
    for it in range(12):
        old=mask.copy()
        for axis in range(2):
            for dist in [-1,1]:
                dest=np.roll(old,dist,axis)&~mask
                T[dest]=np.roll(T,dist,axis)[dest];mask|=dest
    T[~mask]=[78,54,49]
    im=bpy.data.images.new('Postal',width=1024,height=1024,alpha=False,float_buffer=True)
    rgba=np.ones((1024,1024,4),dtype='f')
    rgb=np.clip(T/255,0,1)
    rgba[:,:,:3]=np.where(rgb<.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
    im.pixels.foreach_set(rgba.ravel())
    im.update()
    s=bpy.context.scene
    s.view_settings.view_transform='Standard'
    s.render.image_settings.file_format='JPEG'
    s.render.image_settings.quality=98
    path=os.path.abspath('tmp/postal.jpg')
    im.save_render(path,scene=s)
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGBA'
    return bpy.data.images.load(path)
