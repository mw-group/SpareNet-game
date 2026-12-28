"""Paint a light-independent albedo on the tailored atlas.
All colour ramps and brush functions here operate on sRGB values."""
import numpy as np
from numpy import sqrt,exp,cos,sin,pi,abs,maximum,minimum,clip,arctan2
import sculpt as s
T=2*pi
rects={'head':(8,8,600,353),'coil':(8,464,552,1016),'base':(616,8,1016,184),'foot':(616,200,1016,453),
       'arm-1':(568,469,784,628),'arm1':(800,469,1016,628),'feel-1':(568,644,784,758),'feel1':(800,644,1016,758),
       'wood-1':(8,369,600,401),'wood1':(8,417,600,449),'leaf-1':(568,774,784,1016),'leaf1':(800,774,1016,1016)}
def layout(n,uv):
    a,b,c,d=rects[n]
    u,v=uv.T
    if n.startswith(('feel','arm','wood','foot')):u,v=v,u
    return np.column_stack([a+u*(c-a),b+v*(d-b)])
def sat(x):return clip(x,0.,1.)
def ss(a,b,x):
    t=sat((x-a)/(b-a))
    return t*t*(3-2*t)
def g(x,w=1):return exp(-(x/w)**2)
def dot(x,y,X,Y,w,h=None):return exp(-((x-X)/w)**2-((y-Y)/(h or w))**2)
def ellipse(x,y,X,Y,w=1,h=None):
    return sqrt(((x-X)/w)**2+((y-Y)/(h or w))**2)
def mix(c,d,f):
    return c+(np.asarray(d)-c)*sat(f)[...,None]
def rgb(k):
    return np.array([int(k[i:i+2],16) for i in (0,2,4)],float) if isinstance(k,str) else np.asarray(k)
def ramp(x,*colors):
    stops,tones=zip(*colors)
    tones=np.array([rgb(v) for v in tones])
    return np.column_stack([np.interp(x,stops,c) for c in tones.T])
def glaze(c,tone,k):
    return c+np.asarray(tone)*k[:,None]
def noise(x,y):
    # smooth value noise
    X=np.floor(x);Y=np.floor(y)
    r=ss(0,1,x-X);t=ss(0,1,y-Y)
    def h(a,b): return (sin(a*127.1+b*311.7)*43758.5453)%1-.5
    return (h(X,Y)*(1-r)+h(X+1,Y)*r)*(1-t)+(h(X,Y+1)*(1-r)+h(X+1,Y+1)*r)*t
