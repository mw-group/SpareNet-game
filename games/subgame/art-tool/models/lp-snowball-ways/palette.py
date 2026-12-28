"""One UV chart for the whole pass. Coordinates in texels from the lower left.
The brush functions work in sRGB. The final bake is stored by Blender."""
import numpy as np
from numpy import sin,cos,pi,exp,sqrt,abs,minimum as mn, maximum as mx
N=1024
chart=dict(land=(0,0,640,448),powder=(640,0,816,704),fire=(816,0,1024,352),
           green=(0,448,216,656),red=(216,448,432,656),foot=(432,448,640,550),brim=(432,550,640,656),
           snow=(0,656,432,784),rock=(432,656,640,784),
           stem=(0,784,192,1024),beam=(192,784,472,884),drift=(192,884,472,1024),
           mound=(472,784,640,904),gold=(472,904,556,1024),blue=(556,904,640,1024),
           amber=(640,704,816,885),shade=(640,885,816,1024),
           tile0=(816,352,1024,576),tile1=(816,576,1024,800),tile2=(816,800,1024,1024))
P=7
def uv(k,u,v):
    a,b,c,d=chart[k]
    return ((a+P+(c-a-2*P)*u)/N,(b+P+(d-b-2*P)*v)/N)
def sat(x):return np.clip(x,0.,1.)
def sm(x):
    a=sat(x)
    return a*a*(3-2*a)
def ramp(x,a,b):return sm((x-a)/(b-a))
def g(d,w):return exp(-(d/w)**2)
def col(c):
    if isinstance(c,str):return np.frombuffer(bytes.fromhex(c),np.uint8).astype(float)
    return np.asarray(c,dtype=float)
def mix(a,b,t):
    t=np.asarray(t)[...,None]
    return col(a)*(1-t)+col(b)*t
def add(a,c,t):return a+col(c)*np.asarray(t)[...,None]
def grad(x,*pairs):
    a=col(pairs[0][1])
    for (x0,_),(x1,c) in zip(pairs,pairs[1:]):
        a=mix(a,c,sat((x-x0)/(x1-x0)))
    return a
def box(x,y,rx,ry,r=0):
    i,j=abs(x)-rx+r,abs(y)-ry+r
    return np.hypot(mx(i,0),mx(j,0))+mn(mx(i,j),0)-r
def line(x,y,a,b):
    i,j=b[0]-a[0],b[1]-a[1]
    t=sat(((x-a[0])*i+(y-a[1])*j)/(i*i+j*j))
    return np.hypot(x-a[0]-t*i,y-a[1]-t*j)
def stroke(x,y,p):return np.minimum.reduce([line(x,y,a,b) for a,b in zip(p,p[1:])])
def poly(x,y,pts):
    d=stroke(x,y,pts+[pts[0]])
    inside=np.zeros_like(d,bool)
    for (a,b),(c,e) in zip(pts,pts[1:]+pts[:1]):
        inside^=((y<b)!=(y<e))&(x<a+(y-b)*(c-a)/(e-b+1e-30))
    return np.where(inside,-d,d)
def star(x,y,w,h):return (abs(x/w)**.67+abs(y/h)**.67)**1.49-1
def noise(x,y,seed=0,wrap=0):
    i,j=np.floor(x).astype(int),np.floor(y).astype(int)
    a,b=sm(x-i),sm(y-j)
    def ha(i,j):
        if wrap:j=j%wrap
        return (np.sin(i*61.618+j*73.529+seed*32.163)*43758.5453%1)-.5
    return (ha(i,j)*(1-a)+ha(i+1,j)*a)*(1-b)+(ha(i,j+1)*(1-a)+ha(i+1,j+1)*a)*b
def marks(x,y,s=1):
    a=(x+y*.65)*s
    b=(y-x*.65)*s
    return noise(a*22,b*8,33)*.55+noise(a*49,b*14,9)*.45+noise(b*79,a*37,50)*.42+noise(x*131,y*121,91)*.32+noise(b*7,a*5,22)*.4
