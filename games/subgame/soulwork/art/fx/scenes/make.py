"""Rebuild the scene plates from the two paintings in source/. Python 3 + NumPy, Pillow, ffmpeg.
    python3 make.py                       # sheets, manifest, proof sheets, player and film
    python3 make.py mist-low ... --quick  # iterate on a subset (skip movie)
    python3 make.py --proof               # use existing sheets instead of rendering
Coordinates and anchors are measured from the top left. Time is measured in turns.
"""
from pathlib import Path
from functools import lru_cache
from math import sin, cos, pi, tau, ceil
import base64, io, json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

os.chdir(Path(__file__).resolve().parent)
OUT, SRC, QA = map(Path, ('out', 'source', 'review'))
for folder in OUT, QA:
    folder.mkdir(exist_ok=True)
effects, painters = {}, {}

def effect(name, frames, seconds, meters, anchor=(.5, .5), w=256, h=256, faces='camera'):
    effects[name] = dict(file=name+'.png', columns=4, rows=ceil(frames/4), frames=frames,
                         width=w, height=h, seconds=seconds, loop=True, anchor=list(anchor),
                         size=meters, faces=faces, blend='normal')
    def wrap(fn):
        painters[name] = fn
        return fn
    return wrap

# Paint is composited in premultiplied form, supersampled, and converted only on export.
def sat(a):
    return np.clip(a, 0., 1.)

def smooth(a, b, x):
    f = sat((x-a)/(b-a))
    return f*f*(3.-2.*f)

def shade(v, lo, hi):
    return tuple(a+(b-a)*v for a,b in zip(lo,hi))

def grey(v):
    return v+3, v+1, v-4

def sampler(a, x, y, tile=False):
    h,w = a.shape
    if tile:
        x, y = x%w, y%h
    else:
        x, y = x.clip(0, w-1.001), y.clip(0, h-1.001)
    i, j = x.astype('i'), y.astype('i')
    fx, fy = x-i.astype('f'), y-j.astype('f')
    k,l = (i+1)%w,(j+1)%h
    bottom = a[l,i]*(1-fx)+a[l,k]*fx
    return (a[j,i]*(1-fx)+a[j,k]*fx)*(1-fy)+bottom*fy

@lru_cache(None)
def field(seed):
    # Periodic value noise. Each octave is extended before filtering to match slopes at the seam.
    rng = np.random.default_rng(seed)
    f = np.zeros((512,512),'f')
    for k,amp in [(6,.57),(12,.32),(24,.21),(48,.135),(96,.1),(192,.07)]:
        grid = rng.normal(size=(k,k)).astype('f')
        tile = Image.fromarray(np.tile(grid,(3,3))).resize((1536,1536),Image.Resampling.BICUBIC)
        f += amp*np.asarray(tile)[512:1024,512:1024]
    return f

def noise(x,y,seed=0):
    return sampler(field(seed),x*512,y*512,True)

def current(x,y,p):
    # Only long waves deform a wash. Its short fibres travel with it.
    return (.52*np.sin(x*5-y*3-p) + .39*np.cos(x*8+y*4-p)
            +.21*np.sin(x*12+y*7-p*2) + .12*np.cos(x*17-y*8-p*2))

def tear(coverage, grain, strength=.8):
    # The faintest fibres go first as a front passes through the pigment.
    return smooth(-.08, 1.08, coverage + strength*grain*4*coverage*(1-coverage))

def gate(t, a=.2, b=.77):
    return smooth(0,a,t)*smooth(1,b,t)

@lru_cache(None)
def painting(n):
    return np.asarray(Image.open(SRC/(n+'.png')).convert('RGB')).astype('f')/255

boxes = {
    'bank':(0,0,1536,268), 'veil':(0,279,1536,551),
    'boil':(0,551,1536,887), 'line':(0,917,1536,1006),
    'fire':(157,8,349,516), 'drop':(662,10,861,502),
    'pool':(1024,210,1523,442), 'wing':(1023,591,1520,945),
    'scrap0':(557,567,942,774), 'scrap1':(545,783,944,993),
    'chip0':(78,597,222,737), 'chip1':(296,726,414,836),
    'chip2':(53,807,131,899), 'dot':(1449,207,1478,235)
}

@lru_cache(None)
def mask(key, scale, channel=1):
    x,y,r,b=boxes[key]
    plate = painting('washes' if key in ('bank','veil','boil','line') else 'marks')
    a = sat((.974-plate[y:b,x:r,channel])/.95)
    if key=='chip1':
        a[94:,:20]=0
    a[:2]=a[-2:]=0
    a[:,:2]=a[:,-2:]=0
    im = Image.fromarray(a)
    if scale<1:
        im = im.resize((max(8,round((r-x)*scale)), max(8,round((b-y)*scale))),Image.Resampling.LANCZOS)
    a=sat(np.array(im))
    a[0]=a[-1]=0
    a[:,0]=a[:,-1]=0
    return a

def ink(key,u,v,scale=1,channel=1):
    a=mask(key,scale,channel)
    return sampler(a,u*(a.shape[1]-1),v*(a.shape[0]-1))

