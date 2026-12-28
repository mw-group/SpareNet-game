"""Analytic colour bake. Distances are evaluated across UV cuts on the original
surfaces, including paint, occlusion, little reflections and worn-through edges."""
from math import pi,tau
import numpy as np
from numpy import sin,cos,sqrt,hypot,exp,arctan2,maximum as mx,minimum as mn
from shapes import (grips,R,AZ0,PEAK,pin_profile,pin_length,pin_v,rail_x)

def clip(a):return np.clip(a,0,1)
def sm(a,b,v):
    t=clip((v-a)/(b-a))
    return t*t*(3-2*t)
def mix(a,b,t):
    t=clip(t)[...,None]
    return a*(1-t)+b*t
def paint(c,color,alpha):
    c+= (color-c)*clip(alpha)[...,None]
def ramp(t,colors):
    stops=np.linspace(0,1,len(colors))
    return np.stack([np.interp(t,stops,ch) for ch in zip(*colors)],axis=-1).astype('f')
def bell(x):return exp(-x*x)
def edge(d,w):return clip(.5-d/w)
def add(c,dc,w): c+=w[...,None]*dc

rand=np.random.default_rng(9294).uniform(-1,1,65536).astype('f')
def hashcell(i):return rand[i&65535]
def noise(x,y,z=None):
    i=np.floor(x).astype('i');j=np.floor(y).astype('i')
    f=(x-i).astype('f');g=(y-j).astype('f')
    f=f*f*(3-2*f);g=g*g*(3-2*g)
    def plane(u):
        return ((1-f)*hashcell(u)+f*hashcell(u+1))*(1-g)+((1-f)*hashcell(u+273)+f*hashcell(u+274))*g
    base=i+273*j
    if z is None:return plane(base)
    k=np.floor(z).astype('i')
    h=(z-k).astype('f');h=h*h*(3-2*h)
    base+=k*6721
    return plane(base)*(1-h)+plane(base+6721)*h

def smin(a,b,k):return mn(a,b)-mx(k-abs(a-b),0)**2/(4*k)
def oval(x,y,w,h):return (hypot(x/w,y/h)-1)*min(w,h)
def paw(x,y):
    # a soft, scalloped heel and four oval toes
    u=abs(x)
    pad=smin(oval(u-.368,y+.48,.42,.386),oval(u,y+.267,.55,.461),.18)
    pad=smin(pad,oval(u,y+.37,.58,.367),.20)
    a,b=u-.313,y-.61
    pad=mn(pad,oval(a-.13*b,b+.13*a,.246,.352))
    a,b=u-.888,y-.28
    return mn(pad,oval(a-.33*b,b+.33*a,.207,.311))

def wingmark(c,x,y,n,w=0.025):
    # Raised gold flight feathers, three plates, with a little dip at the tips.
    u=abs(x)
    for i in (2,1,0):
        v=y-.37+i*.315
        outer=2.95-i*.36
        d=mx(mx(abs(v)-.177,u-outer-.77*v+.104),.43-u)
        paint(c,(73,27,16),.52*sm(.18,.01,d+.06*v))
        paint(c,(85,38,18),edge(d-.025,w))
        gold=ramp((v+.173)/.342,[(142,65,24),(255,198,89),(219,134,44),(255,214,113),(255,241,173)])
        add(gold,(24,26,27),sin(6*u+.3)+n*.4)
        add(gold,(39,42,43),bell((d+.043)/.023))
        paint(c,gold,edge(d+.026,w))
    r=hypot(x,y)
    paint(c,(68,23,17),.7*sm(1.19,.95,hypot(x+.019,y+.067)))
    paint(c,(99,35,18),edge(r-1.015,w))
    gold=ramp(.54+.38*y-.22*x+.22*cos(8*x+2*y)+.12*n,
              [(127,55,13),(193,100,20),(245,175,60),(255,217,120),(255,245,200)])
    add(gold,(53,58,69),bell((r-.94)/.03))
    paint(c,gold,edge(r-.974,w))
    paint(c,(98,27,15),edge(r-.861,w))
    lacquer=ramp(.53+y*.49-x*.16+.1*n,[(99,14,28),(183,28,26),(237,76,45)])
    add(lacquer,(37,23,19),bell((r-.76)/.035)*clip(-2*y))
    paint(c,lacquer,edge(r-.803,w))
    d=paw(x/.56,(y+.015)/.56)*.56
    paint(c,(101,25,20),edge(d-.028,w))
    paint(c,mix((244,168,64),(255,245,198),.62+.5*y+.061*n),edge(d,w))
    add(c,(69,62,37),bell((r-.908)/.038)*bell((x+.47)/.17)*clip(y*2))
    return c

