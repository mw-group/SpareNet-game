"""The colour bake. Stroke coordinates in texels of finished atlas.
All repeated surfaces use identical UVs. The antialias filter and bleed
are applied before the single JPEG encoding.
"""
import numpy as np
import bpy
from model import rects
from math import pi
from numpy import sin,cos,exp,abs,sqrt,minimum as mn, maximum as mx
TAU=2*pi

def C(h):
    return np.array(list(bytes.fromhex(h)),dtype=np.float32)
def clip(x):
    return np.clip(x,0,1)
def ease(x):
    x=clip(x)
    return x*x*(3-2*x)
def g(x,c,w):
    return exp(-((x-c)/w)**2)
def mod(x,t=1):
    return (x+.5*t)%t-.5*t
def ramp(x,*stops):
    if type(stops[0])==str:stops=list(zip(np.linspace(0,1,len(stops)),stops))
    pos,colors=zip(*stops)
    colors=np.array([C(c) if type(c)==str else c for c in colors])
    return np.stack([np.interp(x,pos,col) for col in colors.T],-1).astype(np.float32)
def mix(a,b,t):
    if type(a)==str:a=C(a)
    if type(b)==str:b=C(b)
    return a+(b-a)*np.asarray(t)[...,None]
def add(a,t,b=(1,1,1)):
    return a+np.asarray(t)[...,None]*np.array(b,dtype=np.float32)
def stroke(d,w=.70):
    return ease(.5-d/w)