class Canvas:
    def __init__(self,w,h,ss):
        self.ss,self.w,self.h=ss,w,h
        self.buf=np.zeros((h*ss,w*ss,4),'f')
        self.coords()
    def coords(self, x=0,y=0,w=None,h=None):
        s=self.ss
        l,r = max(0,int(x*s)), min(self.w*s,ceil((x+(w or self.w))*s))
        t,b = max(0,int(y*s)), min(self.h*s,ceil((y+(h or self.h))*s))
        self.region=self.buf[t:b,l:r]
        return np.meshgrid((np.arange(l,r,dtype='f')+.5)/s,(np.arange(t,b,dtype='f')+.5)/s)
    def paint(self,alpha,color):
        a=sat(alpha)
        buf=self.region
        for i,c in enumerate((*color,1)):
            buf[...,i] += a*(c-buf[...,i])
    def finish(self):
        v=self.buf.reshape(self.h,self.ss,self.w,self.ss,4).mean(axis=(1,3))
        v[...,:3] /= np.maximum(.00001,v[...,3:])
        v[...,3] *= 255
        u=np.rint(v.clip(0,255)).astype('uint8')
        a=u[...,3]
        # Catch overdraw during development, before clearing the safety inset.
        edge=max(a[:6].max(),a[-6:].max(),a[:,:6].max(),a[:,-6:].max())
        if edge>1:
            raise ValueError(f'paint in margin: {edge}')
        a[:6]=a[-6:]=0
        a[:,:6]=a[:,-6:]=0
        bleed(u)
        return Image.fromarray(u)

def bleed(u):
    # Grow the rim RGB in all directions without changing coverage. Start locally, then take
    # progressively wider steps to fill even the most distant texels in this cell.
    h,w=u.shape[:2]
    filled=u[...,3]>0
    if not filled.any():
        return
    for d in [1,1,1,1,2,4,8,16,32,64,128,256,512]:
        old=filled.copy()
        for dx,dy in [(0,d),(0,-d),(d,0),(-d,0),(d,d),(-d,-d),(d,-d),(-d,d)]:
            if abs(dx)>=w or abs(dy)>=h:
                continue
            dst=np.s_[max(0,dy):h+min(0,dy),max(0,dx):w+min(0,dx)]
            src=np.s_[max(0,-dy):h+min(0,-dy),max(0,-dx):w+min(0,-dx)]
            take=old[src]&~filled[dst]
            if take.any():
                u[dst][take,:3]=u[src][take,:3]
                filled[dst][take]=True
        if filled.all():
            break
    assert filled.all()

# A long low valley. The far wash lags the foreground and the loose front travels with the air.
@effect('mist-low',16,8,7.6,(.5,.775),512,512)
def bank(c,t):
    x,y=c.coords(0,130,512,316)
    p=t*tau
    edge=smooth(10,67,x)*smooth(502,447,x)
    for j,(cx,cy,w,h,opacity) in enumerate([
            (279,271,-508,131,.46),(219,307,478,143,.62),(280,341,-493,111,.49)]):
        k=p+j*2.24
        u=(x-cx-14*sin(k))/w+.5
        v=(y-cy-6*cos(k))/h+.5
        n=current(x/297,y/176,k)
        m=current(x/360,y/158,k+2)
        U=u+.016*m+.014*np.sin(8*v-k)
        V=v+.043*n+.054*np.sin(.018*x-k)
        f=ink('bank',U,V,.63)
        cut=smooth(-.96,.14,m+(.22 if j==1 else .03))
        wash=f**.66*edge*(.48+.52*cut)
        tone=sat(1.4*f+.06*m)
        c.paint(opacity*wash,grey(107+105*tone) if j!=0 else grey(53+69*tone))
    u=(x-20-12*sin(p))/476
    v=(y-320-6*np.sin(9*u-p))/79
    dry=ink('veil',u,v,.65)
    c.paint(edge*dry**.71*.63,grey(235))
    thread=ink('line',1-u,(y-374-4*np.cos(8*u-p))/29+.5,.63)
    c.paint(edge*thread*.25,grey(207))

@effect('mist-wisp',12,6,3.2,(.5,.63),512)
def veil(c,t):
    x,y=c.coords()
    p=t*tau
    u=(x-55-19*sin(p-.7))/409
    n=current(x/425,y/325,p+.44)
    m=current(x/432,y/295,p+2.34)
    v=(y-53+5*cos(p)+6*np.sin(x*.022-p)+2*n)/147
    U=u+.019*m+.017*np.sin(5*v-p)
    V=v+.024*n
    edge=smooth(12,57,x)*smooth(498,457,x)*smooth(11,43,y)*smooth(244,212,y)
    f=ink('veil',U,V,.7)
    under=ink('veil',U+.019,V-.055,.36)
    plume=ink('bank',U,V+.10+.65*(U-.5),.4)
    e=edge*(.51+.49*smooth(-1.,.17,n))
    c.paint(plume**.72*e*.26,grey(139))
    c.paint(under**.61*e*.58,grey(59))
    c.paint(f**.53*e*.86,grey(199+sat(f*1.74)*41))

@effect('dust-light',16,8,2.1,(.5,.57))
def dust(c,t):
    x,y=c.coords()
    u=(x+.48*y-190)/(59+.2*y)
    v=y/256
    n=noise(.13*u,v*.3-.028*sin(t*tau),4)
    m=noise(.4*u,v*.06,7)
    cone=smooth(.025,.28,v)*smooth(.96,.43,v)*smooth(.75,.18,abs(u+.02*n))
    vein=ink('line',v,(u+.15)*1.6+.5,.6)
    c.paint(cone*(.13+.045*n+.046*m+.055*vein),grey(244))
    rng=np.random.default_rng(718)
    for i in range(13):
        phase=rng.random()
        q=t*tau+phase*6.28
        yy=32+15*i+7*cos(q+.8)
        xx=190-.48*yy+rng.uniform(-39,40)+9*sin(q)
        size=rng.uniform(2.5,4.5) if i%4 else 6.6
        lum=(.77+.155*cos(q))*max(.48,1-.014*abs(xx+.48*yy-190))
        fleck(c,'dot' if i%3 else 'chip0',xx,yy,size,size*(1 if i%3 else .94),phase*2+.1*sin(q),
              lum,grey(247),.38)