def face(c,x,y,z):
    # broad rounded cheek panels
    X=abs(x);Z=z
    blush=dot(X,Z,113,418,39,23)
    c=mix(c,rgb('ff7f59'),blush*.71)
    c=glaze(c,[8,12,12],dot(X,Z,10,504,40,63))
    c=mix(c,rgb('ffc46e'),dot(X,Z,25,451,52,27)*.26)
    # thin peach freckles with warm bevel
    for i,(px,pz,r) in enumerate([(128,422,3.6),(118,429,3.1),(104,419,3.45),(119,413,2.75),(96,411,2.1)]):
        d=ellipse(X,Z,px,pz,r,r*1.14)
        c=mix(c,rgb('c46226'),ss(1.65,.8,d)*.62)
        c=mix(c,rgb('ffb537'),ss(1.12,.64,d))
        c=mix(c,rgb('fff5bf'),dot(X,Z,px-.5,pz+1,r*.78,r*.59))
    # 'bean' shaped eyes. Slightly straighter inside edge, plush lower lid
    u=(X-67)/48.5
    v=(Z-470+2*u)/47.8
    r=(abs(u+.08*v)**2.25+abs(v)**2.25)**(1/2.25)
    v1=v-.04+.035*u
    top=ss(-.5,.75,v1+.24*u)
    c=mix(c,rgb('ac4824'),.5*g(r-1,.201))
    c=mix(c,rgb('9b3522'),.45*g(r-1.17,.168)*ss(0,.74,v1))
    c=mix(c,rgb('fffcdb'),g(r-1.11,.061)*.82*ss(.1,-.72,v1))
    edge=1.013+.119*top
    c=mix(c,ramp(v,(-1,'8b3725'),(-.46,'502122'),(.1,'2d121f'),(.68,'441c21'),(1.2,'301123')),ss(edge+.025,edge-.017,r))
    c=mix(c,rgb('94452a'),.63*g(r-edge+.037,.022)*top*ss(0,.8,-u+.45))
    sclera=ramp(r+.17*v,(-.1,'fffefd'),(.54,'fff9e1'),(.88,'ffeacb'),(1.17,'a86046'))
    sclera=glaze(sclera,[-12,-28,-35],ss(.48,1.1,v))
    c=mix(c,sclera,ss(1.004,.95,r))
    # chocolate iris with amber sunburst, deep limbal ring and shaded pupil
    a=(X-60.3)/35.1;b=(Z-466)/37.1
    ir=sqrt(a*a+b*b);k=arctan2(b,a)
    iris=ramp(b,(-1,'d2762a'),(-.68,'c05b18'),(-.36,'934018'),(.01,'602116'),(.33,'491a1a'),(.75,'32141b'),(1,'1f101a'))
    rays=noise(cos(k)*41,sin(k)*41+ir*4)
    iris=glaze(iris,[33,27,12],(rays+.19*sin(k*18+ir*2))*ss(.1,-.62,b))
    iris=glaze(iris,[32,29,12],dot(a,b,.2,-.64,.56,.21))
    iris=mix(iris,rgb('31111b'),ss(.8,1,ir)*.91)
    iris=mix(iris,rgb('250f19'),g(ir-.966,.047)*.83)
    pr=ellipse(a,b,-.011,.064,.671,.694)
    pup=ramp(b,(-.64,'321420'),(-.24,'190c1a'),(.17,'180e19'),(.59,'281727'),(.86,'452834'))
    iris=mix(iris,pup,ss(1.04,.955,pr))
    iris=glaze(iris,[43,36,54],dot(a,b,.11,.36,.82,.46)*.65)
    c=mix(c,iris,ss(1.039,.976,ir)*ss(1.011,.964,r))
    # reflected sky and two points of light
    dx=-np.sign(x)*.31
    c=glaze(c,[72,56,37],dot(a,b,dx,.493,.37,.33))
    c=mix(c,rgb('fffced'),ss(.233,.173,ellipse(a,b,dx,.493)))
    c=mix(c,rgb('fffbcf'),.88*ss(.11,.043,ellipse(a,b,-dx*1.4,-.36)))
    # curved, tapered brows
    f=clip((X-50)/48,0,1)
    xx=50+48*f; yy=544+6*sin(f*pi)-15*f*f
    ds=sqrt((xx-X)**2+(Z-yy)**2+maximum(0,y+773)**2)
    wd=7.2*(1-.81*f**2)
    c=mix(c,rgb('ad4922'),g((yy-4-Z),10)*g((xx-X),10)*.44)
    c=mix(c,ramp((Z-yy)/wd,(-1,'3c161e'),(-.37,'4b1b17'),(.37,'803721'),(.72,'662313'),(1,'4b1d18')),ss(wd+1.4,wd-.75,ds))
    c=glaze(c,[56,39,24],g(Z-yy-wd*.49,1.7)*ss(48,56,X)*ss(100,64,X))
    # deep smiling mouth, sculpted upper lip, tooth and tongue
    a=x/40.5
    b=(Z-398)/28.5
    r=abs(a)
    high=.62+.29*r*r
    low=-1.015+1.5*r**2.32
    d=maximum(maximum(b-high,low-b)*.93,1.52*(r-1))
    d=maximum(d,sqrt(maximum(0,r-.774)**2*2.3+maximum(0,b-.578)**2)-.334)
    c=glaze(c,[7,16,25],g(d-.19,.12)*ss(-.26,-.54,b))
    c=mix(c,rgb('d36e40'),.61*g(d,.135))
    c=mix(c,rgb('ac4323'),.56*dot(r,b,.87,.61,.28,.34))
    mouth=ramp(b,(-1,'a12c29'),(-.65,'721822'),(-.09,'4e111f'),(.31,'3b0a19'),(.92,'290d13'))
    tooth=ellipse(a,b,0,.76,.57,.34)
    mouth=mix(mouth,ramp(b,(.42,'fff1cf'),(.62,'d7a281'),(.75,'7d3d2e')),ss(1.07,.95,tooth))
    tongue=ellipse(r,b,.2,-.862,.54,.641)
    tc=ramp(b,(-1,'be3d33'),(-.6,'ff7563'),(-.29,'f75952'),(-.1,'c8333e'))
    tc=glaze(tc,[-43,-31,-19],g(a,.076)*ss(-.77,-.22,b))
    tc=glaze(tc,[24,38,34],dot(a,b,-.28,-.435,.23,.12))
    mouth=mix(mouth,tc,ss(1.075,.938,tongue))
    mouth=mix(mouth,rgb('6d1520'),g(d,.12)*ss(.13,-.6,b)*.6)
    c=mix(c,mouth,ss(.026,-.041,d))
    c=mix(c,rgb('ffb580'),dot(X,Z,0,423,24,4)*.63)
    c=mix(c,rgb('fffadc'),dot(X,Z,0,432,16,6)*.82)
    return c
