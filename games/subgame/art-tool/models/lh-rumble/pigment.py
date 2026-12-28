"""Surface paint for the unlit atlas. All colour choices here are sRGB, in byte units."""
import numpy as np, math, bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from numpy import exp,sqrt,sin,cos,maximum as mx,minimum as mn,abs,arctan2 as atan
def sat(a):return np.clip(a,0,1)
def S(a,b,x):
    u=sat((x-a)/(b-a));return u*u*(3-2*u)
def col(r,g,b):return np.array([r,g,b],np.float32)
def mix(a,b,m):return a+(b-a)*np.asarray(m)[...,None]
def light(a,m):return a*np.asarray(m)[...,None]
def G(x):return exp(-x*x)
def oval(x,y,a,b):return exp(-(x/a)**2-(y/b)**2)
def rad(x,y):return sqrt(x*x+y*y)
def near(x,y,r):return S(r+1,r-1,rad(x,y))
def stroke(d,width=1,aa=1):return S(width+aa,width-aa,abs(d))
def noise(x,y):
    ix=np.floor(x);iy=np.floor(y)
    fx=S(0,1,x-ix);fy=S(0,1,y-iy)
    def hash(a,b):
        i=a.astype(np.int32)*1637+b.astype(np.int32)*8791
        i=((i<<13)^i)
        return 1-((i*(i*i*15731+789221)+1376312589)&2147483647)*(1/1073741824.)
    return ((hash(ix,iy)*(1-fx)+hash(ix+1,iy)*fx)*(1-fy)+(hash(ix,iy+1)*(1-fx)+hash(ix+1,iy+1)*fx)*fy)
def fibers(u,v):
    u=u+noise(u/32,v/42)*4+noise(u/11,v/27)*1.5
    return noise(u*.59,v/11)*.76+noise(u/4,v/22)*.68+noise(u/7,v/35)*.55+noise(u,v/4)*.39
white=col(255,241,213); dark=col(42,34,43)
def palette(a,b,c,L):
    return mix(mix(a,b,S(.02,.68,L)),c,S(.6,1.3,L))
def poly(x,y,pts):
    inside=False;dist=1e10
    for (a,b),(c,d) in zip(pts,pts[1:]+pts[:1]):
        u=c-a;v=d-b
        f=sat(((x-a)*u+(y-b)*v)/(u*u+v*v))
        dist=mn(dist,(x-a-u*f)**2+(y-b-v*f)**2)
        inside=inside^(((y>b)!=(y>d))&(x<a+(y-b)*u/(v+1e-10)))
    return np.where(inside,1,-1)*sqrt(dist)