def fleck(c,key,cx,cy,w,h,angle,alpha,color,halo=0,fade=1):
    r=max(w,h)*(1.2 if halo else .74)
    x,y=c.coords(cx-r,cy-r,2*r,2*r)
    u=((x-cx)*cos(angle)+(y-cy)*sin(angle))/w
    v=((y-cy)*cos(angle)-(x-cx)*sin(angle))/h
    if halo:
        c.paint(alpha*halo*fade*np.exp(-5*(u*u+v*v)),color)
    a=ink(key,u+.5,v+.5,.4)
    shape=sat(a*(1.58 if key=='dot' else 2.42))
    if fade<1:
        shape=shape*tear(fade,noise(u*.34,v*.34,3),.48)
    c.paint(shape*alpha,color)

@effect('ash',16,6,2.7)
def flakes(c,t):
    for i,(x,y,w,h,theta,v,age) in enumerate(ash_paths(t)):
        fleck(c,'chip'+str(i%3),x,y,w,h,theta,.85,grey(v),fade=gate(age,.24,.76))

def ash_paths(t):
    rng=np.random.default_rng(624)
    for i in range(20):
        age=(t+(i+rng.uniform(-.36,.36))/20)%1
        q=tau*age+rng.uniform(-pi,pi)
        x=33+((i*68)%188)+10*sin(q)+3*sin(2*q+.6)
        y=19+(59,19,41,83,7,94,4,27,62,78,39,90,75,3,50,8,61,23,39,19)[i]+118*age+2.2*sin(q*2.0)
        w=rng.uniform(8.,15.)
        h=w*(.71+.20*cos(q))
        theta=rng.uniform(-.7,.8)+.73*sin(q+.4)
        v=[174,79,127,60,194][i%5]+16*sin(q+.7)
        yield x,y,w,h,theta,v,age

@effect('paper-scraps',16,5,2.35)
def paper(c,t):
    for i,(X,Y,w,k) in enumerate(paper_paths(t)):
        x,y=c.coords(X-w,Y-w,w*2,w*2)
        a=-.18+.8*sin(k+.8)+.18*sin(k*2+.2)
        pitch=.88*sin(t*tau+[.5,2.84,1.4,2.12,.38][i])+.08
        u=((x-X)*cos(a)+(y-Y)*sin(a))/w
        v=((y-Y)*cos(a)-(x-X)*sin(a))/w
        arch=(u*u-.07)*(.61*sin(k+.25)+.35)+.026*np.sin(9*u-k)
        d=.52*cos(pitch)
        V=(v-arch)/d
        U=u+.094*V*sin(pitch)
        pig=ink('scrap'+str(i%2),U+.5,V+.5,.47)
        rim=ink('scrap'+str(i%2),U+.5,V+.44,.38)
        shadefold=1-smooth(.01,.14,abs(U+.14+V*.47))
        tone=sat(.52+.16*cos(pitch)+.24*np.sin(6*U-k)-.18*shadefold-.87*(pig-.18))
        c.paint(smooth(.04,.16,rim)*.87,grey(59))
        c.paint(smooth(.007,.105,pig)*.96,shade(tone,(104,98,89),(251,244,224)))

def paper_paths(t):
    # Project a ribbon of paper as it turns in a local eddy. Each dips at a different point.
    for i,(cx,cy,rx,ry,w,offset) in enumerate([
        (168,51,31,14,29,.49),(53,85,19,25,37,.19),(101,185,32,21,35,.78),
        (201,163,17,25,43,.12),(124,115,21,17,49,.91)]):
        k=(t+offset)*tau
        X=cx+rx*cos(k)+5*sin(2*k)
        Y=cy-ry*sin(k)+7*sin(2*k+.2)
        yield X,Y,w,k

@effect('lamp-flame',12,2.4,.235,(.5,.883))
def fire(c,t):
    x,y=c.coords()
    p=t*tau
    rise=225-y
    v=rise/(196+4*cos(p))
    bend=(10*sin(p)+2.7*sin(2*p-.35))*v*v-3.9*v*np.sin(6*v-p)
    u=(x-128-bend-4*v)/(88-2*cos(p))+.45
    V=1-v
    def pigment(u,v):
        return ink('fire',u,v,1,2)
    a=pigment(u,V)
    g=ink('fire',u,V,1,1)
    n=noise(u*.6,V*.64+t,3)
    wash=pigment(.8*(u-.5)+.51,.93*V+.052)
    c.paint(sat(wash*1.31)**.7*(.27+.053*n),(191,111,32))
    color=shade(sat(.02+1.1*g+.31*a+.13*n),(255,222,135),(194,100,12))
    c.paint(smooth(.03,.42,a)*.94,color)
    # Repaint the fine white reserve and the tip of the wick in warm paper yellow.
    reserve=smooth(.42,.11,abs(u-.481-.123*np.sin(V*6-1)))*smooth(.3,.59,V)*smooth(.94,.81,V)
    c.paint(reserve*sat(1.31-1.62*g)*.83,(255,225,137))
    c.paint(sat((wash-a)*1.9)*reserve*.64,(255,240,182))
    core=pigment((u-.49)*2.46+.5,1-v*2.06)
    c.paint(core**.74*.79,(255,223,126))