def skin(n,p,nor,v,u,ao):
    x,y,z=p.T;nx,ny,nz=nor.T
    # skylight, warm subsurface fill, golden bounce
    l=.535+.385*nz-.128*ny-.087*nx
    if n=='head':
        l=l+(.64+(z-450)*.0021-(y+720)*.00062-.00035*x-l)*.58*ss(350,450,z)
        l+=.105*dot(x,z,0,477,110,61)
        l+=.14*dot(x,z,0,383,83,30)*ss(-744,-822,y)
    if n in ('foot','link','head') or n.startswith('arm'):
        l-=.17*ss(189,107,z)
        l+=.215*dot(x,z,0,227,78,72)*ss(-608,-704,y)
        l+=.10*dot(x,y,-23,-61,62,67)*ss(171,212,z)
        l+=.066*ss(-560,-750,y)*ss(405,311,z)
    if n.startswith('arm'):
        l+=.034*ss(0,.22,v)
        l-=(.195*dot(u,v,.701,.32,.137,.27)+.067*g(minimum(u,1-u),.18))*ss(0,.197,v)
        l-=.15*g(v-.503,.09)*g(u-.315,.136)
        l+=.115*g(v-.545,.075)*g(u-.423,.12)
    if n in ('foot','link','head') or n.startswith('arm'):
        # pooled shade under the chin, and a warm rim around the flanks
        l-=.287*dot(x,z,0,326,141,37)*ss(-560,-719,y)
        l-=.194*dot(x,z,0,323,136,54)*dot(y,z,-545,330,119,93)
        l-=.27*dot(y,z,-255,291,152,65)*ss(162,93,abs(x))
        l-=.17*ss(-461,-354,y)*ss(83,145,abs(x))*dot(y,z,-324,281,115,44)
        l-=.167*dot(y,z,-517,232,64,59)*dot(x,z,-132,253,46,60)
        l-=.167*dot(y,z,-517,232,64,59)*dot(x,z,132,253,46,60)
        l+=.083*dot(x,z,0,220,66,64)*ss(-664,-712,y)
        l+=.04*dot(y,z,-82,177,65,51)
    c=ramp(l,(-.18,'883734'),(.025,'ae5942'),(.24,'d88b55'),(.49,'f7be7e'),(.73,'ffe0a2'),(.91,'ffefba'),(1.12,'fffae1'))
    c=mix(c,rgb('ffba78'),ss(-.38,-.98,nz)*.18)
    c=glaze(c,[25,25,25],g(nx+.23,.38)*g(nz-.62,.27)*ss(.12,-.49,ny))
    if n=='head':
        cf=face(c,x,y,z)
        c=mix(c,cf,ss(-734,-784,y))
    elif n=='foot':
        # faint speckles and scalloped edge along the foot
        edge=z-159-5*sin(y*.02)-.00075*maximum(0,-y-490)**2
        c=mix(c,rgb('ffca86'),ss(4,-6,edge)*.32)
        c=glaze(c,[12,18,11],g(edge-2,4)*.68)
        c=glaze(c,[-15,-13,-10],g(edge+5,5))
        for i,(yy,zz,rad) in enumerate([(-83,190,6),(-110,201,12),(-119,177,5),(-150,185,7),(-245,189,9),(-268,177,5),(-612,246,7),(-637,257,4),(-657,237,6)]):
            c=mix(c,rgb('ffefaf'),ss(rad+1,rad-1,ellipse(y,z,yy,zz))*.64)
    elif n.startswith('arm'):
        # folds of three curled digits around each wooden handle
        for j,cut in enumerate([.648,.819]):
            d=v-cut+.045*cos((u-.25)*T)-.018*sin(u*T*2)
            f=ss(.264,.349,u)*ss(.876,.696,u) if j==0 else ss(.178,.332,u)*ss(.895,.71,u)
            c=mix(c,rgb('9b4729'),f*(.32*g(d,.053)+.49*g(d,.011)))
            c=glaze(c,[21,26,25],f*g(d-.044,.021))
        q=ellipse(v,u,.548,.215,.207,.121)
        c=mix(c,rgb('aa492b'),ss(.445,.59,v)*ss(.07,.212,u)*(.76*g(q-1,.073)+.24*g(q-1,.302)))
        c=glaze(c,[35,45,33],dot(v,u,.622,.257,.112,.061))
        c=mix(c,rgb('a54f2c'),ss(.907,1.02,v)*.77)
        c=mix(c,rgb('b86637'),.41*g(v-.46+.035*cos(u*T),.018)*ss(.32,.04,abs(u-.23)))
    elif n.startswith('feel'):
        a=u*T
        k=cos(a+.7)*.4+.32*sin(a)+.33
        b=.43+.38*nz-.17*ny-.122*nx
        c=mix(c,rgb('c8723a'),.75*g(v-.508,.039))
        ink=ramp(b,(0,'26142c'),(.27,'311c3e'),(.57,'45315e'),(.83,'67518e'),(1,'8e78b5'))
        ink=glaze(ink,[44,27,16],ss(-.53,-1.,nz))
        spec=dot(nx,ny,-.28,-.50,.42,.33)*ss(.1,.75,nz)
        ink=glaze(ink,[80,75,95],spec)
        ink=mix(ink,rgb('fff6ea'),ss(.56,.942,spec))
        ink=glaze(ink,[47,34,39],g(nz-.43,.33)*ss(0,.89,ny))
        c=mix(c,ink,ss(.503,.544,v))
    return c
