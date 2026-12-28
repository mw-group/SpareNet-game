import math,bpy
import numpy as np
from numpy import sin,cos,pi,abs,minimum as mn, maximum as mx,exp,sqrt
from mathutils.bvhtree import BVHTree
def ramp(x,a,b):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
def G(d):return exp(-d*d)
def val(t):
    return t[:,None] if isinstance(t,np.ndarray) and t.ndim else t
def color(c):
    if isinstance(c,str):return np.array([int(c[i:i+2],16) for i in (0,2,4)],np.float32)
    return np.asarray(c)
def lerp(a,b,t):
    return color(a)*(1-val(t))+color(b)*val(t)
def bright(c,v):return color(c)*val(v)
def add(c,t,v):return color(c)+bright(t,v)
def pic(file):
    im=bpy.data.images.load(file,check_existing=True)
    a=np.empty(im.size[0]*im.size[1]*4,'f')
    im.pixels.foreach_get(a)
    return (a.reshape(im.size[1],im.size[0],4)[::-1,:,:3]*255).copy()
def sample(im,u,v):
    u=np.clip(u,0,im.shape[1]-1.01);v=np.clip(v,0,im.shape[0]-1.01)
    x=u.astype(int);y=v.astype(int)
    return lerp(lerp(im[y,x],im[y,x+1],u-x),lerp(im[y+1,x],im[y+1,x+1],u-x),v-y)
def atlas():
    # dimensions in texels. Custom chart density along the face and the seams of the apron
    d={}
    def reg(name,x,y,w,h,U,V):
        def div(t):
            if type(t)==int:return np.linspace(0,1,t+1)
            a=np.array(t)
            return a/a[-1]
        d[name]=[x,y,w,h,div(U),div(V)]
    reg('head',6,6,736,355,[0,15,29,45,62,80,99,121,156,200,251,309,368,427,485,536,580,615,637,656,674,691,707,721,736],
        [0,14,41,66,87,112,139,168,206,236,266,274,304,311,326,338,348,355])
    reg('shirt',6,373,472,307,[0,26,51,71,88,101,115,135,159,192,236,280,313,337,357,371,384,401,421,446,472],
        [0,24,31,58,66,80,121,170,212,239,254,266,291,299,312,321])
    reg('tail',490,373,252,207,8,[0,10,20,43,68,98,129,153,173,189,200,207])
    reg('nose',755,6,146,81,10,[0,34,56,81])
    reg('knot',914,6,104,81,8,2)
    reg('curl',755,212,263,191,10,[0,24,52,89,126,150,169,181,189,197])
    for i,s in enumerate(('L','R')):
        reg('knot'+s,490+i*132,592,120,88,5,4)
        reg('ear'+s,755+i*137,99,126,101,12,[0,18,43,101])
        reg('leg'+s,6+i*283,692,271,326,[0,17,50,81,113,145,162,180,198,218,238,258,271],
            [0,59,113,126,135,149,164,181,199,209,217,226,244,251,257,271,281,295,303,313,317,325,331,350])
        reg('arm'+s,572+i*229,692,217,326,10,[0,45,101,127,142,152,169,200,213,222,249,293,306,323,339])
        reg('thumb'+s,755+137*i,415,126,74,6,4)
        for k in range(4):reg('f'+str(k)+s,755+k*68,501+i*95,59,84,4,3)
    return d
def uv_map(d,charts):
    uv=[]
    for name,t in charts:
        x,y,w,h,U,V=d[name]
        u,v=t.T
        uv.append(np.stack([x+w*np.interp(u,np.arange(len(U)),U),y+h*np.interp(v,np.arange(len(V)),V)],-1))
    return np.array(uv)