def seg(x,y,ax,ay,bx,by,r=1,r2=None,bend=0):
    dx=bx-ax;dy=by-ay
    k=clip(((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy))
    return sqrt((x-ax-dx*k)**2+(y-ay-dy*k-bend*k*(1-k))**2)-(r if r2 is None else r+(r2-r)*k)
def leaf(x,y,x0,y0,dx,dy,w):
    a=(x-x0)*dx+(y-y0)*dy
    b=(x-x0)*dy-(y-y0)*dx
    l=sqrt(dx*dx+dy*dy)
    a=a/(l*l)
    return mx(abs(b/l+.35*sin(TAU*a))-w*clip(4*a*(1-a))**.82,(abs(a-.5)-.5)*l)
def noise(u,v,w,h):
    """Tileable value wash, including the last to first pixel."""
    x=u*w;y=v*h
    i=np.floor(x).astype(np.int32)
    j=np.floor(y).astype(np.int32)
    a=ease(x-i); b=ease(y-j)
    f=rng.uniform(-1,1,(h,w)).astype(np.float32)
    return (f[j%h,i%w]*(1-a)+f[j%h,(i+1)%w]*a)*(1-b)+(f[(j+1)%h,i%w]*(1-a)+f[(j+1)%h,(i+1)%w]*a)*b
def cloud(u,v,n,m):
    return (noise(u,v,n,m)+.55*noise(u,v,n*3,m*3)+.35*noise(u,v,n*7,m*7))
def press(bg,d,ink,lift='fff4bc',shadow='281523',line=1.15):
    # cut line shadow, burnished sliver, inlay
    bg=mix(bg,shadow,stroke(d-line,1.3)*.84)
    bg=mix(bg,ink,stroke(d))
    return mix(bg,lift,stroke(d+.04)*g(d,.12,.52)*.90)
def gold(q):
    return ramp(q,(0,'2e151a'),(.15,'54271e'),(.31,'995026'),(.43,'bd722c'),(.60,'e4a547'),(.74,'ffcf70'),(.91,'ffe6a2'),(1.13,'ffffe2'))
def brasslight(u,v):
    # window lights reflected by the irregular surfaces of the castings
    x=mod(u-.25)
    f=cloud(u,v,14,5)
    x=x+.003*f
    return (.38+.12*cos(TAU*x*2+.6)+.08*cos(TAU*x*5)+.16*cos(TAU*x*9+.2)
        +.42*g(x,-.055,.035)+.31*g(x,.141,.014)+.2*g(x,-.16,.011)
        +.37*g(x,.421,.041)+.24*g(x,-.376,.014)
        -.17*g(x,-.236,.044)-.14*g(x,.228,.058)+.054*f+.062*noise(u,v,175,76))
def lacquer(u,v):
    x=mod(u-.25,.5)*1008
    y=v*224
    a=TAU*(u-.25)
    pigment=cloud(u,v,24,9)
    mottling=cloud(u,v,68,23)
    fleck=noise(u,v,759,164)
    scratch=noise(u,v,140,312)
    # reflection across the crown, dark occlusion at the socket
    light=np.interp(y,[0,5,13,26,59,87,99,110,122,137,154,173,181,192,198,224],
              [.042,.17,.32,.42,.55,.63,.66,.58,.43,.40,.335,.265,.19,.28,.09,.15])
    flute=mod(8*(u-.25))
    light+=(.115*cos(TAU*flute)-.142*g(abs(flute),.45,.09))*(1-ease((y-81)/47))
    light+=.123*cos(2*a+.85)+.081*cos(5*a+.6)+.056*sin(a-.38)-.07
    light+=.032*pigment+.022*mottling+.013*fleck+.009*scratch
    shade=ramp(light,(.02,'041919'),(.17,'06291f'),(.35,'094332'),(.52,'126044'),(.7,'23815a'),(.84,'42a575'),(1,'85c79c'))
    # dark reflected muntins under a softbox and a long curl of light
    refx=mod(x+55-21*sin((y-24)/49)+2.5*pigment+1.24*mottling,504)
    spec=(.58*g(refx,0,16)+.23*g(refx,7,28))*(.3*g(y,50,36)+g(y,99,17)+.31*g(y,121,33))
    spec+=.38*g(refx,-2,6)*g(y,94,16)+.19*g(refx,28,4)*g(y,102,19)
    spec+=.32*g(refx,-4,4)*g(y,37,34)
    spec+=.32*g(x+pigment,129,9)*(g(y,106,13)+.32*g(y,142,45))
    spec+=.094*g(y,98+4*pigment,9)+.16*g(y,192,.9)
    spec+=.27*g(abs(flute-.06),.12,.029)*g(y,51,38)*clip(cos(2*a+1))*.8
    # The smaller, sharper strokes keep the sheen from looking airbrushed
    window=refx+.39*(y-97)
    spec+=.44*g(window,-9,2.8)*g(y,93,9)
    spec+=.38*g(window,7,8)*g(y,98,1.65)
    spec+=.36*g(window,21,1.9)*g(y,100,4)
    spec+=.29*g(refx,-7,2.8)*g(y,44,33)
    spec+=.24*g(refx,2,2.1)*g(y,61,10)
    spec+=.13*g(refx,10,21)*g(y,135,29)
    spec+=.16*g(x,-152,10)*g(y,105,28)
    shade=mix(shade,'fffcc2',clip(spec))
    # warm rim and edge damage
    shade=add(shade,g(y,194,5)*11,(1,.47,-.04))
    shade=add(shade,clip((scratch+.36*mottling-.89)*5)*g(y,185,11)*49,(1,.83,.37))
    shade=add(shade,clip((fleck+.16*pigment-.985)*20)*12)
    sheen=brasslight(u,v)
    # narrow gilt ribs rise out of the engraved line at the shoulder
    xx=x+.37*pigment+.19*fleck
    yy=y+.27*mottling+.12*fleck
    xr=mod(xx,126)/63
    arch=116-83*(abs(xr)**12)
    rib=mx(mn(abs(yy-arch)/np.sqrt(1+(15.8*xr**11)**2)-.86,63-abs(63*xr)-1.45),yy-116)
    bands=mn(abs(yy-117)-.88,abs(yy-177)-1.32)
    line=mn(rib,bands)
    shade=mix(shade,'032021',stroke(line-1.58)*.77)
    shade=mix(shade,gold(.33+.52*sheen+.162*sin(yy*2.06)),stroke(line))
    shade=mix(shade,gold(.34+.47*sheen),g(yy,181,.45)*.89)
    shade=mix(shade,gold(.36+.45*sheen),g(yy,113,.51)*.82)
    # sunrise and paired cut wheat stalks
    X=abs(xx)
    Y=yy
    disc=sqrt(xx*xx+(Y-174)**2)
    element=mx(disc-14,Y-174)
    for k in range(6):
        ang=k*.26
        r1=18 if k%2 else 17.5
        r2=[48,37.5,46,36,43,34][k]
        element=mn(element,seg(X,Y,r1*sin(ang),174-r1*cos(ang),r2*sin(ang),174-r2*cos(ang),1.37 if not k%2 else .98,.13))
    # elegant curved stems with alternating leaves
    def branch(x,y):
        t=clip((x-39)/47)
        return 169-16*t+2.0*sin(pi*t)
    start=mx(abs(Y-branch(X,Y))-.73,abs(X-62.5)-23.5)
    element=mn(element,start)
    for k in range(5):
        pos=46+k*8.7
        q=branch(pos,0)
        element=mn(element,leaf(X,Y,pos,q-.45,2.9+1.1*k,-10-1.04*k,1.58+.13*k))
        element=mn(element,leaf(X,Y,pos+.4,q+1,10.1+1.0*k,4.9-.86*k,1.88))
    element=mn(element,leaf(X,Y,84,154.5,15,-12.5,2.02))
    # contrasting compass-cut lozenges around each side
    d=abs(X-252)
    ddy=abs(Y-148)
    outline=abs(d*.84+ddy*.56-11)-1.25
    element=mn(element,mn(outline,d*.87+ddy*.62-6.25))
    for j,f in [(26,4.1),(126,4.5),(112,1.45),(140,1.45)]:
        element=mn(element,abs(d-j)+ddy*.69-f)
    element=mn(element,mx(abs(d-66)-32,abs(Y-148)-.55))
    sun=gold(.64+sheen*.32+.043*mottling)
    sun=mix(sun,gold(.9-(yy-160)*.030+xx*.018+.034*pigment),stroke(disc-14))
    sun=mix(sun,'fff9da',g(disc,12,.93)*.9)
    sun=mix(sun,'fffde1',g(xx,-5,3.3)*g(yy,164,2.4))
    sun=mix(sun,'ffffda',stroke(d+ddy*.64-5))
    shade=press(shade,element,sun,line=1.07)
    # bead along the lower edge, dark seam, bright rim, glancing angled reflections
    value=np.interp(yy,[192,195,196,197,199,201,203,205,207,209,212,215,218,221,224],
                    [-.35,-.29,-.05,.28,.41,.18,.25,.47,.28,.11,-.14,-.23,.07,.31,.09])
    worn=clip((mottling+.28*fleck-.50)*4)
    value+=.24*g(yy,207,.63)*worn-.168*g(yy,211,1.24)+.080*g(yy,199,.87)
    rolled=gold(value+.76*sheen+.045*scratch)
    shade=mix(shade,'100f16',stroke(194-yy)*.87)
    shade=mix(shade,rolled,stroke(196-yy))
    return shade

def interior(u,v):
    x=mod(u-.25)
    c=cloud(u,v,22,9)
    t=np.interp(v,[0,.012,.04,.13,.35,.51,.77,.80,.855,.9,1],[.04,.20,.37,.51,.63,.75,.95,.96,.83,.65,.72])
    t=t+.035*cos(8*TAU*x)*(1-v)+.017*c+.016*sin(TAU*u+.71)
    bowl=ramp(t,(0,'6f3219'),(.15,'d27826'),(.34,'ffb745'),(.51,'ffd277'),(.72,'ffe397'),(.91,'fff4c8'),(1,'fffde2'))
    bowl=mix(bowl,'fff9b7',g(v,.031,.006)*.89)
    bowl=mix(bowl,'9f581e',g(v,.072,.005)*.56)
    bowl=mix(bowl,'fffac3',g(v,.081,.008)*.92)
    q=brasslight(u,v)
    metal=gold(.22+.54*q+.05*c+.16*sin(146*v))
    return mix(bowl,metal,ease((v-.856)*122))
def globe(u,v):
    f=cloud(u,v,9,4)*.012
    x=mod(u-.25,.5)
    t=.40+.51*ease((v-.29)*1.49)+.11*g(v,.29,.115)+f
    t+=.34*g(v,.682,.183)*g(x,0,.145)+.25*g(v,.497,.045)*g(x,-.11,.024)
    return ramp(t,(.26,'e88528'),(.40,'ffb942'),(.54,'ffde7b'),(.62,'ffef99'),(.78,'fffac5'),(.91,'ffffed'),(1.04,'ffffff'))

def scales(col,q,x,y,n=14):
    # lozenge chasing on the larger castings
    xx=x*n
    a=abs(mod(xx+y))
    b=abs(mod(xx-y))
    edge=mn(a,b)
    p=cos(TAU*xx)*sin(TAU*y)
    h=.13*p-.32*g(edge,.014,.049)+.31*g(edge,.094,.034)
    return gold(q+h)

def vertical(key,u,v):
    q=brasslight(u,v)
    patina=cloud(u,v,42,21)*.031
    if key=='crown':
        changes=[(0,-.28),(.05,.02),(.10,-.21),(.14,.16),(.175,.46),(.189,.28),(.22,-.19),(.246,-.32),
            (.28,-.04),(.321,.16),(.37,.06),(.448,.17),(.51,.09),(.63,-.03),(.66,-.145),(.69,.31),
            (.702,.06),(.72,-.25),(.752,.08),(.803,.39),(.84,.18),(.905,-.155),(.933,.145),(.954,.26),(1,-.32)]
    else:
        changes=[(0,-.25),(.074,.23),(.115,-.17),(.14,-.33),(.171,.12),(.213,.37),(.248,.1),(.281,-.22),(.3,-.1),(.42,.18),
            (.52,.08),(.575,-.13),(.615,.12),(.63,.39),(.664,-.21),(.698,.18),(.764,.4),(.836,.13),(.9,-.19),(.925,.21),(1,.03)]
    p,t=zip(*changes)
    light=np.interp(v+patina*.06,p,t)
    b=.91*q+light+patina
    col=gold(b)
    if key=='crown':
        col=mix(col,scales(col,b,u,v*10.46),stroke(mx(.324-v,v-.666),.012))
        # cast bevels
        col=mix(col,'ffefb9',g(v,.763,.007)*.48)
    else:
        rib=mod(u*12)
        lobes=.14*cos(TAU*rib)-.165*g(abs(rib),.48,.045)
        col=mix(col,gold(b+lobes),stroke(mx(.29-v,v-.6),.032))
    return col

def bar(key,u,v):
    x=u
    circ=v
    a=abs(circ-.5)
    c=cloud(u,v,9,11)
    n=noise(u,v,220,85)
    grain=cloud(u,v,21,98)
    t=a+.005*c+.002*grain
    q=np.interp(t,[0,.042,.081,.107,.16,.18,.19,.203,.23,.254,.293,.314,.35,.38,.416,.459,.5],
       [.36,.48,.28,.38,.81,.965,.94,.63,.53,.39,.23,.17,.2,.42,.62,.47,.28])
    q+=.036*c+.049*n+.023*grain+.055*sin(TAU*x*3+.31)+.045*g(t,.198,.007)
    if key=='rail':
        d=mn(u,1-u)
        q=q-.35*g(d,0,.025)+.14*g(d,.038,.004)-.16*g(d,.05,.004)
        q+=.12*g(t,.212,.006)+.11*g(x,.26,.078)-.11*g(t,.26,.041)
        return gold(q)
    if key=='drop':
        a=mod(v-.25)
        q=.08+brasslight(v,u)*.92+.11*sin(u*18+.8)
        q=q*.79+.28*g(abs(a),.113,.037)-.16*g(abs(a),.24,.05)
        curve=[(0,-.31),(.04,-.08),(.08,.37),(.11,.17),(.143,-.236),(.17,.11),(.188,-.31),(.21,-.17),(.32,0),(.78,0),(.85,-.19),(.882,.24),(.90,-.21),(.92,.28),(.96,.16),(1,-.24)]
    if key=='fin':
        curve=[(0,-.38),(.048,.044),(.087,.27),(.125,.08),(.16,-.15),(.175,.1),(.198,-.19),(.226,-.35),(.29,-.26),(.314,.24),(.35,.20),(.388,-.17),(.413,.12),(.52,.026),(.592,.09),(.706,-.03),(.752,-.22),(.778,.22),(.81,-.31),(.858,.15),(.914,-.05),(.961,.21),(1,-.16)]
    if key=='hub':
        x=mn(u,1-u)
        curve=[(0,-.3),(.037,.15),(.085,.31),(.12,.05),(.177,-.16),(.20,.19),(.247,-.29),(.28,-.23),(.33,.02),(.46,.068),(.5,.023)]
        q+=.12*g(a,.244,.074)
    p,e=zip(*curve)
    q+=np.interp(x+.001*c,p,e)
    col=gold(q)
    if key=='fin':
        col=mix(col,scales(col,q,v,u*6,8),stroke(mx(.42-u,u-.742),.008))
    if key=='hub':
        # peened rosette facing the room
        r=sqrt((u-.5)**2+((a-.25)*1.56)**2)
        p=.18*g(r,.101,.012)-.27*g(r,.14,.014)-.12*g(r,.082,.011)
        col=gold(q+p)
    return col

def cap(key,u,v):
    x=u-.5;y=v-.5
    r=sqrt(x*x+y*y)
    c=cloud(u,v,9,11)
    if key=='top':
        return gold(.31+.032*c+.19*g(r,.384,.019)-.19*g(r,.329,.016))
    if key=='chalk':
        return ramp(.65+.16*c-r*.64,'103749','255470','60a2bf','9fdada')
    base=ramp(.27+.15*c+.23*cos(r*34)-y*.33,'120f15','22181d','3d2a27','544041')
    d=mn(abs(abs(x)+abs(y)*.8-.203)-.021,abs(r-.345)-.022)
    return mix(base,gold(.63+.14*c-y*.65),stroke(d,.013))

def bake(root,aa=2):
    global rng
    rng=np.random.default_rng(517)
    atlas=np.zeros((1024,1024,3),dtype=np.float32)
    atlas[:]=C('492420')
    for k,(x,y,w,h) in rects.items():
        a=(np.arange(aa*w,dtype=np.float32)+.5)/(aa*w)
        b=(np.arange(aa*h,dtype=np.float32)+.5)/(aa*h)
        u,v=np.meshgrid(a,b)
        if k=='glass':pix=lacquer(u,v)
        elif k=='inside':pix=interior(u,v)
        elif k=='bulb':pix=globe(u,v)
        elif k in ('crown','rose'):pix=vertical(k,u,v)
        elif k in ('drop','fin','hub','rail'):pix=bar(k,u,v)
        elif k in ('top','chalk','heel'):pix=cap(k,u,v)
        elif k=='shaft':pix=shaft(u,v)
        else:pix=grip(u,v,int(k[-1]))
        pix=pix.reshape(h,aa,w,aa,3).mean((1,3))
        # extend the cut edges and wrap the single tubular seam into the gutter
        pw=6
        if k in ('bulb','crown','rose','glass','inside'):pad=np.pad(pix,((0,0),(pw,pw),(0,0)),mode='wrap')
        else:pad=np.pad(pix,((0,0),(pw,pw),(0,0)),mode='edge')
        verticalwrap=k in ('drop','fin','hub','rail','shaft') or k.startswith('grip')
        pad=np.pad(pad,((pw,pw),(0,0),(0,0)),mode='wrap' if verticalwrap else 'edge')
        atlas[y-pw:y+h+pw,x-pw:x+w+pw]=pad
    im=bpy.data.images.new('Vesper',1024,1024,alpha=False,float_buffer=False)
    im.colorspace_settings.name='sRGB'
    rgba=np.ones((1024,1024,4),dtype=np.float32)
    rgba[:,:,:3]=np.clip(atlas[::-1]/255,0,1)
    im.pixels.foreach_set(rgba.ravel())
    im.file_format='JPEG'
    im.filepath_raw=str(root/'tmp'/'vesper.jpg')
    im.save(quality=98)
    return bpy.data.images.load(im.filepath_raw,check_existing=False)

def veneer(u,v):
    # Tangential grain. Slow ripples and the grain pores follow the same bend.
    wobble=.017*sin(TAU*u*3+.2)+.01*noise(u,v,13,3)+.032*noise(u,v,5,5)
    t=v+wobble
    lines=cloud(u,t,7,32)
    pith=noise(u,t,6,87)
    medulla=noise(u,t,94,74)
    band=(u*69+.34*sin(TAU*u*8+9*v)+.41*noise(u,v,17,5)+.24*noise(u,v,63,2))
    iridescence=.4*sin(TAU*band)+.6*noise(u,v,95,4)
    f=.65*lines+.38*pith+.32*medulla-.78*clip((lines-.44)*6)+.43*iridescence
    return f,iridescence
def shaft(u,v):
    mm=1.1+u*728.9
    fine=noise(u,v,863,70)
    broad=noise(u,v,9,6)
    t=abs(v-.5)+.004*broad+.0015*fine
    grain,curl=veneer(u,v)
    q=np.interp(t,[0,.04,.082,.116,.151,.178,.196,.227,.3,.385,.422,.455,.48,.5],
               [.46,.52,.578,.644,.69,.85,.89,.72,.533,.287,.224,.308,.405,.398])
    longgrain=noise(u,v+.017*sin(3.5*pi*u)+.017*noise(u,v,4,4),8,43)
    q+=.094*grain+.024*fine+.043*curl*(.61+u*.53)+.054*broad+.027*sin(11*u)
    q+=.070*longgrain-.045-.072*g(t,.38,.062)+.043*g(t,.171,.013)
    q+=.05*g(t,.166,.009)
    q-=.27*g(mm,34,4.2)+.29*g(mm,730,6.2)
    maple=ramp(q,(0,'502315'),(.18,'8c4621'),(.37,'bb702e'),(.51,'d58c40'),(.74,'ebad5d'),(.89,'ffce82'),(1.23,'fff1c6'))
    maple=mix(maple,'ffe6a9',clip(.21*g(t,.13,.013)+.28*g(t,.18,.01)+.21*g(t,.46,.008)))
    # chalked leather pad, old ivory, seated joints
    ferrule=ramp(q+.11,(0,'7f451e'),(.26,'ab7542'),(.56,'e5bd85'),(.78,'ffebc5'),(1,'fffbea'))
    ferrule=mix(ferrule,'b9824c',g(mm,29.9,.62))
    ferrule=mix(ferrule,'66391b',g(mm,32.2,.84))
    shaft=mix(maple,ferrule,stroke(mm-34,.42))
    shaft=mix(shaft,gold(q+.13),stroke(abs(mm-35.55)-1.27))
    shaft=mix(shaft,'311a18',g(mm,37.42,.56)*.83)
    chalkdust=noise(u,v,690,99)
    chalk=ramp(.68*q+.17*fine+.21*chalkdust+.19-.26*g(mm,8.25,.94)-.14*g(mm,6.58,.75),
                '102234','1d5062','3582a2','6cbbd4','b8e3ea')
    shaft=mix(shaft,'2e1a19',stroke(mm-9.45))
    shaft=mix(shaft,chalk,stroke(mm-8))
    # broken reflections down the varnish
    return mix(shaft,'fff6d6',g(t,.183,.007)*clip(.27+.48*noise(u,v,17,8)))

def pearl(u,v,cut,grain):
    nacre=noise(u,v,103,23)+.38*noise(u,v,245,32)
    return ramp(.55+.18*nacre+.14*grain+.24*cut,(0,'bd8751'),(.26,'dab38b'),(.43,'efdab0'),(.57,'fff1ce'),(.69,'fffdee'),(1,'fffef1'))

def inlay(col,u,v,mm,cut,metal,grain):
    # Four long spliced points and ivory lozenges between brass stringers.
    # Forearm and butt sleeve share the same elements at different scales.
    x=mm
    y=mod(v-.25,.5)*88
    a=abs(y)
    # chevron with a shallow fishtail
    def point(x,start,end,height,tail):
        return mx(mx((a-height*clip((x-start)/(end-start))),start-x),
                   (x-end+tail*(1-a/height))*.46)
    d=point(x,755,894,7.7,16)
    d=mn(d,point(1000-x,5,43,5.45,11))
    d=mn(d,point(x,1316,1348,4.65,8))
    d=mn(d,point(1420-x,2,29,4.8,9))
    # large compass diamonds and little satellites
    d=mn(d,abs(x-927)*.51+a-7.06)
    d=mn(d,abs(x-1370)*.584+a-7.95)
    d=mn(d,abs(abs(x-927)-22)*.63+a-2.74)
    d=mn(d,abs(abs(x-1370)-17.9)*.8+a-2.99)
    # narrow ebony kerf, burnished wire, then pearl
    col=mix(col,'160d12',stroke(d-1.18,.88))
    col=mix(col,metal,stroke(d,.69))
    pearlcol=pearl(u,v,cut,grain)
    small=(abs(abs(x-927)-22)<6)|(abs(abs(x-1370)-17.9)<5)
    col=mix(col,'66331c',stroke(d+1.27,.4)*(~small))
    col=mix(col,pearlcol,stroke(d+1.75,.5)*(~small))
    # Pair the big inlays with much quieter brass splices on the other quarter.
    a=abs(mod(v,.5))*88
    side=mn(point(x,764,865,4.05,11),point(995-x,14,91,4.05,11))
    side=mn(side,abs(x-883)*.67+a-4.2)
    side=mn(side,abs(x-1369)*.48+a-5.3)
    col=mix(col,'160e12',stroke(side-1.1,.8)*.65)
    col=mix(col,metal,stroke(abs(side+.54)-.89,.74)*.76)
    return col

palette=[
    (['0e0b0f','241617','372120','573628','9e694d'],['290e16','56141c','93252d','b4433d','df7965']),
    (['230e15','531f12','8d3c20','b96332','da9756'],['081514','0e342b','18533b','37805b','6ba977']),
    (['1b0b15','4a102d','821640','ae3556','d77586'],['190f14','391e19','5b3224','814934','bc7953']),
    (['07141c','092e3c','115468','207d83','65b5ae'],['0c101c','191a2a','2d3248','525768','8695ac'])]
def grip(u,v,i):
    mm=730+729*u
    fine=noise(u,v,788,94)
    c=cloud(u,v,18,7)
    grain,curl=veneer(u,v)
    # broad painted bounce below, two glancing strips above
    t=abs(v-.5)+.004*c+.00074*fine
    q=np.interp(t,[0,.049,.092,.129,.161,.207,.237,.283,.329,.386,.413,.448,.481,.5],
        [.29,.34,.425,.53,.65,.57,.46,.355,.271,.096,.053,.24,.395,.33])
    f=.105*grain+.043*c+.028*fine+.045*curl
    q+=.022*sin(u*7*pi+.4)
    # amber veneer
    col=ramp(q+f-.046,*palette[i][0])
    spec=.47*g(t,.153,.022)+.27*g(t,.167,.008)+.16*g(t,.092,.009)
    spec+=.152*g(t,.443,.019)+.234*g(t,.215,.013)
    spec=spec*clip(.86+.27*noise(u,v,8,6)+.04*fine)+.19*g(t,.143,.008)
    spec*=1-.73*g(mm,751,12)-.8*g(mm,1000,17)-.76*g(mm,1423,12)
    col=mix(col,['f6dfce','ffd59b','ffcec2','d0fff0'][i],spec)
    # polished banding
    light=np.interp(t,[0,.057,.121,.166,.2,.233,.271,.329,.377,.402,.445,.5],
         [.33,.44,.71,1.04,.83,.63,.51,.23,.13,.22,.736,.53])+.064*c+.056*fine
    def metal(l):
        if i in (0,3):
            return ramp(l,(0,'322129'),(.21,'784735'),(.45,'c18b57'),(.6,'d6b074'),(.78,'ffdfa0'),(1.12,'ffffee'))
        return gold(l)
    col=inlay(col,u,v,mm,(t<.25)*1.-.42,metal(light+.106),grain)
    # diamond-embossed, hand-stitched leather grip
    y=v+.0022*c
    ax=(mm-1008)/14.45
    ay=y*7
    a,b=mod(ax+ay),mod(ax-ay)
    even=sin(pi*(a+.5))*sin(pi*(b+.5))
    mark=mn(abs(a),abs(b))
    depth=-.245*g(mark,.003,.065)+.16*g(mark,.115,.043)
    depth+=.068*sin(TAU*a)-.08*sin(TAU*b)-.1*even
    pits=.105*noise(u,v,418,56)+.067*noise(u,v,283,35)+.082*fine
    wear=.065*c+.12*g(mm,1250,65)*g(t,.181,.09)
    base=.048+.84*q+depth+pits+wear
    base-=.22*g(mm,1012,8)-.108*g(t,.119,.041)+.19*g(mm,1298,9)
    leather=ramp(base,*palette[i][1])
    # Irregular catches on the high spots in the embossing. Wear stays
    # strongest beneath the fingers, away from the bound edges.
    crests=clip((.5+.5*cos(TAU*(mark-.138)))*1.25-.26)
    rub=clip(c*.92+.26*grain+.36*fine+.28)
    burnish=(.18+.82*g(mm,1224,92))*(.67*g(t,.208,.09)+.29*g(t,.329,.051))
    leather=mix(leather,'ffe7be',.32*burnish*rub*crests)
    # Hairline creases interrupt the even pattern, with a sliver of light
    # alongside a nipped ridge. Repeat along the longitudinal UV seam.
    for j,(cx,cy,k) in enumerate([(1037,.345,1),(1092,.197,-1),(1132,.777,1),
                                 (1186,.827,1),(1212,.317,-1),(1256,.225,1),(1277,.662,-1)]):
        sx=mm-cx-3*i
        sy=mod(y-cy-.012*i)*86
        contour=sy-k*sx*.59-.015*sx*sx+.44*fine
        fade=g(sx,0,6+j%4)
        leather=mix(leather,'260e16',.51*g(contour,0,.66)*fade)
        leather=mix(leather,'ffce9f',.33*g(contour,1.12,.52)*fade)
    # darkened creases and tiny interrupted stitches on turned edges
    rim=mn(mm-1012,1297-mm)
    leather=mix(leather,'160f16',.5*g(rim,4,1.05)+.5*g(rim,8.7,1))
    seam=stroke(abs(mod(v*20))-.256,.14)*g(rim,6.4,.84)
    leather=mix(leather,'ffc989',seam*.64)
    col=mix(col,leather,stroke(abs(mm-1154.5)-143))
    # rubber bumper
    value=.125+.63*q+.058*fine+.041*c
    value+=.10*g(mm,1449,1.5)-.154*g(mm,1437,1.28)-.16*g(mm,1455,3)
    rubber=ramp(value,'0c0910','20191d','352a2b','544440','8d7361')
    col=mix(col,rubber,stroke(1431-mm))
    # turned joint, wrap lock collars and butt plate
    for left,right in [(730,750),(997.6,1012),(1297,1312),(1419,1432)]:
        k=(mm-left)/(right-left)
        d=mx(mm-right,left-mm)
        col=mix(col,'180f14',.82*g(d,0,2.42))
        qx=np.interp(k,[0,.06,.12,.22,.295,.337,.469,.51,.596,.79,.867,.948,1],
          [-.33,.225,.11,-.08,-.145,-.61,-.67,-.17,.169,.035,-.02,.24,-.32])
        wear=clip(.74*c+.24*fine+.46*grain)
        edge=wear*(g(k,.199,.14)+g(k,.807,.126))
        band=metal(light+qx+edge*.28)
        band=mix(band,'210f13',stroke(abs(k-.403)-.065,.045))
        col=mix(col,band,stroke(d,.64))
    return col