def shadow(C,v):return mix(C,light(C,.44)+col(5,-4,-2),sat(v))
def fur(g,X,y,z,nx,ny,nz,L,ao,t):
    x=abs(X)
    # Brush flow follows the crest, cheekbones and temples
    cheek=S(67,174,x)*S(1240,1130,z)*S(960,1100,z)
    tuft=S(1320,1360,z)*S(139,85,x)
    n=fibers(x+.16*y-9*sin(z/43+y*.013)-.25*mx(z-1210,0),z-.42*y)
    strand=fibers(z-.12*x+6*sin(x/26)+.22*y,x+.54*y)
    f=n+(strand-n)*cheek
    f+=tuft*(fibers(z-.0028*(X+43)**2+.33*y+7*sin(X/37),X+.1*y)-n)
    C=palette(col(152,108,91),col(239,206,169),col(255,252,236),L)
    C+=light(col(10,12,13),f)
    sweep=z-1107-.19*(x-169)+6*sin(x/30+y/44)+f*2
    C+=light(col(13,16,17),cheek*(G((sweep-17)/9)-G((sweep+1)/6)+.82*G((sweep+26)/15)-.72*G((sweep+42)/7)))
    C+=light(col(2,7,10),G((z-1155)/145))
    C+=light(col(13,-11,-13),oval(x-148,z-1101,60,34)*S(-50,-174,y))
    C+=light(col(4,-18,-25),tuft*G((z-1376+.003*X*X+7*sin(X/31)+y*.23)/5))
    curl=z-1346-12*sin((X+53)*.046)-.25*(y+109)+2*f
    C-=light(col(24,32,38),G(curl/6)*tuft+.44*G((curl-23)/4)*tuft)
    C+=light(col(14,12,10),G((curl-8)/5)*tuft)
    # Charcoal stripes sweep from the nose over both eyes and down the nape
    front=S(35,-54,y)
    inside=31+14*S(1225,1300,z)-9*S(1130,1085,z)
    outer=139+42*S(1175,1250,z)-38*S(1150,1113,z)-65*S(1139,1105,z)
    edge=mn(x-inside,outer-x)
    edge=mn(edge,z-1093-.43*x+.0014*(x-104)**2)
    edge=mn(edge,1345-z+.28*(x-86))
    back=mn(x-42+11*sin(z/45),154-x+17*sin(z/40))
    back=mn(back,z-998-.007*(x-98)**2)
    back=mn(back,1344-z+.39*(x-85))
    mask=S(-5,4,front*edge+(1-front)*back+4.5*f+3*sin(.11*z+.03*y))
    if g=='ear':
        mask=mx(mask,S(1280,1310,z))
    D=palette(col(35,27,32),col(64,51,49),col(113,94,83),L)+light(col(11,10,10),f)
    D+=light(col(21,12,8),oval(x-82,z-1180,55,52)*front)
    if g=='ear':
        d=rad((x-201)-(z-1337)*.24,(z-1337)*.84)
        D=mix(D,col(32,19,24)+light(col(78,38,32),oval(x-200,z-1322,31,23)),S(43,24,d)*S(-5,-37,y))
        D+=light(col(19,13,9),G((d-39)/6))
        rim=z-1376+.35*(x-198)+8*f
        D=mix(D,C,S(-3,6,rim))
    C=mix(C,D,mask)
    C=shadow(C,.58*oval(z-1183,y+94,6,32)*S(173,204,x))
    C=shadow(C,.48*oval(z-1324-7*sin(X/32),X-3,7,63)*S(-70,-100,y))
    if g in ('head','muzzle'):
        # soft ochre shadow from wire rims and brow fur
        e=x-84; v=z-1181
        lens=rad(e,v+6)
        C=shadow(C,G((lens-52)/6)*front*.49)
        C+=light(col(21,11,0),G((lens-49)/4)*front*.6)
        # smile cut into the cream of the cheek and muzzle
        sm=z-(1045+37*(x/100)**2.55)
        sm-=.125*(y+283)
        vis=S(-130,-181,y)*S(112,102,x)*S(-337,-313,y)
        C=shadow(C,(G(sm/5)*.44+G(sm/12)*.19)*vis)
        C+=light(col(17,15,9),G((sm+6)/4)*vis)
        C=mix(C,col(65,31,28),vis*stroke(sm,1.62+1.91*G((x-89)/26),.8))
        dimple=z-1098+(.031*(x-108)**2)
        C=shadow(C,.6*oval(x-106,z-1097,18,11)*front+.44*G(dimple/5)*G((x-107)/15)*front)
        C=mix(C,col(71,37,31),stroke(dimple,1.9,1.2)*G((x-106)/11)*front)
        # freckles by the whisker roots
        for Y,Z,r in [(-264,1085,2.8),(-280,1095,2.2),(-284,1081,2.3),(-299,1090,2.)]:
            C=shadow(C,near(y-Y,z-Z,r)*.63)
        # nose leather
        if g=='muzzle':
            D=palette(col(41,21,29),col(92,50,43),col(160,98,78),L)
            D+=light(col(29,24,20),oval(x-16,z-1117,21,6)*S(-350,-379,y))
            D+=light(col(81,68,54),oval(X+15,z-1119,9,3)*S(-350,-377,y))
            D=shadow(D,stroke(X,1,.7)*S(1123,1098,z)*.55)
            nv=z-1099-.46*(x-19)
            D+=light(col(54,37,29),oval(x-18,nv+6,9,3))
            D=mix(D,col(29,13,17),S(1.12,.76,rad((x-19)/7,nv/4.7))*S(-360,-375,y))
            C=shadow(C,G((y+344)/9)*.45)
            D+=light(col(136,119,93),oval(X+11,z-1114,10,3.3)*S(-359,-380,y))
            C=mix(C,D,S(-346,-350,y+1.8*G((z-1102)/20)))
        else:
            # raised eyebrows
            brow=z-1269+.009*(x-84)**2+.06*(x-84)-(X<0)*5
            taper=sqrt(sat(1-((x-86)/48)**2))
            b=abs(brow)-taper*(13.6-.092*(x-83))
            bm=front*S(49,42,abs(x-86))
            C=shadow(C,G((brow+9)/16)*bm*.82)
            C=mix(C,col(23,16,22)+light(col(54,45,45),G((brow-6)/5))+light(col(9,8,7),f),S(2,-1,b+f)*bm)
            # sculpted almond lid, reflected sky, amber iris, pupils & pin lights
            v+=1.5+e*.098
            e=e+2
            d=rad(e*.79,v*np.where(v>0,1,1.27))-.0018*e**2-26
            C=shadow(C,front*G((d-3)/12)*.93)
            C+=light(col(42,32,25),G((d-10)/3)*S(0,-12,v)*front)
            lid=col(28,17,24)+light(col(32,19,13),S(3,-21,v))
            C=mix(C,lid,S(2,-1,d-3.8-3*S(0,16,v))*front)
            eye=mix(col(175,122,91),col(255,244,216),S(-2,13,-d))
            eye-=light(col(38,41,45),S(8,25,v))
            u=e+5
            r=rad(u,v-.2)
            iris=mix(col(65,28,20),col(218,118,33),S(2,-21,v))
            iris+=light(col(26,20,12),sin(24*atan(v,u))*G((r-16)/4))
            iris=mix(iris,col(36,18,20),S(17,21,r))
            iris=mix(col(26,15,22),iris,S(13,15.5,r))
            iris+=light(col(62,57,53),oval(u,v-9,16,7))
            eye=mix(eye,iris,S(22.7,20.7,r))
            eye=shadow(eye,G((v-19)/8)*.48)
            eye=mix(eye,col(255,253,239),near(u*np.sign(X)+6,v-9,5.75))
            eye=mix(eye,col(255,231,158),near(u*np.sign(X)-9,v+6,2.6))
            C=mix(C,eye,S(.8,-1,d)*front)
    return C