@effect('lead-steam',16,6,1.7,(.5,.88))
def lead(c,t):
    x,y=c.coords()
    p=tau*t
    z=(227-y)/211
    edge=smooth(8,32,x)*smooth(248,219,x)*smooth(-.05,.062,z)*smooth(1.024,.846,z)
    n=current(-x/171,-y/178,p)
    m=current(-x/123,-y/156,p+1.25)
    for i,(cx,cy,w,h,gain) in enumerate([(141,105,177,172,.54),(101,134,-150,171,.69),
                                           (160,162,137,144,.68),(107,192,180,99,.8)]):
        phase=p+2.3*i
        u=(x-cx-(11*sin(phase)+12*np.sin(7*z-phase))*z-5*m)/w+.5
        v=(y-cy+6*cos(phase)+4*n)/h+.5
        f=ink('boil',.284*u+.021,v,.9)
        if i==2:
            f=ink('boil',.317*u+.304,v,.9)
        erosion=tear(smooth(-.06,.24,u)*smooth(1,.74,u),m,.26)
        rolls=smooth(-.9,.36,n*(1 if i%2 else -1)+.18*m)
        mass=f**.77*edge*gain*erosion*(.56+.44*rolls)
        c.paint(mass,grey([106,59,89,63][i]+56*f+13*n))
        c.paint(mass*smooth(.37,.68,f)*.62,grey(171+17*m))
    w=ink('bank',1-(x-20)/215,(y-175-4*n)/59,.48)
    c.paint(w**.72*.59*edge,grey(79+88*w))

@effect('spark-drift',16,5,1.16,(.5,.87))
def cinders(c,t):
    for i,(x,y,w,age,drift,q) in enumerate(spark_paths(t)):
        warm=1-smooth(.21,.78,age)
        amb=shade(warm,(129,125,118),(237,163,72))
        theta=-.77+drift*.005+.24*cos(q+age*6)
        fleck(c,'chip'+str(i%2),x,y,w,w*.66,theta,.93,amb,.19*warm,gate(age,.16,.77))

def spark_paths(t):
    rng=np.random.default_rng(32)
    for i in range(10):
        age=(t+(i+rng.uniform(-.29,.29))/10)%1
        q=rng.random()*tau
        drift=rng.uniform(-41,52)
        x=126+rng.uniform(-54,54)+drift*age+8*sin(age*6+q)
        y=218-rng.uniform(140,192)*age**.87+4*cos(q+age*5)
        w=rng.uniform(7.8,12.5)*(1.07-.23*age)
        yield x,y,w,age,drift,q

@effect('water-ring',12,2.5,1.05,faces='ground')
def water(c,t):
    x,y=c.coords()
    dx,dy=x-127,y-128
    r=np.hypot(dx,dy)
    th=np.arctan2(dy,dx)
    a=noise(dx/241,dy/241,3)
    b=noise(dx/366,dy/366,7)
    # The last weak wave of the preceding drop coexists with the new disturbance.
    for j,(start,velocity,life,gain) in enumerate([(-.065,90,1.445,.84),(.084,84,1.37,.68),(.245,78,1.15,.48)]):
        for age in [t-start+1,t-start,t-start-1]:
            if not 0<age<life:
                continue
            f=age/life
            rad=4+velocity*age*(1-.14*age)
            dist=r-rad-(1.28*a+.79*b)*smooth(.0,.37,age)
            u=((th/tau+.51+.32*j-.023*age)%1)
            v=dist/(13-5*f)
            line=ink('line',u,v+.51,.86)
            # Broken undersides hold black against stone and reserve light on the water side.
            press=.52+.33*np.cos(th*2-.32*j+.7)+.15*np.sin(5*th+1.81*j)
            pool=tear(gate(f,.135,.61),b,.20)
            hint=.16+.84*smooth(-.5,.13,a+.14)
            strength=gain*pool*hint*(.5+.5*sat(press))/(.86+1.16*f)
            low=np.exp(-((v-.25)*3.4)**2)
            high=np.exp(-((v+.03)*5.1)**2)
            c.paint(strength*(low+.3*np.exp(-v*v*2)),grey(25))
            c.paint(strength*(high*.85+line),grey(223+10*b))
            c.paint(strength*sat(1.7*line)*.67,grey(235))
            scud=ink('line',(u+.41)%1,v*1.41+.10+.09*b,.73)
            c.paint(strength*scud*.69,grey(194))
    drop=smooth(0,.08,(t+.06)%1)*smooth(.27,.08,(t+.06)%1)
    c.paint(drop*.43*np.exp(-((r-3-a)*.68)**2),grey(201))

def drop_tip(f):
    return 42+17*smooth(0,.25,f)+154*(f/.68)**2