def normal(a):return a/mx(1e-10,np.linalg.norm(a,axis=-1,keepdims=True))
def lighting(P,F):
    A,B,C=P[F].transpose(1,0,2)
    n=normal(np.cross(B-A,C-A))
    N=np.zeros_like(P)
    for i,(x,y,z) in enumerate(((A,B,C),(B,C,A),(C,A,B))):
        ang=np.arccos(np.clip((normal(y-x)*normal(z-x)).sum(-1),-1,1))
        np.add.at(N,F[:,i],n*ang[:,None])
    N=normal(N)
    tree=BVHTree.FromPolygons(P.tolist(),F.tolist(),all_triangles=True)
    angle=np.arange(168)*2.39996323
    z=(np.arange(len(angle))+.5)/len(angle)
    rays=np.stack((np.sqrt(z)*cos(angle),np.sqrt(z)*sin(angle),np.sqrt(1-z)),1)
    T=normal(np.cross(N,np.where(abs(N[:,2:3])<.75,[0,0,1],[1,0,0])))
    dirs=np.stack((T,np.cross(N,T),N),1)
    ao=[]
    for p,n,d in zip(P,N,dirs):
        start=(p+n*1.3).tolist()
        occ=0
        for a in (rays@d).tolist():
            dist=tree.ray_cast(start,a,210)[3]
            if dist is not None:occ+=(1-dist/211)**1.9
        ao.append(occ/len(rays))
    return np.concatenate([P,N,np.array(ao)[:,None]],1)
def dye(c,nd,ao,tex=0):
    return add(bright(c,nd*(1-ao*.61)),[11,0,-16],(1-nd)*.55+ao*.62)+val(tex)
def hair(t,v,nz,ny,ao,lit,glint):
    # clustered fine strokes following the broad locks
    r=t+.048*sin(t*4.4+v*.56)+.013*sin(v*2.4+t)
    flow=cos(2*pi*r)+.34*cos(12.566*r+2)+.19*sin(27*r)
    strand=sin(r*68+v*.26)*1.2+sin(r*43+.6*sin(v))*1.7+sin(r*97-v*.5)*1.3
    hi=(.64+.22*flow+.060*strand)*lit
    a=lerp('211320','764137',.10+.27*lit+.15*nz+.088*flow+.02*strand)
    a=add(a,[58,33,24],hi*glint*1.8)
    a=add(a,[23,16,14],(flow+.4)*.19+strand*.028)
    a=add(a,[10,8,15],mx(0,-nz))
    return bright(a,(1-.76*ao)*.875)