def snowpaint(u,v,k):
    x=u*(4 if k=='snow' else 2.4 if k=='drift' else 2)
    grain=marks(x,v,1.3)
    lo=.29 if k=='snow' else .27
    v2=v+(.12*sin(x*6.28+1)+.036*sin(x*17+2)+.03*sin(x*11))*(.35+.65*g(v-.4,.15))*sin(pi*v)+.044*grain
    a=grad(v2,(0,'424476'),(.13,'6974a6'),(.22,'9aa9d4'),(lo,'b7c9ee'),(.47,'dae5fc'),(.63,'f2f5ff'),(.835,'fffbef'),(1,'fffdf8'))
    a=add(a,(16,13,4),(.54*sin(9*x-3*v)+.25*sin(x*22+v*5)+grain)*g(v-.44,.32))
    a=add(a,(17,18,15),grain)
    a=add(a,(19,15,10),g(v2-.37,.043)*(.6+.4*cos(17*x)))
    for i in range(22):
        dx=(u-(i*.381+.13))%1-.5
        dy=v-(.4+.49*((i*.6157)%1))
        a=add(a,(37,34,29),g(dx,.006)*g(dy,.016))
    if k=='mound':
        a=mix(a,'676da0',ramp(v,.77,1)*.86)
    if k=='drift':
        a=add(a,(20,22,25),g(v-.86,.12))
    return mix(a,"fffdf5",.80*ramp(v,.79,.981)) if k=="snow" else a
def brass(x,y=0):
    t=(.24+.25*cos(6.283*(x-.32))+.47*g((x-.33+.5)%1-.5,.125)+.4*g((x-.93+.5)%1-.5,.075)+.12*sin(27*x+2*y)+.12*marks(x,y))
    return grad(t,(-.14,'833b1c'),(.18,'b26023'),(.43,'f2a837'),(.78,'ffda6d'),(1,'fff7be'))
def iron(u,v):
    t=.34+.32*cos((u-.38)*2*pi)+.21*cos(u*4*pi+1.2)+.26*g(u-.24,.064)+.13*marks(u,v)
    return grad(t,(-.2,'14152d'),(.25,'252a47'),(.64,'394470'),(1,'616e9b'))
def stud(a,x,y,r):
    d=np.hypot(x,y)
    a=mix(a,'161222',.73*ramp(d,r*1.54,r))
    z=(y*.55-x*.36)/r+g(np.hypot(x+r*.25,y-r*.4),r*.32)
    b=grad(z,(-.6,'8c421b'),(-.2,'d98020'),(.09,'ffcb4f'),(.65,'fff2a1'),(1.1,'ffffef'))
    return mix(a,b,ramp(d,r+.005,r-.004))