def metal(nz,ny,nx,x,y,z):
    m=nz*.73-ny*.55-nx*.35
    C=palette(col(106,46,14),col(205,111,15),col(255,206,78),m+.16)
    C+=light(col(123,117,81),G((m-.51)/.086))
    C+=light(col(77,56,21),S(-.56,-1,m))
    C+=light(col(55,61,86),G((x+z*.6-661)/14)+G((x+z*.5-709)/8))
    return C
cream=col(255,235,185)
def badge(C,x,z,front=False):
    X=x;x=abs(x)
    r=rad(x,z)
    if not front:
        C=shadow(C,S(116,102,r)*.86)
        C=mix(C,col(238,199,146),S(108,104,r))
        C=mix(C,col(253,232,188),S(101,97,r))
        C=shadow(C,stroke(r-98,1.45)*.69)
        C+=light(col(26,21,10),stroke(r-103,2))
        C=shadow(C,stroke(r-92,1.)*.42*(.75+.25*sin(82*atan(x,z))))
    # pin with two bands
    u=x+.0
    w=np.interp(z,[-85,-78,-71,-60,-45,-29,-17,0,19,28,38,54,64,70,73,77],[0,18,26,29,31,32,30,26,19,17,18,22,20,16,12,0])
    d=mn(w-u,mn(76-z,z+78))
    C=shadow(C,S(-7,-2,d)*.65)
    D=cream if front else mix(col(179,41,34),col(255,90,51),S(-32,10,-X))
    C=mix(C,D,S(-3,1,d))
    if not front:
        C=mix(C,col(143,32,26),stroke(d-4,1)*.62)
        C=mix(C,col(255,242,212),S(4,9,d))
    C=mix(C,col(165,31,17),S(-1,2,d)*(stroke(z-24,4)+stroke(z-38,3)))
    # four-point starbursts
    for x0,z0,size in [(63,0,24),(52,41,8),(51,-43,7)]:
        a=abs(x-x0);b=abs(z-z0)
        gem=mx(size-a-b-.19*a*b,size*.67-mx(a,b)*1.35-2.2*abs(a-b))
        C=shadow(C,S(-3,1,gem)*.75)
        C=mix(C,mix(col(211,112,12),col(255,210,65),S(-1,2,b-a)),S(-1,1,gem))
        C=mix(C,white,S(5,1,a+b))
    return C