def paint(key,m):
    u,v,x,y,z,nx,ny,nz,ao=m.T
    f=-ny
    rnd=np.random.default_rng(51)
    grain=rnd.normal(0,1,len(x))
    light=np.clip(.88+.19*nz+.10*f-.055*nx,.63,1.13)
    weave=.75*sin((x+y+z)*1.65)+cos((x-y*.5-z)*2)*.66+grain*1.45
    if key in ('nose','head'):
        # orthographic portrait transfer to cheek and mouth planes, fade to side colour
        ax=abs(x)
        dx=x*2.46+627;dy=1146-(z-1149)*2.535
        dy=mn(dy,1104-(ax/146)**2*165)
        img=sample(portrait,dx,dy)
        cheek=G((ax-120)/45)*G((z-1270)/40)
        face=lerp('ad4f2e','ed8b4a',np.clip(.36+f*.72+nz*.38,0,1))
        face=add(face,[14,-27,-14],cheek)
        mask=ramp(y,-32,-87)*ramp(z,1152,1198)*ramp(ax,147,128)
        face=lerp(face,img,mask)
        face=bright(face,(1-.21*ao)*(1-.15*ramp(z,1206,1148)))+val(grain*.68)
        if key=='nose':return face
        k=abs(u-12)
        line=5.32-1.44*ramp(v,4.5,8.4)-.18*cos(v*1.9)
        edge=mx(mn(k-line,v-4.9-.36*cos(k*4.5)),mn(k-6.25+.29*(v-5),v-1.65-.46*cos(k*1.51)))
        edge=mx(edge,v-10)
        # Painted temple sweep below band, small side curl
        edge=mx(edge,mn(k-3.67+(v-6.8)*.56, v-(6.75-.5*sin(k*5))))
        edge=mx(edge,mn(v-9.59-.39*sin((u-12)*2.7-.9),1.2-(u-12)))
        edge=mx(edge,mn(v-9.5, (u-12)-2))
        shadow=G((v-9)/1.1)*G((u-9.35)/1.65)
        face=bright(face,(1-.18*G(edge/.28))*(1-.21*shadow))
        t=u*.75+.34*sin(v*.48+1.3)+.15*sin(v*1.1+u*pi/6)
        lo=10-abs(u-12)
        gather=.67*(v+.51*cos(u*pi/4)+.093*(k-7)**2)+.64*sin(.7*v+cos(u*pi/3))
        t=lerp1(t,gather,ramp(k,4.3,8.5))
        # hair pulled back into the tie, root shadow and long balanced highlights
        t=np.where(v>11.5,u*.625+.26*cos((u-2)*pi/4+v*.74)+.09*sin(2*v+u*pi*.5),t)
        strand=hair(t,v,nz,ny,ao,light,G((v-14.57-.23*sin(u*pi/2))/.80)*.89+.35*G((v-8-.36*sin(u*2))/.89))
        strand=bright(strand,(1-.17*G((u-12.4)/1.63)*G((v-14)/1.4)-.27*G((v-10)/.66)-.26*G((v-13)/.66)))
        out=lerp(face,strand,ramp(edge,-.045,.05))
        # spiral of two broad cloth ribbons
        b=(v-10.36)/2.3
        phase=u*.55-.48*b+.042*sin(5*b)
        pat=ramp(sin(phase*pi*2),-.072,.072)
        band=lerp('74b8f4','fff9e8',pat)
        nd=light*(.7+.35*G((b-.62)/.4)-.085*G(sin(phase*2*pi)/.26))
        band=dye(band,nd,ao,weave*.5)
        out=lerp(out,band,ramp(b,-.041,.02)*ramp(b,1.06,.99))
        return out
    if key.startswith('ear'):
        th=(u-1)*pi/6
        sc=mn(1,(3-v)*1.13)
        a=sin(th)*sc;b=-cos(th)*sc
        ear=lerp('953419','f58e4c',.46+.27*nz+.16*f+.25*a+.15*b)
        ear=add(ear,[31,20,12],G((sc-.87)/.16)*f)
        ear=lerp(ear,'7e2816',ramp(v,1.72,2.15)*(.86*G((a+.22)/.58)*G((b-.08)/.65)+.36*G((sc-.62)/.1)*ramp(b,-.5,.35)))
        ear=bright(ear,1-.36*ao-.065*G((v-.18)/.48)+.086*G((v-1.78)/.46))
        ear=add(ear,[33,16,6],G((a+.36)/.28)*G((b+.4)/.32)*ramp(v,1.8,2.18))
        # tuck behind the temple locks
        back=ramp(a,-.38,.45)*ramp(v,.86,.22)*.98
        return lerp(ear,'371d23',back)
    if key in ('tail','curl'):
        tail=key=='tail'
        t=u*(.75 if tail else .60)+.13*sin(v*1.43+u*.7)+.11*sin(v*1.25)
        glint=G((v-(3.84 if tail else 2.35)-.24*cos(u*2))/.78)+.64*G((v-(8.4 if tail else 5.9)+.22*sin(u*2))/.85)
        hairc=hair(t,v,nz,ny,ao,light,glint*1.08)
        if tail:
            tie=dye('74b4f3',light*(1-.23*G((v-2)/.19)-.15*G((v-.5)/.24)+.09*G((v-1.26)/.21)),ao,weave)
            hairc=lerp(hairc,tie,ramp(v,.08,.18)*ramp(v,2.35,2.22))
        else:
            hairc=bright(hairc,1-.12*G(v/.76))
        return hairc
    if key.startswith('knot'):
        nd=light*(.86+.15*ramp(v,0,1.41))
        if key=='knot':nd+=.14*G((v-1)/.4)-.13*G((v-1.88)/.3)
        else:nd-=.12*G((v-.65)/.66)*(.5+.5*cos(u*3.77))
        return dye('fff3de',nd,ao,weave)
    if key=='shirt':return torso(m,light,weave)
    if key.startswith('leg'):return legs(key,m,light,weave)
    return limbs(key,m,light,weave)
def lerp1(a,b,w):return a*(1-w)+b*w
def seam(c,d,t,wide=1.,white=True):
    d=d/wide
    c=bright(c,1-.27*G((d+2)/3)+.13*G((d-1)/1.65)-.21*G((d-5)/1.25))
    if white:
        dot=ramp(cos(t*.67),-.83,-.31)
        c=lerp(c,'ffe4ad',G((d-5.2)/1.0)*dot*.96)
    return c