def star(x,y):
    x,y=abs(x),abs(y)
    return mx(mx(x,y)-1,(x+.135)*(y+.135)-.154)

def comet(c,x,y,n):
    # Bowed arc of the graphic compensates for foreshortening near the pole.
    x=x+.215
    y=y+.014-.078*x
    px,py=x/.199,y/.199
    tilt=.12
    pad=paw(px-tilt*py,py+tilt*px)*.199
    d=pad
    for j in [-1,0,1]:
        t=(x-.17)/(.79-.083*abs(j))
        yc=.069+.108*j+.186*t-.181*t*t-.05*j*t
        tail=mx(mx(.13-x,x-.96+.083*abs(j)),abs(y-yc)-(.038-.028*t-.011*t*t*t))
        tail=mx(tail,.25-hypot(x,y-.04))
        d=mn(d,tail)
    for ax,ay,r in [(-.326,.178,.125),(.454,-.201,.105),(.714,-.113,.057),(-.396,-.097,.044)]:
        d=mn(d,r*star((x-ax)/r,(y-ay)/r/1.24))
    paint(c,(76,18,13),sm(.031,.0,d)*.52)
    paint(c,(83,32,19),.65*edge(d-.009,.012))
    gold=ramp(.56+.82*y-.09*x+.15*sin(13*x+6*y)+n*.087,[(186,86,32),(242,164,57),(255,216,121),(255,241,175),(255,254,217)])
    add(gold,(16,32,46),bell((d+.01)/.008))
    paint(c,gold,edge(d,.008))

# Each ramp contains the body of the resin and progressively more mica.
palettes=[
[(81,11,30),(129,18,35),(176,28,40),(209,43,44),(233,66,54),(255,111,74),(255,183,115)],
[(6,36,63),(4,72,91),(4,111,126),(9,148,154),(31,180,179),(76,210,199),(158,246,212)],
[(138,49,11),(177,75,11),(217,112,9),(240,149,12),(255,180,27),(255,209,72),(255,241,142)],
[(38,17,74),(64,30,117),(85,51,158),(114,70,187),(150,98,213),(185,128,233),(225,185,255)]]

def marble(x,y,z):
    # Three dimensional pour. Twist ribbons, then fold finer veins through them.
    xx=.85*x+.53*y
    yy=.85*y-.53*x
    zz=z+.21*xx
    a=1.42*noise(1.85*xx,1.85*yy,1.85*zz+5.6)+.44*sin(5*yy+2*xx-3*zz)
    q=zz*cos(a*.52)+xx*sin(a*.52)
    p=xx*cos(a*.52)-zz*sin(a*.52)
    s=q+.126*noise(p*3,yy*3,q*3)+.046*noise(p*4,yy*6,q*8)+.018*noise(p*7,yy*9,q*16)
    f=14.5*s+2.02*noise(1.78*p,1.78*yy,s*2.1)+.118*noise(p*12,yy*12,s*28)
    b=noise(p*1.9,yy*2.3,s*3.9+6)
    d=sin(f+.247*sin(1.9*f+b*2.8))*.52+.31*sin(1.73*f+1.45+b)+.16*cos(2.89*f+.35)
    t=clip(.46+.45*d+.33*b)
    grain=.46*noise(3.8*p,4.1*yy,64*s)+.36*noise(p*12,yy*13,s*81)+.21*noise(p*21,yy*21,s*128)
    m=.186+.32*t+.255*t**3+.053*d+.06*b+.031*sin(3.27*f+3*b)+.17*grain*(.4+t)+.018*sin(9*f)
    m+=.09*bell(6*cos(2.35*f+b))*t+.025*bell(8*sin(5.45*f+b))*t
    return m