def shell(n,p,nor,v,u,ao):
    x,y,z=p.T;nx,ny,nz=nor.T
    # Match the spiral's growth equation to the sculpted groove
    if n=='coil':
        xx=(u-.5)*498;yy=(v-.5)*498
        a=arctan2(yy,xx)
        dist=sqrt(xx*xx+yy*yy)
        r=np.interp(dist,[0,206,213,231,248],[0,206,218,241,248])
        h=(p-s.C)@s.A
    else:
        a=u*T
        r=248+182*(1-v)
    gro=(np.log((r+14)/138)/.66-a/T)
    low=ss(221,164,r)*ss(3,16,r)
    q=gro%1
    valley=minimum(q,1-q)
    # hue turns through apricot, persimmon and warm reflected reds
    l=.53+.36*nz-.105*nx+.028*ny
    if n=='coil':
        l=l+(.635+.00123*yy+.00035*xx+.23*ss(248,90,r)-l)*.54*ss(248,209,r)
        relief=np.interp(q,[0,.045,.12,.23,.34,.54,.80,.94,1],[-.76,-.56,-.24,-.06,.044,.058,-.153,-.523,-.76])
        l+=relief*low
        l+=.096*g(r-186,31)*ss(165,215,r)
        l-=.026*ss(205,248,r)
    else:
        l+=.032*ss(1,.81,v)-.243*ss(.63,.13,v)+.084*g(v-.585,.158)
    # large streaks and individual small arcing growth marks
    sweep=r+1.45*sin(7*a+r*.021)+.86*sin(17*a-r*.039)
    brush=noise(cos(a)*12+3*sin(r/79),sweep*.26)+.45*noise(sin(a)*24+cos(a)*5,sweep*.70)
    dry=noise(21*cos(a)+r*.024,21*sin(a)+r*.031)
    l+=.068*brush+.034*dry+.017*sin(sweep*.168)
    c=ramp(l,(-.38,'531325'),(-.15,'792125'),(.08,'a73120'),(.33,'d74a20'),(.55,'ef6825'),(.74,'ff8e2c'),(.90,'ffac3b'),(1.15,'ffe392'))
    if n=='coil':
        # short glints collected along the upper lip of the coil
        mid=g(q-.575,.115)*low+g(r-196,19)*ss(150,210,r)
        light=ss(-.45,1,sin(a+.53)+.38*cos(a*2-1))
        c=glaze(c,[28,40,22],mid*(.62+.84*light+brush*.41))
        fine=g(q-.64,.033)*low+g(r-194,3.2)
        c=mix(c,rgb('ffda64'),fine*ss(-.2,.32,brush+.16)*.47)
        c=mix(c,rgb('ffeda2'),mid*g(sin(a*4.5+.95+.009*r),.51)*(.25+.55*light)*(.72+brush*.69))
        c=mix(c,rgb('84211f'),low*g(valley,.035)*.36)
        flake=dot(xx,yy,120,141,25,28)+dot(xx,yy,56,66,13,14)+dot(xx,yy,-140,104,16,17)
        c=mix(c,rgb('fff4b2'),flake*ss(.28,.8,l)*(.68+.32*brush))
        c=glaze(c,[32,24,20],flake**3)
    else:
        t=sin(29*a+3*v+sin(a)*9)
        c=glaze(c,[15,23,4],g(t,.27)*ss(.4,1,v)*.59)
        c=mix(c,rgb('89211c'),ss(.55,.272,v)*.33)
    # Broken honey-coloured bands and small sky reflections on the shoulder
    band=sweep+3.2*sin(3*a+.2)+1.7*cos(5*a+1.4)
    sheen=ss(-.53,.80,sin(a))
    c=glaze(c,[-16,-21,-14],g(band-300,10)*(.75+.5*brush))
    c=glaze(c,[23,35,24],(g(band-267,12)+.48*g(band-288,4))*(.4+.63*sheen+.2*dry+.53*brush))
    spark=g(band-261,11)*(g(cos(a)-.69,.13)+g(cos(a)+.71,.114))*ss(.31,.72,sin(a))
    c=mix(c,rgb('ffe880'),spark*(.56+brush*.3))
    c=mix(c,rgb('fff3b3'),spark**3*.83)
    c=glaze(c,[32,32,26],g(band-281,1.39)*sheen*(.7+brush)*.83)
    phase=a*18+.44*sin(r*.063)+.073*brush+r*.015
    faults=g(sin(phase),.16)*ss(.22,.89,cos(5*a+3*sin(a*7)+r*.04))
    c=glaze(c,[-29,-23,-10],faults*.74)
    c=glaze(c,[19,22,15],g(sin(phase-.28),.18)*faults**.18)
    if n=='base':
        sk=skin('link',p,nor,v,u,ao)
        sk=glaze(sk,[-65,-65,-43],ss(.022,.215,v))
        v=v+.047*ss(-352,-441,y)
        c=mix(c,rgb('621123'),.49*g(v-.247,.051))
        c=mix(c,rgb('ffb355'),.29*g(v-.294,.026))
        c=mix(c,sk,ss(.235,.210,v))
    return c