def bow(c,x,y,z):
    ax=abs(x)
    px=1530+x*.5;py=398+(712-z)*.53+np.maximum(0,670-z)*.34
    im=sample(concept,px,py)
    sel=ramp(y,18,67)*ramp(ax,119,102)*ramp(py,379,385)*ramp(py,511,507)
    mask=ramp(im[:,0]-im[:,2],-21,6)*ramp(im[:,0],82,160)
    shade=G((ax-42)/37)*G((z-627)/121)
    c=bright(c,1-.26*shade*sel)
    return lerp(c,im,mask*sel)
def torso(m,light,weave):
    u,v,x,y,z,nx,ny,nz,ao=m.T
    a=abs(u-10);ax=abs(x)
    # soft folds radiating from the waist
    h=z-756-13*sin(x*.041+y*.01)-.16*ax
    fold=-.135*G(h/11)+.12*G((h-15)/13)-.12*G((h-37)/13)*ramp(ax,43,125)
    fold+=.09*sin(z*.068+1.8*cos(x*.032))*G((z-776)/70)
    # tension from the armholes and a broad sag over the shoulder blades
    pleat=z-921-.48*ax
    fold+=(-.088*G(pleat/12)+.046*G((pleat-15)/13))*G((ax-91)/38)*ramp(y,-28,38)
    pleat=z-910-.0033*x*x
    fold+=(-.048*G(pleat/15)+.044*G((pleat+21)/18))*ramp(y,12,70)
    fold-=.1*G((ax-108+.15*(z-988))/8)*G((z-910)/114)
    fold+=.075*G((ax-93+.15*(z-988))/10)*G((z-911)/114)
    shirt=dye('88cbff',light-.012+fold+.055*G((z-1024)/87)-.16*G((v-4)/.65),ao,weave)
    pants=dye('303859',light,ao,weave)
    c=lerp(pants,shirt,ramp(v,2,2.1))
    # pale shirt placket
    p=17-ax
    placket=dye('fff1dc',light-.16*G(p/3),ao,weave)
    c=lerp(c,placket,ramp(p,-1,1)*ramp(y,-10,-60))
    radius=sqrt(x*x+(z-1019)**2)
    c=lerp(c,lerp('ac7157','fffbef',ramp(radius,7,3)),ramp(radius,9,7)*ramp(y,-10,-55))
    # neck straps
    dist=17-abs(ax-(80+.14*(z-1000)))
    sh=ramp(v,7.76,8.07)*ramp(y,4,-27)
    c=bright(c,1-.27*G((dist+3)/6)*sh)
    strap=dye('fff1d6',light+.06-.08*G((dist-3)/1.3),ao,weave)
    c=lerp(c,strap,ramp(dist,-1.3,1.3)*sh)
    # cream sash
    ends=ramp(v,1.14,1.31)*ramp(v,3.9,3.74)
    brightband=.92+.111*cos((v-2.55)*4+.8*sin(u*2.7))-.18*G((v-1.39)/.25)
    band=dye('ffeacd',brightband*light,ao,weave)
    c=bright(c,1-.24*G((v-1.22)/.42))
    c=lerp(c,band,ends)
    # bib with rolled piping and double top stitch
    w=a*42+(5-v)*1.4
    h=(v-5)*70
    dd=mn(100-w,208-h)
    dd=mn(dd,(100-w+208-h-9)*.77)
    denim=light+.03+.44*fold*G((z-770)/69)-.18*G((v-3.84)/.32)+.09*G((v-2.51)/.53)-.14*G((v-1.51)/.29)
    denim+=.086*G((v-3.05)/.17)-.117*G((v-1.79)/.23)+.06*cos(w*.092+1.56)*G((v-2.48)/.82)
    denim-=.25*G((w-93)/6)
    bib=dye('285bae',denim,ao*.84,weave)
    bib=seam(bib,dd,np.where(100-w<208-h,h,w))
    bib=lerp(bib,'edd6af',.63*G((dd-10)/.9)*ramp(cos(np.where(100-w<208-h,h,w)*.70),-.8,0))
    # Transfer the painted pocket and wheat motif, preserving the raised cloth lip
    px=(u-10)*22.1+441.3;py=380-h*.39
    pic=sample(concept,px,py)
    mask=ramp(px,401,409)*ramp(px,483,475)*ramp(py,316,320)*ramp(py,389,385)
    bib=lerp(bib,bright(pic,1.06)+val(weave*.48),mask)
    c=bright(c,1-.28*G((dd+1)/6))
    c=lerp(c,bib,ramp(dd,-1.2,1.2))
    # Skirt begins at the lower sash edge and flares around the hip
    edge=(4.14-a-.72*ramp(v,0,1.35))*40
    skirt=dye('2656a7',light*(.88+.065*cos(a*3+3.05)-.26*G((v-1.18)/.36)),ao*.72,weave)
    skirt=seam(skirt,edge,z,1.12)
    skirt=lerp(skirt,'edd6af',.84*G((edge-10.5)/1.1)*ramp(cos(z*.70),-.86,-.18))
    pleat=(ax+2)-6*ramp(v,1.1,0)
    skirt=bright(skirt,1-.28*G(pleat/7)*ramp(v,1.1,0))
    skirt=lerp(skirt,'ffe8cc',.74*G((ax-7)/1.42)*ramp(cos(z*.67),-.8,0)*ramp(v,.95,0))
    c=lerp(c,lerp(dye('343e64',light,ao,weave),skirt,ramp(edge,-1.2,1.2)),ramp(v,1.31,1.12))
    c=bow(c,x,y,z)
    # pointed fold-down collar
    collar=dye('fff3df',light*(1-.21*G((v-11)/.21)-.18*G((v-12.5)/.28)),ao,weave)
    collar=bright(collar,1-.093*G((v-11.24)/.056))
    divide=abs(x)-10*ramp(v,12.12,10.9)
    collar=bright(collar,1-.20*G(divide/4.5)*ramp(y,-38,-70))
    collar=lerp(collar,dye('cfb9a3',light,ao,weave),ramp(divide,1,-1)*ramp(y,-38,-70))
    c=bright(c,1-.29*G((v-10.86)/.84))
    c=lerp(c,collar,ramp(v,10.65,10.79))
    neck=dye('db7940',light*(1-.14*ramp(v,13.2,14.3)),ao,weave*.25)
    return lerp(c,neck,ramp(v,12.44,12.58))