@effect('drip',10,1.2,.74,(.496,.816))
def drip(c,t):
    x,y=c.coords()
    age=(t+.955)%1
    hit=gate(age,.048,.125)*smooth(.41,.10,age)
    u=(x-128)/(99+43*age)+.464
    v=(y-207)/(25+5*age)+.64
    a=ink('pool',u,v,.57)
    b=ink('pool',(x-127)/109+.47,(y-207)/27+.64,.6)
    c.paint(.73*b**.73,grey(29))
    lip=ink('line',(x-79)/97,.5+(y-210)/14,.57)
    c.paint(.33*lip,grey(147))
    # The jet returns to the stain before the next drop gathers.
    pooling=smooth(.09,.34,age)*smooth(.67,.39,age)
    wet=ink('pool',(x-126)/(120+42*age)+.47,(y-207)/31+.64,.49)
    c.paint(wet**.74*pooling*.6,grey(36))
    flow=gate(age,.066,.32)
    c.paint(.8*sat(a*1.47)*tear(flow,noise(u*.38,v*.33,1),.21),grey(17+25*(1-a)))
    # Low collision, collapsing jet on the right, a shorter counter-jet to the left.
    for sign,slope,reach in [(1,.62,63),(-1,.42,41)]:
        z=(x-127)*sign/reach
        q=(205-y-z*reach*slope*(1.34-.5*z)*hit)/(12+19*hit)+.52
        tong=ink('line',z,q,.43)
        c.paint(hit*tong**.61,grey(16))
        if sign==1:
            broken=ink('wing',z*1.12,.73-(204-y)/(18+29*hit)-.54*z+.32*hit,.54)
            c.paint(hit*.6*broken,grey(24))
    core=ink('drop',(x-126-.21*(208-y))/(39+29*age)+.5,1-(207-y)/(5+31*hit),.74)
    c.paint(hit*sat(1.7*core),grey(17))
    for i in range(16):
        rng=np.random.default_rng(145+i)
        born=rng.uniform(-.024,.023)
        s=(age-born)/rng.uniform(.28,.48)
        if 0<s<1:
            vx=rng.uniform(19,103)*(-1 if i%3==1 else 1)
            height=rng.uniform(14,56)
            X=126+vx*s
            Y=206-4*height*s*(1-s)+rng.uniform(-6,6)*s
            d=rng.uniform(3.6,8.7)*(1-.4*s)
            fleck(c,'dot' if i%3 else 'chip0',X,Y,d,d*(1+.42*abs(.5-s)),.4,.97,grey(16),fade=gate(s,.18,.69))
    # Gather and stretch from a fine filament. Impact lies between samples 0 and 1.
    f=(t+.652)%1
    if f<.71:
        grow=smooth(0,.25,f)
        contact=smooth(.635,.70,f)
        tip=drop_tip(f)
        height=(29+38*grow+5*sin(f*7))*(1-.41*contact)
        w=(15+14*grow)*(1+.52*contact)
        x,y=c.coords()
        v=1-(tip-y)/height
        u=(x-126-1.8*sin(f*7)-1.5*np.sin(4*v+3*f))/w+.50
        a=ink('drop',u,v)
        body=gate(f/.71,.32,.925)*smooth(8,31,y)
        c.paint(sat(a*1.52)*body,grey(89-83*a))
        fibre=ink('line',1-v,(u-.22)*2.9+.5,1)
        c.paint(fibre*body*.62,grey(153))
        if .23<f<.68:
            fleck(c,'dot',126.5,tip-height*.81,4.3,6.4,0,gate((f-.23)/.45),grey(19))

@effect('wind-lines',12,3,4.8,(.5,.53),512)
def wind(c,t):
    x,y=c.coords()
    edge=smooth(9,59,x)*smooth(503,448,x)
    for j,(y0,offset,length,bend,w,opacity) in enumerate([
        (80,.59,497,22,22,.62),(95,.76,391,22,15,.48),
        (152,.095,484,-14,25,.74),(169,.285,325,-11,14,.55),(186,.923,282,-9,10,.46)]):
        a=(t+offset)%1
        k=tau*a
        u=(x-256-340*(a-.5))/length+.5
        curve=y0+(.44-x/512)*42+bend*np.sin(x/137-1.7*a)+5*sin(k)
        v=(y-curve)/w
        streak=ink('line',1-u,v+.5,.79)
        hair=ink('line',1-u,v+.37,.8)
        dry=ink('veil',1-u,v*.55+.5,.53)
        n=current(x/322,y/196,tau*t)
        power=tear(gate(a,.32,.65),n,.13)*edge*opacity
        c.paint(power*sat(hair*1.32+.24*dry),grey(53))
        c.paint(power*sat(streak*1.38+.22*dry),grey(227))

@effect('birds-far',12,2,6.7)
def birds(c,t):
    # A flock flying away. Shoulder, wrist and primary tips move at successively later phases.
    for i,(cx,cy,w,phase) in enumerate([(167,83,42,.40),(199,138,52,.75),(80,126,78,.04)]):
        k=(t+phase)*tau
        x0=cx+3*sin(k-.25)
        y0=cy+2.2*cos(k-.62)
        x,y=c.coords(x0-w*.68,y0-w*.57,w*1.36,w*1.14)
        bank=[-.13,.17,-.096][i]+.084*sin(k)
        X=((x-x0)*cos(bank)+(y-y0)*sin(bank))/w
        Y=((y-y0)*cos(bank)-(x-x0)*sin(bank))/w
        tone=[21,26,14][i]
        for side in (-1,1):
            q=k+.062*side
            reach=(.48-.063*cos(q-.4)**2)*(1+side*.068)
            s=side*X/reach
            wrist=-.074-.076*cos(q+.29)
            tip=-.052-.252*cos(q-.42)
            center=2*(1-s)*s*(1.88*wrist-.4*tip)+s*s*tip
            # Follow the wrist with a curved, splitting end. Sample along the painted wing's arc.
            path=.78-1.19*s+.49*s*s
            A=ink('wing',s,(Y-center)/.31+path,.58)
            rim=ink('wing',s,(Y-center)/.31+path+.08,.55)
            c.paint(sat(rim*1.7)*.49,grey(121))
            c.paint(sat(A*1.72)*.97,grey(tone+6*(1-A)))
        feather=ink('chip2',X/.166+.51,Y/.148+.53,.76)
        body=ink('drop',X/.103+.5,1-(Y+.067)/.201,.67)
        c.paint(sat(body*1.6+feather*2.3),grey(tone))

def render(name,f):
    settings=effects[name]
    ss=2 if settings['width']>256 or name in ('lamp-flame','lead-steam') else 3
    canvas=Canvas(settings['width'],settings['height'],ss)
    painters[name](canvas,f/settings['frames'])
    return canvas.finish()