def stick(n,p,nor,v,u,ao):
    a=u*T
    light=.5-.43*cos(a)-.13*sin(a)
    bend=sin(a*5-v*7)*.44+.36*sin(v*19+a*2)
    grain=.037*sin(a*12+bend*2)+.044*sin(a*9+v*4)+.105*noise(v*10,u*21)
    c=ramp(light+grain,(-.15,'562223'),(.13,'783519'),(.41,'985023'),(.65,'ba6c2d'),(.82,'d99146'),(1.12,'ffc465'))
    c=glaze(c,[-32,-27,-19],ss(.12,0,v))
    for a0,a1 in [(.04,.086),(.89,.936),(.945,.99)]:
        d=minimum(v-a0,a1-v)
        c=mix(c,rgb('4e1f1c'),ss(-.015,0,d)*.92)
        base=light+.17*g(d-.009,.004)-.31*g(d,.004)
        gold=ramp(base,(0,'a44a12'),(.27,'d28725'),(.65,'fbbf3f'),(.9,'ffe479'),(1.12,'fffbd1'))
        c=mix(c,gold,ss(-.002,.002,d))
    return c
def blade(n,p,nor,v,u,ao):
    # raised midrib and alternating pairs of sweeping veins, both sides
    a=(u-.5)*T
    x=sin(a)
    k=abs(x)
    l=.61+.12*cos(a)-.15*x+.13*sin(3*v-.55)+.044*noise(u*16,v*11)
    l+=.044*sin(v*29-3*k+k*k)
    l-=.29*ss(.16,0,v)
    l+=.085*ss(.77,1,v)
    for i,j in enumerate([.068,.256,.47,.673,.817]):
        t=v-j-(.038+.03*(i%2))*k-.166*k**2-.015*sin(x*3+i)-.03*x
        power=ss(.94,.52,k)*(.8 if i>2 else 1)
        l+=power*(.25*g(t,.012)-.18*g(t+.026,.024))
    l-=.25*g(k-.121,.088)
    l+=.055*noise(42*u,70*v)
    edge=abs(cos(a))
    l+=.18*g(edge-.18,.086)-.19*g(edge,.12)
    c=ramp(l,(0,'244527'),(.3,'38681c'),(.49,'538819'),(.75,'8aba21'),(.93,'b5d930'),(1.14,'dced6c'))
    width=.131-.075*v
    high=ramp(x/width,(-1,'689125'),(-.45,'c2df39'),(-.20,'f5f883'),(.4,'d4e640'),(1,'749124'))
    c=mix(c,high,ss(width+.021,width-.021,k))
    return c