def glass(c,x,y,z,a,el,scale,strength):
    # A pair of sashes reflected in the polished ball.
    u=(cos(a)*x+sin(a)*y)/scale
    q=sin(a)*x-cos(a)*y
    v=(cos(el)*z-sin(el)*q)/scale
    out=sm(.3,.93,sin(el)*z+cos(el)*q)
    l=u-.16*v
    h=v+.28*u+.27*u*u
    r=hypot(l/.102,h/.14)
    add(c,(59,57,42),out*strength*bell(r*.48))
    d=mx(abs(l)-.1,abs(h)-.127)
    win=sm(.014,-.01,d)*sm(.003,.021,abs(l))*sm(.002,.019,abs(h))
    gleam=.14*bell(.94*r)+.69*win+.056*bell((d+.015)/.026)
    gleam+=.5*bell((l-.19)/.033)*bell((h-.054)/.057)+.48*bell((l-.235)/.017)*bell((h-.124)/.025)
    paint(c,(255,252,224),gleam*strength*out)

def ball(u,v,idx):
    p=(150-v)/284*(pi+.44)
    lat=p.copy()
    for _ in range(5):lat-= (lat+.22*sin(lat)-p)/(1+.22*cos(lat))
    ph=(u-8)/496*tau
    t=ph+AZ0
    for _ in range(5):t-=(t-AZ0+.355*(sin(t-PEAK)-sin(AZ0-PEAK))-ph)/(1+.355*cos(t-PEAK))
    x=sin(lat);y=-cos(lat)*cos(t);z=cos(lat)*sin(t)
    grit=noise(x*123+7,y*123,z*123)
    # One casting and colour process, with the swirls settling differently
    # on each ball. The direction of the poured layer changes, not the UVs.
    t1=[0,1.318,-1.72,2.848][idx]
    t2=[0,-.51,.26,-.28][idx]
    a=cos(t1)*x+sin(t1)*y
    b=cos(t1)*y-sin(t1)*x
    pour=marble(a,cos(t2)*b+sin(t2)*z,cos(t2)*z-sin(t2)*b)
    sky=.93*z-.168*y+.258*x
    col=ramp(pour+.26*sky+.016*grit-.016,palettes[idx])
    # Dark reflected rails on each side, with a catch light at their outer edges.
    add(col,(-24,-21,-20),bell((abs(x)-.92)/.21)*bell((z-.12)/.66))
    add(col,(17,12,5),bell((abs(x)-.976)/.058)*bell((z-.15)/.53))
    add(col,(-11,-9,-7),bell((z-.408)/.58)*sm(.71,.81,-x))
    # Warm floor bounce and cool skirting reflections.
    paint(col,(35,10,26),(.32*sm(.08,-.82,z)+.12*bell((z+.695)/.13)))
    add(col,(41,18,9),bell((z+.83+.038*sin(10*y))/ .122)*(.91+.19*x))
    add(col,(8,13,22),bell((z+.52+.08*cos(7*x))/.065)*(.66+.33*y))
    # Pearlescent flake, suspended in the bright swirls
    flake=clip((noise(x*95,y*95,z*95)-.48)*4)*sm(.28,.63,pour)
    add(col,(78,76,53),flake)
    # Grazing reflections of the old strip lamps near the edges
    az=arctan2(x,-y)
    add(col,(16,21,19),bell((abs(az)-1.47)/.156)*bell((z-.42)/.44))
    add(col,(21,19,19),bell((az+1.348+.16*(z-.36))/.042)*sm(.23,.31,z)*sm(.56,.47,z))
    # Curved print on a tangent plane about 22 degrees up from centre.
    pitch=.375
    h=cos(pitch)*z+sin(pitch)*y
    reg=(cos(pitch)*(-y)+sin(pitch)*z>.44)
    c=col[reg]
    comet(c,np.arcsin(x[reg]),np.arcsin(h[reg]),grit[reg])
    col[reg]=c
    glass(col,x,y,z,.94,.91,1.09,1.05)
    glass(col,x,y,z,-2.41,.64,.95,.86)
    # Strip lights on the two outer cheeks
    a=arctan2(x,-y)
    for phi,el in [(-.89,.39),(2.28,.29),(-1.59,-.035)]:
        da=a-phi+.15*(z-el)
        f=bell(da/.054)*bell((z-el)/.224)
        add(col,(36,39,38),f+bell((da+.121)/.19)*bell((z-el)/.27)*.65)
    # Sparse fine scuffs in the varnish, short and swept in the roll direction.
    for az,z0,l,tilt in [(-.92,-.21,.083,1.16),(1.3,-.48,.088,-.63),
                         (2.71,-.061,.11,.51),(-2.96,-.46,.073,.46),(-.19,-.66,.082,.7)]:
        dx=a-az
        dz=z-z0+dx*tilt-dx*dx*1.1
        m=bell(dx/l)*(.95+.45*grit)
        add(col,(55,48,39),m*(bell((dz+.006)/.006)+.64*bell((dz+.047)/.005)))
        add(col,(-33,-26,-24),m*bell((dz-.011)/.009))
    # The joint is shared across both materials. Shade the rolled rims in place.
    for cx,cy,r in grips:
        sel=(z>.84)&(abs(x*R-cx)<19)&(abs(y*R-cy)<19)
        a,b=(x[sel]*R-cx)/r,(y[sel]*R-cy)/r
        d=hypot(a,b)
        m=col[sel]
        glow=b*.74-a*.54
        add(m,(92,81,66),bell((d-1.048)/.082)*clip(.33+glow))
        add(m,(155,135,98),bell((d-1.045)/.058)*bell((a+.6)/.24)*clip(b*3))
        paint(m,(32,9,17),sm(1.13,.94,d)*.39)
        inside=ramp(clip((d-.515)*2.59-.42*glow),[(19,7,18),palettes[idx][0],palettes[idx][2]])
        add(inside,(65,43,29),bell((d-.893)/.056)*clip(-glow))
        paint(m,inside,edge(d-.948,.056))
        col[sel]=m
    add(col,(3,3,4),grit)
    return col