def outfit(g,X,y,z,nx,ny,nz,L,ao,t):
    x=abs(X)
    front=S(0,-40,y)
    D=palette(col(108,16,34),col(205,40,39),col(255,96,65),L)
    if g=='sleeve':
        D+=light(col(11,5,4),(sin(y*.105+.27*nx+.018*z)+noise(x/13,y/13)*.4)*S(-1,2,t))
        D=shadow(D,G((t-.05)/.135)*.56+G((t-4.8)/.09)*.32+S(4.79,5.25,t)*.46)
        D+=light(col(25,18,16),G((t-4.66)/.11)+G((t-4.98)/.08))
        D=mix(D,light(cream,.57+.38*L),stroke(t-4.04,.14,.054))
        D=mix(D,paws(X,y,z,nx,ny,nz,L),S(5.68,5.92,t))
        return collar(D,X,y,z,nx,ny,nz,L)
    # woven pants shade under untucked shirt
    P=trousers(X,y,z,L)
    P=shadow(P,S(.36,3.1,t)*.65)
    a=atan(x,abs(y)+.01)
    stripe=S(.16,.13,abs(a-.49))+.55*S(.16,.13,abs(a-1.08))
    D-=light(col(36,7,3),stripe)
    D+=light(col(12,7,4),stroke(a-.67,.007,.008))
    side=S(.32,1.24,a)
    fold=z-566-28*sin(a*2.3+X*.003)+5*sin(X*.062)
    folds=(G(fold/13)+.72*G((fold-48+15*sin(X/40))/12)+.47*G((z-757+48*a+35*sin(y/34))/13))*side
    D=shadow(D,folds*.61)
    D+=light(col(30,17,9),G((fold+18)/11)*side+G((fold-31)/13)*side)
    D=shadow(D,stroke(t-4.35,.041,.064)*.44+S(4.03,3.39,t)*.63)
    D+=light(col(35,19,10),G((t-4.2)/.12))
    # center front opening and four bakelite buttons
    line=X+5+2*sin(z/35)
    split=S(561,507,z)*11
    pl=shadow(D,G((line+split)/6)*.82+G((line+split)/21)*.26)
    pl=mix(pl,P,S(1,-1,abs(line)-split))
    pl+=light(col(29,14,9),G((line-6-split)/2.2))
    pl=shadow(pl,stroke(line-30,1)*.3*(.62+.38*sin(z*1.03)))
    for z0 in [561,649,737,825]:
        dx,dz=X-11,z-z0
        r=rad(dx,dz)
        pl=shadow(pl,.99*oval(dx,dz+4,14,14))
        B=mix(col(184,107,52),white,S(13,2,r))
        B=mix(B,cream,stroke(r-8,1.55,1.1))
        B=shadow(B,near(abs(dx)-2.9,dz,1.8))
        pl=mix(pl,B,S(11,9,r))
    # patch pocket with piping and enamel pin
    px,pz=X-113,z-779+.07*(X-113)
    pocket=poly(px,pz,[(-44,49),(42,49),(40,-27),(33,-38),(0,-48),(-36,-39),(-42,-31)])
    pl=shadow(pl,G((pocket+4)/5)*.59)
    pl=mix(pl,D+col(11,3,0),S(-1,1,pocket))
    pl=shadow(pl,stroke(pocket-4,1.5)*.43)
    pl=mix(pl,light(cream,.91),stroke(pz-34,2.7)*S(0,2,pocket))
    pl=badge(pl,px*3.6,(pz-75)*3.25,True)
    back=badge(D,X,z-755)
    D=mix(back,pl,front)
    return mix(P,collar(D,X,y,z,nx,ny,nz,L),S(3.2,3.55,t))