def legs(key,m,light,weave):
    u,v,x,y,z,nx,ny,nz,ao=m.T
    s=1 if key[-1]=='R' else -1
    ax=abs(x)
    # Navy twill, pressed side seam, tension folds at knees, bunched at boot
    bend=(z-277)-17*sin(1.55*u+s*.5)
    tension=(z-370)+12*sin(1.47*u+2.4)
    fold=-.16*G(bend/9)+.14*G((bend-14)/16)-.14*G(tension/6)+.09*G((tension-12)/9)
    fold+=.045*cos(u*6+z*.026)*G((z-475)/94)
    side=abs(u-6.15-.07*sin(z*.043))
    fold+=.086*sin((z-328)*.156+.66*sin(u+z*.061)+1.2*s)*G((z-327)/39)*G((u-4)/2.55)
    pants=dye('343e64',light+fold-.21*G(side/.058)+.08*G((side-.105)/.052)-.22*G((v-9.38)/1.08),ao,weave*.74)
    # blue apron flaps
    d1=(u-.975)*40
    d2=(5.14-u)*40
    d3=(3.10-v)*26
    d=mn(mn(d1,d2),d3)
    d=mn(d,mn(d1,d2)+d3-7)
    shade=.99+.065*cos(3*u+v*.95)+.03*sin(u*6+v*2)-.19*G((v-3.29)/.24)-.11*G((v-.03)/.33)+.046*cos(4.2*u-1.7*v)*G(v/.8)
    shade+=G((v-2)/1.1)*.07-.23*G((d-1)/6)
    shade+=.16*G((v-2.9)/.12)
    shade+=.055*sin(u*4.8+v*1.39+s)*G((u-3)/2.12)
    apron=dye('2656a7',light*shade,ao*.72,weave)
    # flour dust, broken into small clumps
    px=(u-3)*17.4+(s*61+441);py=442+v*66
    flour=sample(concept,px,py)
    speckle=G((u-3.06)/1.18)*G((py-527)/47)
    k=ramp(flour[:,0],72,205)*ramp(v,.25,.65)*ramp(v,2.36,1.92)*ramp(abs(u-3),1.8,.87)
    apron=lerp(apron,'fff4da',mn(.78,k*.62+(.07+.03*weave)*speckle))
    edge=mn(mn(d1,d2),d3*.85)
    t=np.where(edge<d3*.85,z,ax)
    apron=seam(apron,edge,t,1.12)
    apron=lerp(apron,'edd6af',.84*G((edge-10.5)/1.1)*ramp(cos(t*.70),-.86,-.18))
    pants=bright(pants,1-.32*G((d+3)/7))
    c=lerp(pants,apron,ramp(d,-1.2,1.2))
    c=bow(c,x,y,z)
    # turn-down cuffs on the boots
    k=.065*cos(u*2+v)+.13*G((v-11.13)/.42)-.18*G((v-12.9)/.39)-.22*G((v-9.87)/.45)
    k-=.18*G((u-6)/.04)+.095*G((v-12.33)/.074)
    k+=.1*G((v-12.43)/.075)
    cuff=dye('71abe9',light+k,ao,weave)
    c=lerp(c,cuff,ramp(v,9.44,9.6))
    # warm cream leather with scalloped toe, counter and welt
    boot=dye('ffedd7',light-.045-.22*G((v-14)/.86)-.14*G((v-19.6)/.67)+.06*G((z-75)/39),ao,weave*.53)
    seamline=y+100-.35*(z-49)
    ds=mn(abs(seamline),abs(y-23+(z-49)*.58))
    ds=mn(ds,abs(y+3+(z-99)*.12)+mx(0,94-z))
    boot=bright(boot,1-.205*G(ds/2.26)+.075*G((ds-4.5)/2))
    boot=bright(boot,1-.16*G((v-16.08-.14*sin(3*u))/.09)*G((u-3)/1.45)+.066*G((v-16.39)/.24))
    boot=bright(boot,1-.067*G((v-17.85-.08*cos(2.09*u))/.045)*ramp(-ny,.37,.84))
    boot=add(boot,[11,6,2],G((v-17.24)/.47)*G((u-2.73)/1.33))
    boot=bright(boot,1-.155*G((v-18.9)/.085)-.09*G((v-19.2)/.07))
    c=lerp(c,boot,ramp(v,13.49,13.6))
    grooves=G(sin(y*.108)/.24)*ramp(v,20.4,21.6)+G(sin(x*.1)/.26)*ramp(ny,-.7,-1)*ramp(v,20.4,21.6)
    sole=dye('412a36',light+.23*G((v-20)/.21)-.35*grooves-.17*G((v-19.61)/.22),ao,weave*.46)
    sole=bright(sole,1-.30*ramp(v,21.56,22.1)*G(cos((y+abs(ax-95)*.48)*.107)/.55))
    return lerp(c,sole,ramp(v,19.49,19.62))