def glass(u,v,k):
    # Last tenth of a sector wraps the raised enamel rib on its corner
    x=u/.9
    X=x-.5
    z=v
    q=marks(x,v)
    t=.37+.22*cos(X*4.9)+.20*g(v-.26,.23)-.46*g(v-1.02,.245)-.29*g(v,.087)-.14*abs(X)**.7
    t+=.20*g(X+.19,.13)*g(v-.28,.26)+.054*q+.043*noise(x*25,v*3,71)
    if k=='green':
        a=grad(t,(-.22,'072339'),(.07,'104444'),(.34,'188454'),(.51,'2cb961'),(.73,'65e782'),(.90,'99ffab'),(1,'dcffb4'))
        p=[(.522,.87),(.718,.87),(.533,.59),(.717,.59),(.453,.340),(.354,.352),(.494,.491),(.264,.491)]
        d=mn(poly(x,z,p),poly(x,z,[(.405,.298),(.538,.298),(.313,.082)]))
        for i,j,r in [(.26,.695,.056),(.225,.30,.061),(.741,.385,.053),(.693,.25,.024)]:
            d=mn(d,r*star(x-i,v-j,r,r*1.58))
    else:
        a=grad(t,(-.18,'440f2d'),(.14,'8c142d'),(.4,'d9263d'),(.61,'f6423c'),(.8,'ff6743'),(1,'ffb64e'))
        d=box(X,v-.514,.35,.096,.019)
    a=add(a,(37,34,12),g(mx(0,d),.047))
    a=mix(a,'fffbd6' if k=='green' else 'ffedc7',ramp(d,.004,-.003))
    if k=='green':
        for p in [[(.6,.88),(.562,.798),(.589,.767),(.498,.71)],[(.294,.473),(.416,.551),(.37,.627)],[(.635,.49),(.55,.552),(.56,.601)]]:
            a=mix(a,'d49640',g(stroke(x,v,p),.0038)*ramp(d,.003,0)*.68)
    for i,j,rx,ry,h in [(.165,.748,.037,.077,1),(.206,.854,.015,.022,1),(.83,.219,.044,.031,.78),(.818,.79,.018,.045,.5),(.2,.132,.053,.021,.5)]:
        b=np.hypot((x-i-.17*(v-j))/rx,(v-j)/ry)
        a=add(a,(61,60,53),h*g(b,1.9))
        a=mix(a,'fffde5',h*ramp(b,1.14,.53))
    a=add(a,(45,41,44),g(abs(X)-.397,.018)*g(v-.51,.35))
    a=add(a,(51,37,27),g(v-.085,.013)*g(X,.39))
    a=mix(a,'13162a',.8*ramp(abs(X),.435,.507))
    rib=(u-.9)/.1
    metal=iron(rib,v)
    metal=mix(metal,brass(rib,v),ramp(abs(rib-.5),.335,.44))
    metal=add(metal,(22,20,18),g(v-.7,.23))
    return mix(a,metal,ramp(u,.895,.905))
def fittings(u,v,k):
    a=iron(u,v)
    q=marks(u,v)
    x=(u+.25)% .5-.25
    if k=='foot':
        a=add(a,(26,26,21),g(v-.37,.2))
        a=mix(a,'100e23',.62*g(v-.69,.11))
        d=mn(abs(x)-.023-.016*g(v-.14,.10),abs(v-.133)-.061)
        d=mn(d,abs(v-.66)-.047)
        a=mix(a,brass(u,v),ramp(d,.01,-.006))
        a=add(a,(82,69,46),g(d,.007))
        a=add(a,(50,47,53),g(v-.89,.018))
        a=mix(a,'24172a',ramp(v,.95,.986)*.68)
        a=stud(a,x,(v-.813)*.46,.048)
        return mix(a,'17182f',ramp(v,.08,0))
    a=mix(a,'12152e',.8*g(v,.065))
    a=add(a,(99,94,85),g(v-.12,.029))
    t=.62+.27*sin(u*6)+.18*q+.10*sin(u*22)-.43*v
    red=grad(t,(0,'681328'),(.3,'ab1e33'),(.57,'d93a36'),(.98,'ff8761'))
    a=mix(a,red,ramp(v,.32,.39))
    d=mn(abs(v-.309)-.062,abs(v-.39-.34*mx(0,1-abs(x)*6.4))-.034)
    a=mix(a,'5a241a',ramp(d,.064,.012)*.8)
    a=mix(a,brass(u,v),ramp(d,.023,.003))
    a=add(a,(75,69,62),g(d,.012))
    a=stud(a,(u-.50),.55*(v-.437),.045)
    return mix(a,'301533',.79*ramp(v,.68,1))

def bake(path):
    import bpy,os
    arr=np.ones((N,N,4),np.float32)
    for k,(a,b,c,d) in chart.items():
        v,u=np.mgrid[b:d,a:c]
        u=sat((u+.5-a-P)/(c-a-2*P))
        v=sat((v+.5-b-P)/(d-b-2*P))
        if k in ('foot','brim'): m=fittings(u,v,k)
        elif k in ('green','red'): m=glass(u,v,k)
        elif k in ('snow','drift','mound'): m=snowpaint(u,v,k)
        else:m=paint_other(u,v,k)
        arr[b:d,a:c,:3]=sat(m/255)
    im=bpy.data.images.new('Firn',width=N,height=N,alpha=False)
    im.pixels.foreach_set(arr.ravel())
    im.update()
    sc=bpy.context.scene
    sc.render.image_settings.file_format='JPEG'
    sc.render.image_settings.quality=98
    sc.render.image_settings.color_mode='RGB'
    im.save_render(os.path.abspath(path),scene=sc)
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'