def collar(D,X,y,z,nx,ny,nz,L):
    x=abs(X)
    front=S(-32,-85,y)
    # pressed lapel, neck opening, broad camp collar
    lap=poly(x,z,[(0,839),(74,932),(127,893),(65,874),(43,867)])
    collar=poly(x,z,[(71,920),(100,972),(147,962),(172,887),(103,906),(98,911)])
    edge=(x*1.04+848)-z
    b=S(3,-2,edge)*front
    neck=palette(col(119,78,63),col(216,180,134),white,L)+light(col(12,10,10),fibers(x,y+z))
    D=mix(D,neck,b)
    for d in [lap,collar]:
        fg=S(11,-54,y)*S(191,177,x)
        D=shadow(D,fg*(.69*G((d+5)/7)+.25*G((d+7)/18)))
        B=palette(col(156,90,63),col(239,199,149),white,L+.09)
        B=shadow(B,stroke(d-6,1.15)*.35)
        B+=light(col(18,15,9),G((d-2)/1.5))
        D=mix(D,B,S(-1.4,1.3,d)*fg)
    B=palette(col(143,78,57),col(243,199,145),white,L)
    u=mn(z-926+8*sin(X*.017),170-x+.36*(z-927))
    D=shadow(D,G((u+5)/6)*(1-front)*.87)
    B=shadow(B,stroke(u-7,1.3)*.38)
    D=mix(D,B,S(-2,2,u)*S(-93,-40,y))
    return D
def paws(X,y,z,nx,ny,nz,L):
    n=fibers(y+.23*z+.37*abs(X)+6*sin(z/25),z)
    C=palette(col(37,27,35),col(80,70,77),col(140,128,120),L)
    C+=light(col(9,9,10),n)
    C+=light(col(18,12,6),S(400,345,z))
    C=shadow(C,G((z-461+8*sin(y/24))/5)*.31)
    C=shadow(C,G((z-395-8*sin(.145*y))/5)*S(355,383,abs(X))*.37)
    C+=light(col(16,13,10),G((abs(X)-380)/11)*G((z-380)/24))
    return C
def trousers(X,y,z,L):
    x=abs(X)
    D=palette(col(19,17,37),col(44,47,76),col(87,102,132),L)
    F=z-232+21*sin(x/41)+y*.33
    D=shadow(D,G(F/13)*.52+G((F+35)/9)*.33+G((z-161)/7)*.68)
    D+=light(col(13,13,17),G((F-19)/12)+G((F+24)/12))
    D=shadow(D,stroke(y-10,2)*S(170,210,x)*.57+G((x-4)/6)*S(350,417,z)*.69)
    D+=light(col(12,12,12),G((y-3)/3)*S(170,208,x))
    # Slanted welt pockets under the tail and brushed cotton at the seat
    dy=z-454+.124*(x-132)
    D+=light(col(14,13,16),oval(x-133,z-385,77,101)*S(50,128,y))
    mask=S(67,60,abs(x-139))*S(41,94,y)
    D=shadow(D,.92*mask*(G(dy/5)+.56*G((dy+17)/3)))
    D+=light(col(20,21,26),mask*G((dy+8)/5))
    D=shadow(D,mask*stroke(dy+12,1.8)*(.64+.35*sin(x*.88)))
    D+=light(col(11,11,14),S(158,151,z))
    D=shadow(D,G((z-169)/8)*.37)
    D=shadow(D,stroke(z-144,1.2)*.55+stroke(z-128,1)*.48+S(123,104,z))
    return D