def limbs(key,m,light,weave):
    u,v,x,y,z,nx,ny,nz,ao=m.T
    s=1 if key[-1]=='R' else -1
    nd=light+.008+.078*nx*s
    if not key.startswith('arm'):
        sk=dye('e48046',nd-.12*G((v-1.06)/.13)+.07*G((v-1.28)/.20)-.11*G((v-2.33)/.57),ao*.87,weave*.31)
        nail=ramp(nx*s,.12,.68)*G((v-1.68)/.27)*G((u-2.53)/.39)
        return lerp(sk,'ffb885',nail*.89)
    h=v-2.7+.28*sin(2*u+1)
    fold=.11*G((h+.26)/.22)-.15*G(h/.19)-.15*G((v-4.1)/.45)
    fold+=.093*sin(4.2*u+.55*v)*G((v-3)/.82)
    fold-=.168*G((v-.06)/.106)
    fold-=.125*G((v-2.05-.3*sin(u*1.42+1))/.155)*G((u-6.5)/2.47)
    fold+=.10*G((v-1.82-.3*sin(u*1.42+1))/.23)*G((u-6.5)/2.47)
    fold-=.12*G((v-3.77+.21*sin(u*1.66))/.38)
    fold+=.07*G((v-3.1+.27*sin(u*1.56))/.27)
    sleeve=dye('85c9ff',light+fold+.026,ao,weave)
    b=v-.086*sin(1.88*u)
    cuff=dye('fff1dc',light+.086*G((b-5.31)/.52)-.14*G((b-6.57)/.28)+.075*G((b-6.97)/.25)-.145*G((b-7.9)/.71),ao,weave)
    c=lerp(sleeve,cuff,ramp(v,4.37,4.47))
    c=bright(c,1-.12*G((v-4.40)/.18)-.065*G((v-5.16)/.047))
    skin=dye('e68549',nd-.035-.21*G((v-9)/.66)-.065*G((v-11.68)/.27),ao,weave*.34)
    skin=bright(skin,1-.12*G((v-13.71)/.19)*sin(u*pi)**2)
    skin=bright(skin,1-.09*G((v-13.94)/.72)*cos(u*pi*2)+.07*G((v-12.26)/.42)*mx(0,nx*s))
    return lerp(c,skin,ramp(v,8.46,8.55))