def bake(res,number=2):
    target=np.zeros((1024,1024,3),'f')
    def field(rect,fun,*args):
        x,y,x2,y2=rect
        for by in range(y,y2,80):
            h=min(y2-by,80)
            v,u=np.indices((h*number,(x2-x)*number),dtype='f')
            c=fun(x+(u+.5)/number,by+(v+.5)/number,*args)
            target[by:by+h,x:x2]=c.reshape(h,number,x2-x,number,3).mean((1,3))
    if 'balls' in res:
        for i in range(4):
            x=512*(i%2);y=300*(i//2)
            print('Pour',i,flush=True)
            field((x,y,x+512,y+300),lambda u,v:ball(u-x,v-y,i))
    if 'pin' in res:
        field((0,600,336,1024),pin)
        field((966,960,1024,1024),foot)
    if 'bar' in res:
        field((336,600,1024,747),bar,True)
        field((336,747,1024,865),bar,False)
        for i in range(2):
            field((336,865+79*i,725,944+80*i),post,i)
            field((725,865+38*i,1024,903+38*i),wall,i)
            field((725+120*i,941,845+120*i,1024),wall,i+2)
    return np.clip(target,0,255)

def pin(u,v):
    # Reconstruct the turned surface in millimetres and its continuous gradient.
    s=(u-168)/160*pi
    a=s.copy()
    for i in range(5):a-=(a+.51*sin(a)-s)/(1+.51*cos(a))
    ss=(1016-v)*pin_length[-1]/408
    r,z=[np.interp(ss,pin_length,ch).astype('f') for ch in zip(*pin_profile)]
    x=r*sin(a); y=-r*cos(a)
    incline=np.arctan2(-np.diff(np.array(pin_profile)[:,0]),np.diff(np.array(pin_profile)[:,1]))
    angle=np.interp(ss,np.r_[(pin_length[1:]+pin_length[:-1])*.5,pin_length[-1]],np.r_[incline,pi*.5])
    nz=sin(angle); nx=sin(a)*cos(angle); ny=-cos(a)*cos(angle)
    # Glaze over vertical maple, visible through the old warm ivory.
    curl=2.4*noise(x*.08,y*.08,z*.021)+3.8*sin(.029*z-.038*y)+1.8*noise(x*.17,y*.17,z*.03)
    ray=sin(a)*54+curl; across=cos(a)*54+curl*.41
    grain=noise(.52*ray,.52*across,.028*z)*.50+noise(.23*ray,.23*across,.022*z)*.68
    grain+=noise(1.28*ray,.93*across,.075*z)*.29+.17*sin(.91*ray-.37*across)
    brush=noise(.21*ray,.21*across,.11*z)
    n=noise(.97*x,.97*y,.97*z)
    cloud=noise(x*.082,y*.082,z*.042)
    grain*=sm(.5,12,r)
    light=nx*.4-ny*.34+.84*nz
    fill=.46+.399*light+.068*cloud+.034*brush+.052*grain+.017*n+.061*z/235
    fill+=.04*bell((1+ny)/.67)-.24*sm(-112,-147,z)-.141*bell((z-135)/22)-.041*bell((z-57)/12)
    c=ramp(fill,[(154,103,77),(201,157,119),(240,214,175),(255,243,213),(255,252,231)])
    add(c,(1,4,8),grain)
    add(c,(12,12,10),bell((nx+.918)/.106)*clip(-ny+.4))
    add(c,(18,13,15),bell((nz+.37)/.12)*clip(-z/90))
    # Dents have a sharp pale lip and a dark scoop. The heel is deliberately busier.
    wear=noise(x*.36,y*.36,z*.118)*.52+.32*brush+.44*noise(x*.13,y*.13,z*.10)+.22*n
    heel=sm(-124,-144,z)
    scratches=wear+.60*heel+.28*bell((z+138)/3)+.11*abs(grain)
    paint(c,(255,241,211),sm(1.0,1.16,scratches)*.9)
    chips=ramp(clip(.46+.22*grain+.19*cloud),[(117,61,31),(200,127,66),(240,186,118)])
    paint(c,chips,sm(1.11,1.29,scratches)*.84)
    # Small strikes in the finish below the logo and at the foot.
    for ang,zz,slant,length in [( .68,-77,.58,7),(-1.58,9,-.47,5),
                                 (2.6,-53,-.84,9),(-.32,-109,.28,4),(-2.24,-94,.78,6)]:
        da=54*(a-ang)+(z-zz)*slant+.7*n
        dz=z-zz-.76*brush
        nick=mn(oval(da,dz,1.48,length),oval(da-3.65,dz-2,.75,length*.52))
        paint(c,(255,248,221),.74*edge(nick-1,1.4))
        paint(c,chips,.76*edge(nick+.44*n,1))
    rag=sm(-119,-142,z+.98*n-6*wear+5*brush)
    paint(c,chips,.91*sm(.46,.69,rag+.34*wear)*heel)
    # The exposed maple foot
    paint(c,chips,sm(-136,-140,z+.7*n)*.75)
    paint(c,(92,46,29),sm(-135.8,-137.9,z)*sm(-140.2,-138.2,z)*.77)
    add(c,(39,34,20),bell((z+135.6)/1.22))
    # Neck paint, with a brass rule on each side. Thin, irregular enamel edge.
    stripe=mn(abs(z-75.6)-10.2,abs(z-113.3)-12.7)+.16*n+.16*cloud
    verm=ramp(.49+.35*light+.17*nx+.04*brush+.05*grain+.04*cloud+.033*n,
               [(105,13,28),(172,23,28),(212,37,33),(235,57,38),(255,107,57)])
    add(verm,(26,25,17),bell((nx+.24)/.077))
    paint(c,(117,49,24),sm(2.1,.95,stripe))
    paint(c,verm,edge(stripe-.12,.74))
    trim=ramp(.51+.29*light+.101*grain+.16*sin(8*a),
              [(126,54,17),(190,96,23),(249,183,71),(255,227,136),(255,244,193)])
    paint(c,trim,edge(abs(stripe+.57)-1.14,.54))
    add(c,(9,27,29),bell((stripe+.23)/.47))
    # Lacquer streaks follow the changing curve through neck and head
    phi=a-.638-.123*sin(angle*2.3)
    shine=bell(phi/.195)*(.27+.56*bell((z-50)/95)+.63*bell((z-204)/26))
    shine+=bell((phi-.119)/.036)*(.36+.32*bell(z/60))+.19*bell((phi+.24)/.034)
    shine+=.81*bell((a-.43)/.22)*bell((z-216)/8)+.33*bell((a+.89)/.14)*bell((z-209)/27)
    shine+=.54*bell((a+2.57)/.16)*(.4+.5*bell((z-32)/65))
    shine*=.89+.12*brush+.17*grain+.10*n
    add(c,(36,33,30),shine*sm(2,15,r))
    add(c,(27,23,23),bell((a+1.23)/.11)*sm(.08,.78,cos(angle)))
    add(c,(-13,-15,-11),sm(.49,1,abs(nx))*clip(-ny+.45))
    add(c,(-21,-18,-14),sm(.42,.98,abs(sin(a)))*sm(3,16,r)*clip(.59+.31*sin(a)))
    # Club seal, front only
    select=(abs(a)<1.38)&(abs(z+8)<36)
    c[select]=wingmark(c[select],a[select]*57/20.9,(z[select]+7)/20.9,
                       n[select]*.42+.34*grain[select],.028)
    return c
def foot(u,v):
    x=u-991; y=v-990; r=hypot(x,y)
    n=noise(x*.5,y*.5)
    c=ramp(.3+.28*sin(.53*r+noise(x*.25,y*.25))+.21*n,
           [(137,85,54),(172,114,74),(208,153,93)])
    paint(c,(113,68,42),bell((r-19)/.92))
    paint(c,(76,42,24),edge(paw(x/10,y/10),.10)*.64)
    return c

def box(x,y,w,h,r=0):
    dx=abs(x)-w+r;dy=abs(y)-h+r
    return hypot(mx(dx,0),mx(dy,0))+mn(mx(dx,dy),0)-r

def brass(t,wear):
    return ramp(t+.042*wear,[(89,40,12),(154,80,22),(195,120,35),(236,163,55),(255,205,101),(255,239,168),(255,248,200)])

def enamel(x,z,grain,brush,n):
    amount=.49+.105*(z-120)/100+.10*grain+.05*brush+.022*n+.034*sin(x*.037)
    return ramp(amount,[(111,20,26),(160,28,26),(191,36,32),(213,47,33),(235,75,38)])

def bar(u,v,front):
    # Unwrap the rolled front and rear onto the two broadest strips of the chart
    a=u-680
    b=(674 if front else 806)-v
    h=51 if front else 41
    bevel=15 if front else 11
    corner=box(a,b,322,h,13)
    k=clip(corner/bevel)
    x=a*(734/322+k*(750/336-734/322))
    z=b*(84/h+k*(100/(h+bevel)-84/h))+120
    xx=abs(x)
    d=box(x,z-120,750,100,43)
    cloud=noise(.012*x,.075*z)
    grain=noise(.009*x,.37*z+.52*cloud)
    brush=noise(.095*x,.351*z)
    n=noise(.384*x,.43*z)
    c=enamel(x,z,grain,cloud,brush+n*.67)
    crease=corner+.41*brush+.21*n
    bevelN=(z-120)/100+x*.00022
    add(c,(48,45,37),sm(-2,3,crease)*bevelN)
    add(c,(53,45,31),bell((crease-2.1)/1.44)*clip(.62+.53*bevelN+.24*grain))
    add(c,(31,20,18),bell((crease-bevel+.82)/1.21))
    add(c,(-40,-15,-7),bell((crease-bevel+4.62)/3)*clip(.48-.4*bevelN))
    # Scrubbed timber at the ends and where the lower edge brushes pins.
    wear=.43*cloud+.31*brush+.34*n+.14*grain
    wear+=mx(.87*bell((crease-2.05)/2.13),.63*bell((d+4)/4))
    wear+=.37*sm(641,747,xx)+.123*sm(100,20,z)
    timber=ramp(.42+.24*grain+.22*brush+.085*n,[(118,44,20),(190,96,42),(241,168,85)])
    paint(c,(255,148,84),sm(1.00,1.25,wear)*.9)
    paint(c,timber,sm(1.16,1.35,wear))
    if front:
        # Gilded tapered racing lines behind the winged emblem.
        for j in range(3):
            strip=mx(abs(z-(142-j*23))-5.4,xx-(515-j*83)-3.9*(z-(142-j*23)))
            paint(c,(121,30,17),edge(strip-2,1.6))
            paint(c,mix((234,152,64),(255,236,162),.54+grain*.155+.11*n+.12*sin(x*.03)),edge(strip,1.2))
        reg=xx<210
        c[reg]=wingmark(c[reg],x[reg]/65,(z[reg]-120)/64.7,.45*n[reg]+.43*grain[reg],.03)
        # The iron shoes are painted over the rolled edge of the blade.
        h=(z-120)*.86+120+14*clip(corner/15)
        px=abs(a)-(rail_x*(322/734)*(1-k)+(rail_x*336/750)*k)
        D=box(px,h-190,15.3,102,14)
        paint(c,(63,15,13),.76*sm(7.6,-1,D))
        paint(c,(81,30,12),edge(D-1,1))
        plate=brass(.54+.16*sin(.35*px)+.11*cloud+.13*sm(85,213,h)+.12*n-.31*sm(210,224,h),brush)
        add(plate,(55,59,45),bell((D+1.52)/1)*(.61+.45*np.sign(px)))
        add(plate,(-64,-43,-20),bell((D+3.2)/.93))
        paint(c,plate,edge(D+.46,1.02))
        for hz in (117,171):
            bx=px/7.6; bz=(h-hz)/14.3
            rr=hypot(bx,bz)
            paint(c,(73,32,15),sm(1.35,.76,hypot(bx+.053,bz+.19))*.92)
            paint(c,(113,53,17),edge(rr-1.07,.149))
            stud=brass(.51+.214*bx+.342*bz+.17*(1-rr),n)
            add(stud,(47,59,93),bell((bx-.28)/.24)*bell((bz-.45)/.23))
            add(stud,(47,35,18),bell((rr-.855)/.114))
            paint(c,stud,edge(rr-.92,.13))
    else:
        # Back bumper strip, set into a darker rebated channel.
        trim=box(x,z-130,680,35,11)+.31*n
        paint(c,(98,24,17),sm(8,1,trim)*.62)
        paint(c,(90,22,16),edge(trim-2,2.3))
        t=(z-130)/35
        cream=ramp(.54+.16*t+.08*cloud+.07*grain+.043*n,[(162,106,63),(216,178,122),(248,226,180),(255,246,212)])
        add(cream,(-68,-66,-60),sm(-10,-4,trim)*clip(-t+.28))
        add(cream,(42,40,38),bell((trim+5)/2.5)*clip(.64+t))
        paint(c,cream,edge(trim,1.66))
        for s in (-1,1):
            screw=hypot(x-s*653,z-130)
            paint(c,(123,66,19),edge(screw-11,2))
            paint(c,brass(.53+.32*t*3,n),edge(screw-8,2.2))
    return c

def post(u,v,side):
    z=220+878*(u-344)/357
    t=(v-872-side*80)/64*tau
    n=noise(u*.509,11*cos(t),11*sin(t))
    brushed=noise(.037*z,15*cos(t),15*sin(t))
    big=noise(.012*z,3*cos(t),3*sin(t))
    # alternating reflected floor, lane and window bands in brushed brass
    g=.487+.215*cos(2*t+1.73)+.077*cos(3*t+.45)+.13*(z-633)/850
    g+=.073*big+.048*brushed+.037*n
    g+=.25*bell(sin(t+.91)/.19)+.13*bell(sin(t-.37)/.12)
    g-=.26*sm(284,224,z)
    g+=.107*sm(699,704,u)+.18*bell((u-706)/2.4)
    g=g*(1-sm(707,717,u))+.83*sm(707,717,u)
    c=brass(g,n)
    # ferrules at the top and bottom
    for a in (362,690):
        b=abs(u-a)-2.4
        paint(c,(98,43,13),.78*bell(b/1.12))
        add(c,(38,45,62),bell((b+1.82)/1.07))
    return c
def wall(u,v,i):
    if i in (0,1):
        x=(u-874)/142*707
        z=np.full_like(v,220 if i==0 else 20)
        y=(v-883)/-22*53 if i==0 else (v-921)/22*53
    else:
        z=(u-(784 if i==2 else 907))/104*249+120
        y=(v-960)/24*53
        x=np.full_like(u,-745 if i==2 else 745)
    n=noise(.41*u,.52*v)
    grain=noise(.038*u,.46*v)
    c=enamel(x,z,grain,noise(.055*u,.22*v),n)
    add(c,(30,29,20),.14*n+np.full_like(x,[1.4,-1.3,-.95,.69][i]))
    add(c,(43,29,18),bell((abs(y)-25)/3))
    if i==0:
        d=abs(x)-rail_x
        dist=hypot(d,y)
        paint(c,(87,34,17),.66*sm(52,25,dist))
        trim=mx(abs(d)-34,y-24)
        paint(c,(100,40,17),edge(trim-3,3))
        paint(c,brass(.64+.13*sin(.34*d)+.22*grain,n),edge(trim,2))
        paint(c,(83,40,14),.86*sm(32,21,dist))
    return c