def timber(u,v,k):
    beam=k=='beam'
    # The cut runs along the long axis, bending around individual knots.
    x,y=(v,u) if beam else (u,v)
    x0=x
    x=x+.027*sin(11*y+x*3)+.012*sin(23*y+17*x)+.026*noise(x*7,y*9,38)
    knots=0
    for a,b in ([(.56,.72),(.35,.174)] if beam else [(.342,.49),(.18,.736),(.701,.532),(.78,.319)]):
        i=x0-a
        j=(y-b)*1.55
        d=np.sqrt(i*i+j*j)
        x+=i*1.7*g(d,.098)
        knots+=g(d,.022)+.88*g(d-.04,.006)+.46*g(d-.055,.005)
    grain=noise(x*21,y*6,11)+.42*noise(x*76,y*12,59)+.3*noise(x*151,y*24,7)
    streak=sin(x*118+sin(x*73-y*5))
    f=.60+.25*grain+.058*streak-.18*sat(streak*4-2.8)*(.66+.34*sin(y*15+x*37))-.42*knots+.054*marks(x,y)
    if beam:
        f+=.14*sin(3*v)-.54*g(v-.94,.24)-.38*g(v,.14)-.39*g(u-.5,.144)
    else:
        e=abs(u% .5-.25)
        f+=.109*cos((u-.18)*4*pi)-.24*g(e-.246,.057)-.24*sat((u-.45)*8)+.13*g(e-.17,.023)-.17*g(v-.278,.074)-.34*ramp(v,.74,.91)
    a=grad(f,(-.1,'351a29'),(.17,'703329'),(.37,'a1502b'),(.595,'c87333'),(.79,'eda953'),(1,'ffde8d'))
    if beam:
        a=add(a,(62,51,34),g(v-.146,.024))
        d=mn(abs(abs(u-.5)-.403)-.031,mx(abs(u-.5)-.085,.40-v))
        a=mix(a,'331b25',.84*ramp(d,.019,.003))
        a=mix(a,brass(u*3,v),ramp(d,.006,-.003))
        a=add(a,(62,61,47),g(d+.006,.005))
        a=stud(a,abs(u-.5)-.403,(v-.431)*.167,.018)
        dx=abs(u-.5)
        a=mix(a,'202545',ramp(dx,.109,.084))
        d=abs((u-.5)*.92)+abs(v-.49)*.17
        a=mix(a,brass(u*5,v),ramp(d,.06,.051))
        a=mix(a,'fff4ab',ramp(d,.023,.013))
    else:
        e=abs(u%.5-.194)
        ft=iron((u*2)%1,v)
        ft=add(ft,(47,39,30),g(e-.164,.02)*g(v-.115,.079)+.7*g(v-.251,.012))
        d=mn(abs(v-.163)-.014,abs(v-.267)-.009)
        d=mn(d,mx(e-.018,v-.16))
        ft=mix(ft,brass(u*3,v),ramp(d,.01,0))
        ft=stud(ft,e,(v-.218)*2.51,.055)
        ft=mix(ft,'21203f',.6*ramp(v,.091,0))
        a=mix(ft,a,ramp(v,.27,.281))
        d=mx(e-.09,.853+.086*(e/.09)-v)
        a=mix(a,'45192a',ramp(d,.023,.009)*.86)
        a=mix(a,iron(u*2%1,v),ramp(d,.013,.002))
        a=mix(a,brass(u*4,v),ramp(abs(d),.009,.002))
        a=stud(a,e,(v-.936)*.52,.024)
    return a
def flake(x,y):
    d=9
    for i in range(6):
        a=i*pi/3
        h=x*cos(a)+y*sin(a)
        l=abs(y*cos(a)-x*sin(a))
        d=mn(d,mn(line(h,l,(0,0),(.92,0)),line(h,l,(.47,0),(.74,.25))))
    return d