def shoes(X,y,z,nx,ny,nz,L,t):
    x=abs(X)-134
    f=-y
    vamp=119+.26*z-.003*x*x
    D=palette(col(92,24,30),col(198,45,32),col(255,107,69),L)
    D+=light(col(96,102,92),G((nx*.31+ny*.4-nz*.87+.87)/.1)*S(-84,-168,y))
    D+=light(col(48,44,36),oval(x+30,z-64,18,4)*S(146,186,f))
    B=palette(col(132,79,51),col(241,202,148),white,L)
    side=mn(vamp-f,mn(f+54-.33*z,abs(x)-41-.22*(z-73)))
    D=mix(D,B,S(-2,2,side))
    D=shadow(D,stroke(side,2)*.69+stroke(side-7,1)*(.38+.19*sin((z+y)*.85)))
    heel=S(-53,-81,f)
    D=shadow(D,stroke(x+4,2)*.51*heel+G((z-83-.003*x*x)/3)*.85*heel)
    D+=light(col(59,38,20),heel*G((z-47)/5)*G((x+23)/24))
    D=mix(D,B,S(80,85,z)*heel*stroke(z-85-.003*x*x,4))
    D+=light(col(42,40,30),G((side+5)/3)*G((z-57)/20))
    # saddle laces
    D=shadow(D,G((abs(x)-32)/5)*S(39,65,f)*S(153,119,f)*.77)
    for n in range(3):
        d=f-71-21*n-(-1)**n*x*.105
        D=shadow(D,G((d-3)/7)*S(40,35,abs(x))*.94)
        D=mix(D,cream,stroke(d,4.5)*S(35,30,abs(x))*S(51,68,z))
    D=shadow(D,S(4,4.9,t)*.68+G((z-108)/8)*.32)
    welt=palette(col(86,46,34),col(191,119,60),cream,L)
    welt=shadow(welt,stroke(t-5.47,.08,.08)*.49+S(5.55,6.1,t))
    welt=mix(welt,col(56,33,36),S(5.64,5.85,t))
    return mix(D,welt,S(4.44,4.64,t))
def shade(g,p,n,ao,t):
    X,y,z=p.T
    nx,ny,nz=n.T
    dot=-.35*nx-.43*ny+.83*nz
    L=.52+.52*dot+.15*nx**4+.09*ny+.09*nz+.19*mx(ny,0)**2
    L+=.09*(noise((X+y*.4)*.031,z*.04)+noise((y-X*.37)*.046,z*.081))*.28
    if g in ("sleeve","shirt"):ao=mn(.47,ao)
    L-=ao*.55
    if g=='gold':C=metal(nz,ny,nx,X,y,z)
    elif g in ('head','ear','tuft','neck','muzzle'):C=fur(g,X,y,z,nx,ny,nz,L,ao,t)
    elif g in ('shirt','sleeve'):C=outfit(g,X,y,z,nx,ny,nz,L,ao,t)
    elif g=='pants':C=trousers(X,y,z,L)
    elif g=='shoe':C=shoes(X,y,z,nx,ny,nz,L,t)
    else:
        C=paws(X,y,z,nx,ny,nz,L)
        if g=='tail':
            f=fibers(X+.5*z,y)
            tip=S(335,345,y+8*f-11*sin(z/15))
            C=mix(C,light(white,.69+.32*L+.05*f),tip)
            r=rad(X,z-492)
            pant=shadow(trousers(X,y,z,L),.29)
            C=mix(pant,C,mx(S(72,52,r),S(188,208,y)))
    C=light(C,1-ao*(.17 if g in ('gold','head') else .39))
    grit=noise((X+.51*y)*.86,(z+.34*y)*.86)
    if g in ('sleeve','shirt','pants'):
        grit+=.39*sin((X+y*.73+z)*1.17)*sin((z-y)*1.34)
    return C+light(col(9,8,8),grit)