def generate(normals,occlusion,scale=1):
    w=1024*scale
    meta=np.zeros((w,w,10),np.float32)
    labels=list(rects)
    conflicts=0
    for f,n,uv in s.F:
        pts=layout(n,uv)*scale
        a,b=np.maximum(0,np.floor(pts.min(0)).astype(int))
        c,d=np.minimum(w,np.ceil(pts.max(0)).astype(int))
        Y,X=np.mgrid[b:d,a:c]
        st=np.column_stack([X.ravel()+.5,Y.ravel()+.5])
        k=(st-pts[0])@np.linalg.inv(pts[1:]-pts[0])
        bc=np.column_stack([1-k.sum(1),k])
        valid=bc.min(1)>=-1e-8
        xx=X.ravel()[valid];yy=Y.ravel()[valid]
        conflicts+=np.count_nonzero((meta[yy,xx,9]>0)&(bc[valid].min(1)>1e-6))
        attrs=np.column_stack([np.array([s.V[i] for i in f]),normals[f],uv,occlusion[f]])
        meta[yy,xx,:9]=bc[valid]@attrs
        meta[yy,xx,9]=1+labels.index(n)
    assert not conflicts,conflicts
    active=meta[:,:,9]>0
    print("UV coverage %",round(active.mean()*100,2))
    out=np.zeros((w,w,3),np.float32)
    for i,n in enumerate(labels):
        idx=meta[:,:,9]==i+1
        m=meta[idx,:9].astype(float)
        p=m[:,:3];N=m[:,3:6];N/=np.maximum(.0001,np.linalg.norm(N,axis=1)[:,None])
        u,v,ao=m[:,6:].T
        fn=shell if n in ['coil','base'] else stick if 'wood' in n else blade if 'leaf' in n else skin
        col=fn(n,p,N,v,u,ao)
        x,y,z=p.T
        # irregular brushed surface tooth
        tooth=noise((x+.52*y)/4,(z-.41*y+.21*x)/2.2)+.6*noise((x+y)/2,(z-y)/1.2)
        col=glaze(col,[7,7,8],tooth)
        oc=sat(ao-.02)**1.04
        col=col*(1-oc[:,None]*[.64,.793,.81])
        out[idx]=col
    del meta
    for i in range(9*scale):
        ids=np.where(~active)
        if not len(ids[0]):break
        # simultaneous border dilation
        fill=np.zeros_like(active,dtype=np.uint8)
        batch=np.zeros_like(out)
        for axis in [0,1]:
            for k in [1,-1]:
                cand=np.roll(active,k,axis)&~active
                fill+=cand
                batch[cand]+=np.roll(out,k,axis)[cand]
        fill_ids=fill!=0
        out[fill_ids]=batch[fill_ids]/fill[fill_ids,None];active|=fill_ids
    out[~active]=[115,56,41]
    if scale>1:out=out.reshape(1024,scale,1024,scale,3).mean(axis=(1,3))
    return sat(out/255.)