def postlight(u,v,k):
    q=marks(u,v)
    if k=='shade':
        a=grad(.42+.28*sin(5*u-.24)+.15*cos(13*u)+.24*v+.14*q,(0,'611329'),(.28,'a1162a'),(.62,'e33335'),(.86,'ff6041'),(1.12,'ff9977'))
        a=mix(a,'51132b',.78*g(v-.10,.10)+.68*ramp(v,.75,.89))
        d=flake((u-.5)*6.59,(v-.49)*4.82)
        d=mn((d-.069)*.18,abs(v-.21-.070*mx(1-abs(u-.5)*6,0))-.021)
        d=mn(d,abs(v-.789)-.03)
        a=mix(a,'7f1423',.85*ramp(d,.041,.007))
        a=mix(a,brass(u,v),ramp(d,.009,-.006))
        a=add(a,(83,77,54),g(d,.006))
        a=mix(a,iron(u,v),ramp(v,.816,.85))
        return mix(a,brass(u,v),ramp(v,.921,.938))
    t=.66+.29*g(v-.52,.223)+.15*cos((u-.41)*4.7)-.53*g(v-.942,.125)-.34*g(v-.25,.092)+.06*q
    a=grad(t,(.13,'ac3b20'),(.42,'ee7928'),(.62,'ffb52c'),(.86,'ffe361'),(1,'fff7ad'),(1.15,'ffffec'))
    a=add(a,(58,57,51),g(u-.237,.066)*g(v-.647,.134))
    rim=abs(u-.5)
    a=mix(a,'9b4623',.84*ramp(rim,.371,.45))
    a=mix(a,brass(v*.65,u),ramp(rim,.413,.457))
    a=mix(a,'722524',ramp(v,.26,.222))
    foot=brass(u,v)
    foot=mix(foot,'762023',.78*g(v-.07,.041))
    foot=add(foot,(85,86,74),g(v-.192,.016))
    return mix(a,foot,ramp(v,.23,.208))
def paint_other(u,v,k):
    if k in ('stem','beam'):return timber(u,v,k)
    if k in ('shade','amber'):return postlight(u,v,k)
    return trackpaint(u,v,k)
def powfield(x,y):
    # Smooth union of snow lobes, staggered into windrows
    X=x+.13*sin(y*2+.3)+.11*sin(2.16*x+y*1.1)
    Y=y+.45*sin(x*1.42+1.26)+.13*sin(x*4.3+1.2*y)+.14*x
    t=.35+.14*cos(3.72*X+.2*Y)+.104*cos(3.18*Y-.52*X)+.08*sin(2.78*Y+2.5*X)+.054*sin(Y*1.56-X*3.55)+.038*cos(5.2*Y-2.8*X)
    s=.316+.197*np.tanh(4*(t-.3))+.027*cos(x*1.85+y*3)
    return -.06+(s+.06)*ramp(2.85-abs(x),0,.73)**.70*ramp(12.5-abs(y),0,1.23)**.75
def flecks(a,x,y,seed,n,scale=1,white=False):
    # Spindrift, short crescent brush marks and four point glints
    rng=np.random.default_rng(seed)
    h,w=x.shape
    b=np.zeros_like(x)
    c=b.copy()
    for i in range(n):
        l=rng.integers(3,w-3)
        t=rng.integers(6,h-6)
        sl=np.s_[max(t-14,0):t+15,max(0,l-14):l+15]
        dx=x[sl]-x[t,l];dy=y[sl]-y[t,l]
        r=scale*rng.uniform(.025,.114)
        if i%9:
            p=dx+dy*.29
            b[sl]+=rng.uniform(.25,1)*g(p,r*.55)*g(dy,r*1.3)
            c[sl]+=g(p-.01,r*.53)*g(dy+.055*scale,r*1.4)
        else:
            d=star(dx,dy,.166*scale,.32*scale)
            b[sl]+=1.16*ramp(d,.37,-.34)
            c[sl]+=g(d,.66)
    a=add(a,(-24,-19,-12),c)
    return mix(a,'fffffb',sat(b)*(.76 if white else .88))