def occlusion(mesh,P,N):
    tree=BVHTree.FromPolygons([v.co for v in mesh.vertices],[f.vertices[:] for f in mesh.polygons])
    result=[]
    count=96
    dirs=np.arange(count)*2.39996;zs=(np.arange(count)+.5)/count
    hemi=np.column_stack([np.cos(dirs)*sqrt(1-zs),np.sin(dirs)*sqrt(1-zs),sqrt(zs)])
    for v in mesh.vertices:
        pt=v.co+v.normal*.002
        rot=v.normal.to_track_quat('Z','Y').to_matrix()
        total=0
        for d in hemi@np.array(rot).T:
            hit=tree.ray_cast(pt,Vector(d),.225)[-1]
            if hit!=None:total+=1/(1+hit*11.)
        result.append(total/count)
    return np.array(result)
def bake(mesh,m,scale=2):
    mesh.calc_loop_triangles()
    P=np.array([v.co[:] for v in mesh.vertices])*1000
    N=np.array([v.normal[:] for v in mesh.vertices])
    A=occlusion(mesh,P,N)
    T=m.attr
    print('ao',np.mean(A),np.max(A), 'normals',N[np.argmin(P[:,1])])
    uv=np.array([v.uv[:] for v in mesh.uv_layers[0].data])*1024*scale
    size=1024*scale
    pos=np.zeros((size,size,8),dtype=np.float32)
    group=np.zeros((size,size),dtype=np.uint8)
    names=['']+sorted(set(m.group))
    table=np.c_[P,N,A,T]
    for tri in mesh.loop_triangles:
        i,j,k=tri.loops
        a,b,c=uv[i],uv[j],uv[k]
        x0,y0=np.floor(mn(a,mn(b,c))).astype(int)
        x1,y1=np.ceil(mx(a,mx(b,c))).astype(int)
        x=np.arange(x0,x1)[None,:]+.5-a[0];y=np.arange(y0,y1)[:,None]+.5-a[1]
        u,v=b-a,c-a
        det=u[0]*v[1]-u[1]*v[0]
        s=(x*v[1]-y*v[0])/det
        t=(y*u[0]-x*u[1])/det
        Y,X=np.where(mn(mn(s,t),1-s-t)>=-1.e-6)
        f=m.group[tri.polygon_index]
        V=table[list(tri.vertices)]
        if f=='sleeve' and 0 in V[:,7]:V[V[:,7]>2,7]=-1
        if f=='shoe' and 0 in V[:,7]:V[V[:,7]>8,7]=-1
        vals=V[0]+(V[1]-V[0])*s[Y,X,None]+(V[2]-V[0])*t[Y,X,None]
        group[Y+y0,X+x0]=names.index(f)
        pos[Y+y0,X+x0]=vals
    del uv
    pixels=np.zeros((size,size,3),np.float32)
    print('area',np.mean(group>0))
    for i,g in enumerate(names[1:],1):
        Y,X=np.where(group==i)
        for j in range(0,len(X),140000):
            idx=(Y[j:j+140000],X[j:j+140000])
            v=pos[idx]
            p=v[:,:3];n=v[:,3:6];ao=v[:,6];t=v[:,7]
            n/=mx(1.e-6,np.linalg.norm(n,axis=1)[:,None])
            pixels[idx]=np.clip(shade(g,p,n,ao,t),0,255)
    mask=group>0
    img=pixels.reshape(1024,scale,1024,scale,3).sum((1,3))
    cnt=mask.reshape(1024,scale,1024,scale).sum((1,3))
    img/=mx(1,cnt)[...,None]
    ok=cnt>0
    for i in range(18):
        n=np.zeros_like(img)
        cnt=np.zeros_like(ok,dtype=np.int8)
        for d in [(0,1),(1,0),(0,-1),(-1,0)]:
            n+=np.roll(img,d,(0,1))
            cnt+=np.roll(ok,d,(0,1))
        img=np.where(ok[...,None],img,n/mx(cnt,1)[...,None])
        ok|=(cnt>0)
    img[~ok]=[83,40,42]
    return img