def export(name):
    s=effects[name]
    w,h=s['width'],s['height']
    im=Image.new('RGBA',(4*w,s['rows']*h))
    for f in range(s['frames']):
        try:
            cell=render(name,f)
        except ValueError as err:
            raise ValueError(f'{name} frame {f}: {err}') from err
        im.paste(cell,(f%4*w,f//4*h))
    for idx in range(s['frames'],4*s['rows']):
        x,y=idx%4*w,idx//4*h
        unused=im.crop((x,y-h,x+w,y))
        unused.putalpha(0)
        im.paste(unused,(x,y))
    im.save(OUT/s['file'],compress_level=6)
    print('painted',name,flush=True)

def read_sheets():
    result={}
    for name,s in effects.items():
        w,h=s['width'],s['height']
        sheet=Image.open(OUT/s['file'])
        assert sheet.size==(4*w,s['rows']*h) and sheet.mode=='RGBA'
        result[name]=[sheet.crop((i%4*w,i//4*h,(i%4+1)*w,(i//4+1)*h)) for i in range(s['frames'])]
    return result

def compile_pngs(names):
    for n in names:
        export(n)
    (OUT/'effects.json').write_text(json.dumps(effects,indent=2)+'\n')

# Ground, print and film
@lru_cache(None)
def stone(dark):
    x,y=np.meshgrid(np.arange(512,dtype='f')/512,np.arange(512,dtype='f')/512)
    grain=np.random.default_rng(388).normal(0,2.7,x.shape)
    a=noise(x,y,1)
    b=noise(x*4,y*3,3)
    dry=noise(x+2*y,y*3,4)
    tone=(41 if dark else 184)+a*6+b*3+dry*4+grain
    for i in range(10):
        u=(x+.742*i)%1
        v=((y+.28*(u-.5)+.187*i)%1-.5)*7
        tone-=ink('line',u,v+.49,.46)*7
    return Image.fromarray(np.stack((tone+3,tone+1,tone-4),axis=-1).clip(0,255).astype('uint8'))

def ground(w,h,dark):
    return stone(dark).resize((w,h),Image.Resampling.LANCZOS)

def atop(bg,im,x,y,width=None,anchor=(.5,.5)):
    if width:
        im=im.resize((width,round(width*im.height/im.width)),Image.Resampling.LANCZOS)
    bg.paste(im,(round(x-im.width*anchor[0]),round(y-im.height*anchor[1])),im)

def stages(n):
    return [0,1,3,7] if n=='drip' else [round(effects[n]['frames']*k/4) for k in range(4)]

def display_width(n,w,h):
    # Use the negative space inside the cells as a matte in the previews.
    return min(w,round(h*{'mist-low':1.92,'wind-lines':2,'mist-wisp':2,'birds-far':1.42}.get(n,1)))

def stills(frames):
    for dark in (False,True):
        w,h=440,207
        page=Image.new('RGB',(w*4,h*6))
        for i,(n,seq) in enumerate(frames.items()):
            for j,f in enumerate(stages(n)[::2]):
                bg=ground(w,h,dark)
                atop(bg,seq[f],w/2,h*(.335 if n=='mist-low' else .5),display_width(n,w,h))
                page.paste(bg,(w*(2*(i%2)+j),h*(i//2)))
        page.save(QA/('dark.jpg' if dark else 'light.jpg'),quality=95)
    stage=Image.new('RGB',(1920,1620))
    for i,(scene,layout) in enumerate([
        ('1',[('mist-low',598,382,489),('lamp-flame',385,246,69),('paper-scraps',636,351,160)]),
        ('2',[('birds-far',686,137,210),('mist-wisp',610,246,354),('ash',318,254,281)]),
        ('3',[('mist-low',386,413,655),('wind-lines',667,275,475)]),
        ('4',[('paper-scraps',631,376,249),('drip',738,471,124),('mist-wisp',268,373,328)]),
        ('5',[('lead-steam',174,376,238),('spark-drift',201,353,191),('dust-light',643,195,331)]),
        ('ink-a',[('birds-far',476,49,152),('mist-low',569,418,547),('water-ring',591,476,120),
                  ('spark-drift',826,334,85),('lamp-flame',829,345,32)])]):
        game=Image.open('refs/'+scene+'.jpg').resize((960,540),Image.Resampling.LANCZOS)
        for n,x,y,size in layout:
            fg=frames[n][(3*i+1)%len(frames[n])]
            if n=='water-ring':
                fg=fg.resize((size,round(size*.23)),Image.Resampling.LANCZOS)
            atop(game,fg,x,y,size,effects[n]['anchor'])
        stage.paste(game,(i%2*960,i//2*540))
    stage.save(QA/'game.jpg',quality=94)

def filmstrip(frames):
    # Inspect end/start joins and the measured change in premultiplied pigment, not hidden RGB.
    metrics={}
    for page in range(3):
        w,h=185,143
        contact=Image.new('RGB',(8*w,h*8))
        for j,(n,seq) in enumerate(list(frames.items())[page*4:page*4+4]):
            order=list(range(-2,6))
            a=np.array([np.array(im) for im in seq],dtype='f')/255
            a[...,:3]*=a[...,3:]
            diff=np.abs(a-np.roll(a,1,axis=0))
            weight=a[:,:,:,3].sum((1,2))
            delta=diff.sum((1,2,3))
            metrics[n]={'coverage':weight.round(1).tolist(),'delta':delta.round(1).tolist()}
            print('%-14s mass %4.0f..%4.0f  step max %4.1f%%  seam / mean %.2f  max / mean %.2f'%
                  (n,weight.min(),weight.max(),100*np.abs(weight-np.roll(weight,1)).max()/weight.mean(),
                   delta[0]/delta.mean(),delta.max()/delta.mean()))
            for i,f in enumerate(order):
                bg=ground(w,h,n not in ('ash','birds-far','drip','paper-scraps'))
                size=display_width(n,w,h)
                yc=h*(.345 if n=='mist-low' else .5)
                atop(bg,seq[f],w*.5,yc,size)
                contact.paste(bg,(i*w,2*j*h))
                back=Image.new('RGB',(w,h),(16,15,14))
                delta_im=Image.fromarray((diff[f].max(axis=2)*410).clip(0,255).astype('uint8'))
                white=Image.new('RGBA',delta_im.size,(223,218,209,255))
                white.putalpha(delta_im)
                atop(back,white,w*.5,yc,size)
                contact.paste(back,(i*w,(2*j+1)*h))
        contact.save(QA/f'motion{page+1}.jpg',quality=95)
    (QA/'steps.json').write_text(json.dumps(metrics,indent=2))

PARCHMENT, SOOT, ASH, GOLD = '#eee7d9','#161513','#b4ada0','#dfac69'

@lru_cache(None)
def font(px,mono=False):
    candidates = ['/System/Library/Fonts/Menlo.ttc','DejaVuSansMono.ttf','Consola.ttf'] if mono else [
        '/System/Library/Fonts/Supplemental/Athelas.ttc','DejaVuSerif.ttf','Georgia.ttf']
    for file in candidates:
        try:
            return ImageFont.truetype(file,px)
        except OSError:
            continue
    return ImageFont.load_default(size=px)

def heading(im,frames,scale,caption):
    d=ImageDraw.Draw(im)
    L=round(24*scale)
    y=round(37*scale)
    atop(im,frames['lamp-flame'][0],round(L+11*scale),y,round(54*scale))
    d.text((round(L+36*scale),y-2),'Lighter Than the Dead',font=font(round(34*scale)),fill=PARCHMENT,anchor='lm')
    d.text((im.width-L,y),caption,font=font(round(12*scale),True),fill=ASH,anchor='rm')
    d.line((L,y*2-2,im.width-L,y*2-2),fill='#5a544a',width=1)

def print_sheet(frames):
    width=1840
    step=243
    page=Image.new('RGB',(width,145+12*step),SOOT)
    d=ImageDraw.Draw(page)
    heading(page,frames,1.5,'SCENE EFFECTS    /    FOUR MOMENTS PER LOOP')
    w,h=378,231
    for row,(name,seq) in enumerate(frames.items()):
        y=128+row*step
        g=effects[name]
        d.text((36,y+55),f'{row+1:02d}',fill=GOLD,font=font(17,True))
        d.text((34,y+83),name,fill=PARCHMENT,font=font(36))
        d.text((36,y+144),f"{g['frames']} frames   {g['seconds']} s",fill=ASH,font=font(16,True))
        d.text((36,y+173),f"{g['width']} × {g['height']} px",fill=ASH,font=font(15,True))
        if row:
            d.line((37,y-7,235,y-7),fill='#383531')
        for j,f in enumerate(stages(name)):
            dark=(j>=2) if name not in ('lamp-flame','mist-wisp','water-ring','dust-light','spark-drift') else (j<2)
            if name in ('birds-far','drip'):
                dark=False
            if name in ('dust-light','spark-drift'):
                dark=True
            bg=ground(w,h,dark)
            atop(bg,seq[f],w/2,h*(.337 if name=='mist-low' else .5),display_width(name,w,h))
            ImageDraw.Draw(bg).text((14,h-12),f'{f+1:02d}',fill=ASH if dark else '#524f48',
                                    font=font(15,True),anchor='lb')
            page.paste(bg,(271+j*(w+6),y))
    page.save(OUT/'sheet.jpg',quality=95,subsampling=0)

# Preview interpolation uses only the painted frames. Align moving islands of pigment
# before mixing their exposures so the falling drop and individual flecks stay single.
def track_paint(frames):
    paths={}
    for name,fn in [('paper-scraps',paper_paths),('ash',ash_paths),('spark-drift',spark_paths)]:
        seq=frames[name]
        points=np.array([list(fn(i/len(seq))) for i in range(len(seq))])[:,:,:2]
        paths[name]=[]
        for i,frame in enumerate(seq):
            centers=points[i]
            y,x=np.nonzero(np.asarray(frame)[...,3])
            weights=(x[:,None]+.5-centers[:,0])**2+(y[:,None]+.5-centers[:,1])**2
            labels=weights.argmin(1)
            boxes=[]
            for j in np.unique(labels):
                X,Y=x[labels==j],y[labels==j]
                bounds=[int(X.min()),int(Y.min()),int(X.max()+1),int(Y.max()+1)]
                ids=[j]
                # A pair of marks crossing in projection has to share one translation.
                k=0
                while k<len(boxes):
                    (l,t,r,b),others=boxes[k]
                    u,v,R,B=bounds
                    if not (r<u or R<l or b<v or B<t):
                        bounds=[min(l,u),min(t,v),max(r,R),max(b,B)]
                        ids+=others
                        boxes.pop(k)
                        k=0
                    else:
                        k+=1
                boxes.append((bounds,ids))
            parts=[]
            for bounds,ids in boxes:
                def travel(step):
                    delta=points[(i+step)%len(seq),ids]-centers[ids]
                    delta[np.abs(delta)>45]=0  # spent particles have left the field
                    return delta.mean(axis=0).round(2).tolist()
                parts.append(bounds+travel(1)+travel(-1))
            paths[name].append(parts)
    paths['drip']=[]
    tip=[round(drop_tip(f),2) if f<.71 else None for f in ((i/10+.652)%1 for i in range(10))]
    for i,y in enumerate(tip):
        if y is None:
            paths['drip'].append([])
        else:
            cut=200 if i==0 else 130 if i<8 else 175
            paths['drip'].append([[0,0,256,cut,0,(tip[(i+1)%10] or y)-y,0,(tip[i-1] or y)-y],
                                  [0,cut,256,256,0,0,0,0]])
    return paths

def aligned(frame,parts,distance,reverse=False):
    if not parts or distance<.0001:
        return frame
    stage=Image.new('RGBA',frame.size)
    for rect in parts:
        l,t,r,b=rect[:4]
        dx,dy=rect[6:] if reverse else rect[4:6]
        stage.alpha_composite(frame.crop((l,t,r,b)),(l+round(dx*distance),t+round(dy*distance)))
    return stage

def transition(name):
    return .45 if name=='water-ring' else 1.

@lru_cache(None)
def movie_ground(dark):
    return ground(200,199,dark)

def pair(name,frame):
    w,h=200,199
    twin=Image.new('RGB',(2*w,h))
    for dark in (0,1):
        bg=movie_ground(dark).copy()
        atop(bg,frame,w/2,h*(.405 if name=='mist-low' else .5),display_width(name,w,h))
        twin.paste(bg,(w*dark,0))
    return twin

def movie(frames,paths):
    fps=30
    width,height=1280,1064
    board=Image.new('RGB',(width,height),SOOT)
    d=ImageDraw.Draw(board)
    heading(board,frames,1,'SCENE EFFECTS    /    LIGHT AND DARK STONE')
    w=200
    stamps=[]
    for i,(name,seq) in enumerate(frames.items()):
        g=effects[name]
        X,Y=24+i%3*416,81+i//3*243
        d.text((X,Y+16),f"{i+1:02d}",font=font(12,True),fill=GOLD,anchor='lm')
        d.text((X+25,Y+14),name,font=font(22),fill=PARCHMENT,anchor='lm')
        d.text((X+w*2,Y+16),f"{g['frames']} F   {g['seconds']} s",font=font(12,True),fill=ASH,anchor='rm')
        panels=[pair(name,frame) for frame in seq]
        stamps.append(((X,Y+34),g['seconds'],transition(name),panels,name))
    @lru_cache(maxsize=640)
    def move(name,ix,m):
        seq=frames[name]
        j=(ix+1)%len(seq)
        left=aligned(seq[ix],paths[name][ix],m)
        right=aligned(seq[j],paths[name][j],1-m,True)
        return Image.blend(pair(name,left),pair(name,right),m)
    cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pixel_format','rgb24',
         '-video_size',f'{width}x{height}','-framerate',str(fps),'-i','pipe:0','-an',
         '-c:v','libx264','-preset','fast','-crf','14','-pix_fmt','yuv420p','-movflags','+faststart',
         str(OUT/'preview.mp4')]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as ff:
        for k in range(fps*20):
            for pos,seconds,dissolve,panels,name in stamps:
                f=(k/fps/seconds%1)*len(panels)
                ix=int(f)
                m=max(0,1+(f-ix-1)/dissolve)
                plate=panels[ix]
                if name in paths and m>0:
                    plate=move(name,ix,round(m,5))
                elif m>0:
                    plate=Image.blend(plate,panels[(ix+1)%len(panels)],m)
                board.paste(plate,pos)
            ff.stdin.write(board.tobytes())
        ff.stdin.close()
        if ff.wait():
            raise RuntimeError('ffmpeg failed')

def player(paths):
    def data(bg):
        stream=io.BytesIO()
        bg.save(stream,format='JPEG',quality=93)
        return 'data:image/jpeg;base64,'+base64.b64encode(stream.getvalue()).decode()
    html=(SRC/'player.html').read_text().replace('__EFFECTS__',json.dumps(effects))
    html=html.replace('__MIX__',json.dumps({n:transition(n) for n in effects}))
    html=html.replace('__PATHS__',json.dumps(paths,separators=(',',':')))
    html=html.replace('__DAY__',data(stone(0))).replace('__NIGHT__',data(stone(1)))
    (OUT/'preview.html').write_text(html)

def verify(frames):
    for name,seq in frames.items():
        s=effects[name]
        assert len(seq)==s['frames']
        for i,im in enumerate(seq):
            a=np.asarray(im)
            x,y,r,b=im.getchannel('A').getbbox()
            assert min(x,y,im.width-r,im.height-b)>=6, (name,i)
            assert (a[...,:3].max(axis=-1)>0).all(), (name,i,'empty RGB')
            assert im.tobytes()!=seq[i-1].tobytes(), (name,i,'duplicate')
        # Check the sheet was cropped and padded correctly even on incomplete rows.
        with Image.open(OUT/s['file']) as sheet:
            if len(seq)%4:
                blank=sheet.crop((s['width']*(len(seq)%4),sheet.height-s['height'],*sheet.size))
                assert blank.getchannel('A').getbbox() is None
    print('Verified',sum(map(len,frames.values())),'frames, gutters, padding and transparent RGB')

def main(args):
    names=[s for s in args if not s.startswith('--')]
    if '--proof' not in args:
        compile_pngs(names or list(effects))
    frames=read_sheets()
    verify(frames)
    stills(frames)
    filmstrip(frames)
    print_sheet(frames)
    paths=track_paint(frames)
    player(paths)
    (OUT/'notes.md').write_text((SRC/'notes.md').read_text())
    if '--quick' not in args:
        movie(frames,paths)

if __name__=='__main__':
    main(sys.argv[1:])