def powderpaint(u,v):
    x=(u-.5)*5.7
    y=(v-.5)*25
    z=powfield(x,y)
    dy,dx=np.gradient(z,25/y.shape[0],5.7/x.shape[1])
    q=marks(x*.204,y*.204)
    t=.945*z+.177-.27*dx+.467*dy+.053*q+.03*sin(y*4+x*2)
    a=grad(t,(-.19,'7389c4'),(.12,'a3bdec'),(.262,'bdd7fb'),(.403,'d6e6ff'),(.56,'edf3ff'),(.76,'fffdfb'),(.99,'fffdf1'))
    a=add(a,(16,13,11),q)
    d=.19+noise(x*1.5,y*1.76,33)*.14-z
    a=add(a,(30,24,14),g(d,.023)*g(dy-.35,.2))
    a=add(a,(-19,-19,-14),g(d-.045,.036)*g(dy-.35,.24))
    a=mix(a,"789acf",ramp(z,.116,-.055)*.56)
    return flecks(a,x,y,369,182,.80,True)
def sparkle(u,v,k):
    x=u-.5
    y=v-.5
    t=.34+.2*cos(4*np.arctan2(x,y)+.36)+.40*g(np.hypot(x,y),.22)+.20*(y-x)
    if k=='gold':a=grad(t,(0,'993a13'),(.22,'f58b17'),(.46,'ffc32e'),(.78,'fff885'),(1,'fffdec'))
    else:a=grad(t,(0,'2537b0'),(.22,'2968de'),(.46,'449cff'),(.78,'76e3ff'),(1,'f0ffff'))
    return add(a,(86,88,88),g(np.hypot(x,y),.125))

def trackpaint(u,v,k):
    if k=='powder':return powderpaint(u,v)
    if k in ('blue','gold'):return sparkle(u,v,k)
    return roadpaint(u,v,k)

def lane_x(u):
    q=(u-.5)*2
    return np.sign(q)*np.where(abs(q)<.661,abs(q)*10.6/.661,10.6+(abs(q)-.661)*20.4/.339)
def lane_u(x):
    return .5+np.sign(x)*.5*(abs(x)*.661/10.6 if abs(x)<10.6 else .661+(abs(x)-10.6)*.339/20.4)
def bank_phase(x,y):
    side=np.sign(x)
    a=y*pi/12
    return (.21*sin(a*2+side*.8)+.14*sin(4*a-side*1.4)+.12*cos(7*a+side*2.4))*(1-.96*g(abs(y)-12,.86))