def bake(P,F,charts,scale=2):
    global portrait,concept
    import os
    portrait=pic(os.path.abspath('portrait.png'))
    concept=pic(os.path.abspath('concept.png'))
    d=atlas()
    U=uv_map(d,charts)
    info=lighting(P,F)
    atlasimg=np.zeros((1024,1024,3),np.float32)
    occ=np.zeros((1024,1024),bool)
    for key,(x,y,w,h,_,_) in d.items():
        data=np.zeros((scale*h,scale*w,9),np.float32)
        mask=np.zeros((scale*h,scale*w),bool)
        for (name,uv),tri,t in zip(charts,F,U):
            if key!=name:continue
            a,b,c=(t-(x,y))*scale
            pts=np.concatenate([uv,info[tri]],1)
            i0,j0=np.maximum(0,np.floor(np.minimum(np.minimum(a,b),c)).astype(int))
            i1,j1=np.minimum([w*scale,h*scale],np.ceil(np.maximum(np.maximum(a,b),c)).astype(int))
            r,q=np.mgrid[j0:j1,i0:i1]
            l=np.stack([q+.5-a[0],r+.5-a[1]],-1)@np.linalg.inv(np.array([b-a,c-a]))
            pick=(l[...,0]>=-1e-6)&(l[...,1]>=-1e-6)&(l.sum(-1)<=1+1e-6)
            data[r[pick],q[pick]]=pts[0]+l[pick]@(pts[1:]-pts[0])
            mask[r[pick],q[pick]]=True
        full=data[mask]
        pix=np.zeros((h*scale,w*scale,3),'f')
        pix[mask]=paint(key,full)
        area=mask.reshape(h,scale,w,scale).sum((1,3))
        atlasimg[y:y+h,x:x+w]=pix.reshape(h,scale,w,scale,3).sum((1,3))/np.maximum(1,area[:,:,None])
        occ[y:y+h,x:x+w]=area>0
    print("UV coverage",occ.mean())
    # Extend border colours through the mip gutters
    for i in range(23):
        hit=np.zeros_like(occ)
        for axis in (0,1):
            for shift in (-1,1):
                ext=(~occ)&np.roll(occ,shift,axis)
                atlasimg[ext]=np.roll(atlasimg,shift,axis)[ext]
                hit|=ext
        occ|=hit
    atlasimg[~occ]=[62,40,51]
    im=bpy.data.images.new('Pigments',width=1024,height=1024,alpha=False)
    im.pixels.foreach_set(np.concatenate([np.clip(atlasimg[::-1]/255,0,1),np.ones((1024,1024,1),'f')],2).ravel())
    im.filepath_raw=os.path.abspath('tmp/wax.jpg')
    im.file_format='JPEG'
    im.save(quality=98)
    return U/1024