def landpaint(u,v):
    x=lane_x(u)
    y=(v-.5)*24
    mask=ramp(abs(y),12,10.48)
    s=np.sign(x)
    rad=abs(x)
    a=y*pi/12
    dx=x+.27*sin(1.62*x+a*2)+.85*sin(.55*x+a*1)+.57*cos(3*a-x*.4)
    q=(noise(dx*.58,v*9,1,9)+.53*noise(x*1.3,v*22,4,22)+.31*noise(x*2.5,v*46,3,46))
    fine=marks(dx*.087,y*.087)
    # Compact ice, swept veils and small wind-polished facets.
    w=sin(.81*x+1.46*sin(a*2)+a*3+.4*q)
    l=sin(a*6+1.8*dx+.81*sin(5*a+x)+q*.45)
    t=.47+.12*w+.095*l+.22*q+.05*fine
    lane=grad(t,(-.22,'567ccc'),(.102,'76a2e4'),(.37,'8ab7f2'),(.72,'a4d3fd'),(1.12,'d4efff'))
    lane=add(lane,(24,19,11),g(l-.96,.157)*g(w-.15,.81)*sat(q+.48))
    # Irregular, paired runner impressions fade in and out.
    for idx,(base,freq) in enumerate([(-3.87,1),(-1.,2),(2.82,1)]):
        m=base+.41*sin(a*freq+idx*8)+.28*cos(a*2+.4*idx)
        for off in [-.441,.441]:
            d=x-m-off
            r=mask*sat(.38+.27*sin(a*2+idx)+.3*cos(a*5+idx)+.50*q)
            lane=add(lane,(-44,-41,-36),g(d,.049)*r)
            lane=add(lane,(70,59,50),g(d+.073,.048)*r)
    # Readable white crests and cobalt contact shadows on both shoulders.
    b=rad-8.17-bank_phase(x,y)
    d=b+.12*sin(11*a+s*2.8)+.058*sin(21*a+dx)+.04*fine
    edge=-1.33+.30*sin(4*a+s*.61)+.19*sin(9*a-3*s+1.6*b)+.11*cos(a*13+s*.52)+.083*q
    inner=d-edge
    t=.37+.3*q+.20*w+.13*l+.06*fine+.23*g(b-2.6,2.6)
    field=grad(t,(-.24,'5b7dcc'),(.08,'749cdf'),(.46,'8eb8ef'),(.78,'a9d2fc'),(1.23,'e1f5ff'))
    field=add(field,(28,32,25),g(w-.87,.21)*ramp(q,-.44,.51))
    field=add(field,(20,26,18),g(sin(x*.72+y*1.31+q)-.96,.27)*sat(w)*mask)
    field=mix(field,"89b1ec",.365)
    c=mix(lane,field,ramp(b,-1.4,.6))
    c=add(c,(-57,-54,-29),g(inner+.16,.52))
    c=add(c,(-26,-26,-14),g(inner+.035,.117))
    c=add(c,(62,51,37),g(inner+.35,.053)*sat(q+.4)*mask)
    t=.48+.27*g(d-.02,.81)+.124*q+.076*sin(6*a+dx*1.4)+.09*sin(a*11-2*s+d*3)+.21*s*g(d+.33,.55)
    t-=.16*g(inner-.08,.24)+.15*g(d-1.17,.5)
    bank=grad(t,(.085,'6384c5'),(.288,'8faade'),(.46,'bbcffa'),(.66,'dceaff'),(.866,'f7faff'),(1,'fffcf3'))
    bank=add(bank,(36,31,20),g(inner-.14,.092))
    bank=add(bank,(22,18,12),g(d-.38*sin(a*8+s),.167))
    bank=add(bank,(23,18,13),fine)
    c=mix(c,bank,ramp(inner,-.046,.118)*ramp(b+.18*q,2.56,.73))
    c=add(c,(38,32,18),g(d+.78+.42*sin(7*a+s*1.14),.097)*sat(.59+q)*mask)
    c=add(c,(10,9,7),fine)
    c=mix(c,flecks(c,x,y,863,465,1.06),ramp(rad,13,9)*.83+.16)
    # Both verge and lane have the same painted light at their stitching edges.
    blend=(c[9:10]+c[-10:-9])*.5
    return mix(blend,c,ramp(abs(y),11.9,11.43))

def rockpaint(u,v):
    q=marks(u*2,v)
    x=u+.042*sin(u*twopi*3+v*2.2)+.024*noise(u*7,v*3,67)
    t=.36+.21*sin(19*x)+.17*cos(7*x)+.19*noise(19*x,5*v,66)+.12*q
    t+=.12*(np.floor(u*10)%2)-.32*g(v-.2,.149)-.29*g(v-.565,.076)
    d=abs((x*8+.1*sin(x*34))%1-.5)
    t+=.13*g(d-.15,.073)
    a=grad(t,(-.17,'221f3d'),(.13,'41416a'),(.46,'676790'),(.68,'858eb0'),(.87,'abb3d2'),(1.21,'d8def0'))
    a=add(a,(46,39,30),g(v-.43-.051*sin(17*x+v),.021)*sat(.66+q))
    a=mix(a,'91baf0',ramp(v,.163,.008))
    return mix(a,snowpaint(u,sat((v-.483)*1.94),'rock'),ramp(v,.51,.56))
twopi=pi*2
def roadpaint(u,v,k):
    if k=='land':return landpaint(u,v)
    if k=='rock':return rockpaint(u,v)
    return coalpaint(u,v,k)

def coalpaint(u,v,k):
    if k=='fire':
        y=v*4
        a=.58+.42*noise(u*7,y*6,483)+.28*noise(u*17,y*15,92)+.19*sin(41*u+16*y)+.2*marks(u,y)
        a-=.45*ramp(abs(u-.5),.387,.505)+.32*ramp(v,.049,0)
        c=grad(a,(0,'b13527'),(.32,'fa5a20'),(.61,'ff9d25'),(.8,'ffcc40'),(1,'fff292'))
        c=add(c,(47,85,42),ramp(noise(u*83,y*48,631),.32,.48))
        c=mix(c,'7f2d37',ramp(mn(v,1-v),.021,.003)*.59)
        c=mix(c,'9f3a2a',ramp(abs(u-.5),.449,.5)*.46)
        return c
    l=int(k[-1])
    x=(u-.5)*2
    y=(v-.5)*2
    q=marks(u,v,1.38)
    n=noise(x*3,y*3,2+l)+.43*noise(x*8,y*8,311+l)
    angle=np.arctan2(y,x)
    r=np.sqrt(x*x+y*y)+.06*n+.025*q
    d=abs((angle*6/pi+.5)%1-.5)
    t=.52+.16*y-.09*x+.185*n+.113*q+.06*sin(x*7+y*10+n*3)
    t+=.24*g(r-.66,.081)-.19*g(r-.88,.072)
    a=grad(t,(-.16,'3f2032'),(.08,'602938'),(.36,['763d43','5f333f','713f4b'][l]),(.58,['a65c48','844445','8b5257'][l]),(.83,'bf7057'),(1.17,'ffac72'))
    a=add(a,(-65,-50,-35),g(d,.065)*g(r-.81,.11)*sat(sin(angle*16)))
    a=add(a,(64,37,25),g(d-.13,.052)*g(r-.78,.102)*sat(sin(angle*16)))
    # Broken warm rim and cool, split slate planes
    f=noise(x*5.3,y*4.1,66+l)+.28*noise(x*17,y*14,27+l)
    split=x*.27+y*.41+f*.16+.04*sin(x*8+l)
    a=add(a,(17,22,26),(.5-ramp(split,-.06,-.012))*1.52+.4*q)
    a=add(a,(24,19,18),g(split+.055,.018)*sat(1-r))
    a=add(a,(33,32,36),sat(.57+f)*ramp(f,.134,.28)*ramp(r,.84,.36))
    a=add(a,(-39,-31,-26),ramp(f,-.25,-.32))
    a=add(a,(59,44,36),g(r-.684,.022)*ramp(n,-.17,.13))
    a=add(a,(-29,-23,-21),g(r-.84,.098))
    a=mix(a,'8a2633',.47*ramp(r,.676,.87))
    a=mix(a,'ff5930',ramp(r,.77,.981)*.96)
    a=add(a,(57,75,53),g(r-1.019,.113))
    paths=[[[(-1,.36),(-.65,.35),(-.39,.23),(-.25,.09),(-.01,-.019)],[(-.4,.23),(-.46,.11),(-.42,.015)],[(.82,-.6),(.64,-.42),(.43,-.43),(.39,-.34)]],
    [[(-.19,-1),(-.17,-.77),(-.24,-.63),(-.17,-.47),(-.21,-.29)],[(.89,.48),(.732,.306),(.65,.33),(.526,.24)]],
    [[(.31,.99),(.257,.75),(.151,.63),(.17,.46),(.06,.37)],[(-1,-.24),(-.63,-.1),(-.58,-.177),(-.307,-.16)]]]
    for path in paths[l]:
        dd=stroke(x,y,path)
        w=.018+.022*g(r-.82,.12)
        a=add(a,(83,62,51),g(stroke(x,y+.023,path),w*.65))
        a=mix(a,'4e2235',ramp(dd,w+.007,w-.006)*ramp(r,1,.859))
        a=mix(a,'ff6317',ramp(dd,w+.002,w*.41)*ramp(r,.28,.76))
        a=mix(a,'ffd358',ramp(dd,w*.45,0)*ramp(r,.535,.778))
    chips=noise(x*32,y*35,634+l)
    return add(a,(49,38,34),ramp(chips,.32,.49))
