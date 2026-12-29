#!/usr/bin/env python3
"""Offline flipbook renderer. Run python3 make.py, optionally with effect names."""
import os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import json, math, sys, time, base64, io
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
from functools import lru_cache
from math import sin,cos,pi,exp,sqrt,tau
from concurrent.futures import ProcessPoolExecutor

OUT = Path('out')
WORK = Path('work')
OUT.mkdir(exist_ok=True)
WORK.mkdir(exist_ok=True)
META = {}
def spec(name, n, sec, size, anchor=(.5,.87), loop=False, w=512, face="camera", blend="normal"):
    META[name] = dict(file=name+'.png',columns=4,rows=(n+3)//4,frames=n,width=w,height=w,
                      seconds=sec,loop=loop,anchor=list(anchor),size=size,faces=face,blend=blend)
spec('blast',20,1.6,4.5,(.5,.84))
spec('blast-ground',12,.8,5.4,(.5,.5),face='ground')
spec('blast-shards',12,.8,4.5,(.5,.84))
spec('smoke-start',16,1.5,3.2,(.5,.845))
spec('smoke-loop',16,4,3.2,(.5,.845),True)
spec('smoke-end',14,2,3.2,(.5,.845))
spec('stun',10,.5,3.0,(.5,.5))
spec('stun-veil',16,3,1,(.5,.5))
spec('bottle-burst',14,.8,2.5,(.5,.81))
spec('fire-floor',16,1.6,1.21,loop=True)
spec('fire-end',12,1.2,1.21,w=256)
spec('fire-hand',12,1,.20,loop=True,w=256)
spec('drill-sparks',12,.8,1.15,(.12,.19),True,256)
spec('drill-smoke',16,3,.92,(.49,.90),True,256)
spec('cutter-sparks',10,.8,1.3,(.16,.26),False,256)
spec('vault-opens',16,2.4,4.8,(.5,.86))
spec('gold-dust',16,5,2.4,(.5,.5),True,256)
spec('barrel-burn',16,1.8,1.17,loop=True,w=256)

rng=np.random.default_rng
F=np.float32
def sat(a):return np.clip(a,0,1)
def smooth(l,r,x):
    q=sat((x-l)/(r-l))
    return q*q*(3-2*q)
def vec(v):return np.array(v,F)
def area(w):return np.zeros((w,w,4),F)
def mix(a,b,t):return a+(b-a)*t
@lru_cache(None)
def grid(w):
    y,x=(np.indices((w,w),dtype=F)+.5)/w
    return x,y
def resize(a,w,h=None):
    return np.asarray(Image.fromarray(a).resize((w,h or w),Image.Resampling.BICUBIC))
def tex(a,x,y):
    h,w=a.shape
    x=x*w; y=y*h
    i=np.floor(x).astype(np.int32); j=np.floor(y).astype(np.int32)
    u=x-i.astype(F);v=y-j.astype(F)
    i%=w; j%=h
    ix=(i+1)%w; jx=(j+1)%h
    return mix(mix(a[j,i],a[j,ix],u),mix(a[jx,i],a[jx,ix],u),v)
def noiseplane(r,w,k):
    z=r.standard_normal((k,k),dtype=F)
    return np.asarray(Image.fromarray(np.pad(z,2,'wrap')).resize(
        (w,w),Image.Resampling.BICUBIC,box=(2.,2.,k+2.,k+2.)))
@lru_cache(80)
def fb(seed,w=512,k=5,fall=.55):
    r=rng(seed); a=np.zeros((w,w),F); amp=1.
    while k<=w:
        a+=amp*noiseplane(r,w,k)
        amp*=fall;k*=2
    return (a-a.mean())/a.std()
def over(dst,c,a):
    a=sat(a)
    dst*=1-a[...,None]
    dst[:,:,:3]+=c*a[...,None]
    dst[:,:,3]+=a
def atop(dst,src):
    dst*=1-src[:,:,3:]
    dst+=src
def warp(src,u,v):
    return np.stack([tex(src[:,:,k],u,v) for k in range(4)],-1)
def rgba(canvas):
    a=sat(canvas[:,:,3:])
    return np.uint8(np.clip(np.concatenate((canvas[:,:,:3]/np.maximum(.00001,a),255*a),2)+.5,0,255))

# Volumetric brushes. Slice toward the back of a 3-D noise lattice. The
# optical depth seen from the sun is shifted by two pixels per depth sample.
def volume(seed):
    path=WORK/f'plume3-{seed}.npy'
    if path.exists():return
    w=272; depth=100
    r=rng(294+seed)
    x,y=grid(w)
    layers={}
    def field(k,z):
        iz=z*k; lo=int(iz); f=iz-lo
        if k not in layers:layers[k]=[noiseplane(r,w,k) for j in range(4)]+[0]
        bank=layers[k]
        while bank[-1]<lo:
            bank[:4]=bank[1:4]+[noiseplane(r,w,k)]
            bank[-1]+=1
        a,b,c,d=bank[:4]
        return b+f*.5*(c-a+f*(2*a-5*b+4*c-d+f*(3*(b-c)+d-a)))
    dx=fb(seed+812,w,4,.52);dy=fb(seed+235,w,5,.52)
    high=fb(seed+552,w,13,.61)
    sunlight=np.zeros_like(x); trans=np.ones_like(x); light=np.zeros_like(x)
    for j in range(depth):
        z=(j+.5)/depth
        f=field(4,z); g=field(7,z); h=field(14,z)
        turbulence=field(26,z)*.57+field(48,z)*.38+field(90,z)*.26+field(180,z)*.16
        u=x+.038*(dx+g*.5)+.017*turbulence
        v=y+.039*(dy+h*.45)+.015*high
        d=np.sqrt(((x-.5)*2)**2+((y-.49)*2)**2+((z-.5)*2.2)**2)
        grain=tex(f+.62*g+.44*h+.48*turbulence,u,v)
        rho=(.71-d)+.146*grain+.049*turbulence+.025*high
        cutoff=smooth(1,.77,d)
        den=(.045*smooth(-.13,.21,rho)+.60*smooth(-.03,.48,rho)**1.45)*cutoff
        sunlight=np.roll(sunlight,(2,2),(0,1))
        key=np.exp(-.68*sunlight)
        bounce=np.exp(-.095*sunlight)
        value=(key*.56+bounce*.32+.11+.19*(.5-y)+.095*(.5-x))
        sunlight+=den
        part=trans*(1-np.exp(-den))
        light+=value*part
        trans-=part
    a=sat(1-trans)
    light=light/np.maximum(a,.00001)+.014*high
    temp=path.with_suffix('.tmp')
    with temp.open('wb') as file:np.save(file,np.stack([light,a],0))
    temp.replace(path)
@lru_cache(None)
def plume(k):
    return np.load(WORK/f'plume3-{k%10}.npy')
ASH=((67,73,79),(229,226,211))
SOIL=((34,26,24),(148,113,81))
SAND=((88,59,42),(222,185,139))
FOG=((46,61,68),(185,201,201))
SOOT=((25,21,21),(104,89,76))
def puff(can,k,cx,cy,rx,ry,colors,opa=1,ang=0,shine=1,tear=0):
    """Transform extinction and light. The local x axis can be reversed."""
    w=len(can)
    cs,sn=cos(ang),sin(ang)
    ww,hh=abs(rx*cs)+abs(ry*sn),abs(rx*sn)+abs(ry*cs)
    x1=max(0,int((cx-ww)*w));x2=min(w,int((cx+ww)*w)+1)
    y1=max(0,int((cy-hh)*w));y2=min(w,int((cy+hh)*w)+1)
    if x2<=x1 or y2<=y1 or rx==0 or ry==0 or opa<=0:return
    sl=np.s_[y1:y2,x1:x2]
    x,y=grid(w)
    dx=x[sl]-cx;dy=y[sl]-cy
    u=sat(.5+(dx*cs+dy*sn)/(.000001+2*rx))
    v=sat(.5+(dy*cs-dx*sn)/(.000001+2*ry))
    l,a=plume(k)
    t=tex(l,u,v)
    alpha=tex(a,u,v)
    if tear>0:
        alpha*=smooth(tear*3.4-3,tear*3.4-.5,tex(fb(212+k%10,256,6,.7),u,v))
    c=mix(vec(colors[0]),vec(colors[1]),sat(t*shine)[...,None])
    over(can[sl],c,alpha*opa)

def smoke(name,t,w):
    # The entry and exit poses meet the periodic surface at phase zero.
    start=name=='smoke-start';end=name=='smoke-end'
    grow=1-(1-t)**2.45*.78 if start else 1
    age=t if end else 0
    a=tau*((t-1)*.34 if start else t*.46 if end else t)
    x,y=grid(w);can=area(w);r=rng(981)
    mass=[(0,.5,.52,.44,.44,1), (6,.39,.57,.348,.35,1),(4,.65,.56,.31,.345,1),
          (7,.41,.369,.307,.305,1),(1,.63,.364,.285,.295,1),
          (2,.28,.631,.238,.28,1),(5,.72,.68,.247,.236,1),
          (8,.48,.674,.329,.275,1),(9,.7,.48,.24,.22,.91),
          (3,.284,.435,.235,.226,.88),(6,.459,.45,.293,.278,.85),
          (4,.59,.589,.274,.291,.84),(1,.49,.76,.224,.173,.81)]
    for j in range(12):
        th=j*tau/12
        mass.append((r.integers(10),.5+.329*cos(th),.532+.313*sin(th),
                     r.uniform(.095,.172),r.uniform(.103,.169),r.uniform(.25,.57)))
    for i,(k,cx,cy,rx,ry,alpha) in enumerate(mass):
        p=a+r.uniform(0,tau)
        cx+=.025*cos(p)*sin(i+1)
        cy+=.026*sin(p)
        h=(.91-cy)/.88
        # Individual rolls rise, shear and separate when the charge runs out.
        cx=.5+(cx-.5)*grow**.85+.093*(1-grow)*sin(i*7)+age*(.08*h+.11*sin(i*4))
        cy=.89+(cy-.89)*grow-age*(.06+.115*r.random())*(1.24-h)
        scale=grow**(.6+.43*r.random())*(1+.064*sin(p+.6))
        light=.52+.6*h+.045*sin(p+3)
        puff(can,k,cx,cy,rx*scale*(1+age*.42),ry*scale*(1-age*.41),
             ASH,alpha*(1-.47*age),.16*sin(p-1)+age*.5*cos(i),light,age*.84)
    # Advect a second band of detail across all the volumes, then break
    # up the optical depth with a rising, stretched erosion map.
    u=x+.021*(fb(24,w,5)*cos(a)+fb(25,w,6)*sin(a))
    v=y+.019*(fb(26,w,6)*sin(a)+fb(27,w,5)*cos(a))
    can=warp(can,sat(u-.5/w),sat(v-.5/w))
    shade=sat(.2+.65*y+.37*x+.07*fb(35,w)+.067*fb(42,w)*sin(a))
    can[:,:,:3]*=(1.17-.34*shade[...,None])
    # Backfill the shadowed foot. At 1 m spacing each tile has an opaque
    # 1.02 x 1.84 m overlap region, even with unrelated animation phases.
    if grow>.22:
        xc=np.abs(x-.5)/grow
        yc=(y-.845)/grow
        cap=smooth(.291,.16,xc)*smooth(-.685,-.575,yc)*smooth(.078,0,yc)
        fill=(1-sat(can[:,:,3]))*cap*smooth(.22,.68,grow)
        can[:,:,:3]+=fill[...,None]*vec([101,107,109])
        can[:,:,3]+=fill
    if age:
        er=tex(fb(487,w,6,.65),x-.103*age+.045*fb(9,w),y+.154*age)
        dist=np.sqrt((x-.5)**2+(y-.51)**2)
        cut=er-.99*(dist/.4)**2
        can*=(smooth(-5.25+age**1.47*7.15,-2.5+age**1.47*7.15,cut)*(1-smooth(.65,1,age)))[...,None]
    return can

def blast(t,w):
    can=area(w);r=rng(499)
    x,y=grid(w);side=1-exp(-8*(t+.05));lift=1-exp(-4*(t+.083))
    decay=smooth(.24,1.02,t)
    # Broad rolling foot, narrow ejection cones, then a slower hot crown.
    for i in range(13):
        dx=r.uniform(-.34,.34); rad=r.uniform(.084,.16)
        puff(can,i,.5+dx*side,.837-r.uniform(.015,.069)*side-.06*t,rad*side+0.047,.045+rad*.32*side,
             SAND,(.89-.29*abs(dx))*(1-smooth(.1,.73,t)),dx*.12,.91,t*1.4)
    for j in range(23):
        th=r.uniform(-1.33,1.33); reach=r.uniform(.39,.553)*(1-exp(-17*(t+.069)))
        dx=sin(th)*reach*.786;dy=-cos(th)*reach*1.32
        for i,s in enumerate([.91,.66,.4]):
            d=r.uniform(.012,.03)*(1.2-i*.08)+.09*t
            puff(can,j+i,.5+s*dx,.828+s*dy+.46*t*t,d,.206*reach+.02+.072*t,
                 SAND if j%3==1 else SOIL,.88*(1-smooth(.04,.37,t)),th,.9,t*2)
    # Offset cores of the plume compacted at the base.
    for i in range(21):
        h=(i//3)/6
        dx=(i%3-1)*(.081+.073*h)+r.uniform(-.048,.048)
        rad=r.uniform(.138,.216)*(.74+.37*h)
        spread=.52+.52*lift
        px=.5+dx*spread+.067*h*t+.089*t*sin(17*i)
        py=.817-(.048+h*.43)*lift-.116*t+r.uniform(-.044,.036)*lift
        alpha=(1-.26*h)*(1-.64*decay)
        puff(can,i,px,py,rad*spread*(1+.32*t),rad*spread*(1+.29*t),
             SOIL,alpha,.76*sin(i*9)*t+.16*sin(i),.49+.46*h,decay*.93)
    # Fragments of a darker leading column, then the single orange ignition.
    for j in range(8):
        p=r.uniform(-.16,.16)
        puff(can,3+j,.5+p*side+.13*t,.82-r.uniform(.12,.51)*lift-.074*t,
             (.08+.06*t)*spread,(.106+.09*t)*spread,SOOT,.7*(1-.9*decay),
             .42*sin(j)+t*.6,.84,decay)
    if t==0:
        for i in range(7):
            px=.5+r.uniform(-.083,.083)
            puff(can,i,px,.795-r.uniform(.016,.139),.048+r.random()*.06,.065+r.random()*.041,
                 ((105,34,12),(245,95,14)),.95,r.uniform(-1,1))
        puff(can,7,.494,.751,.102,.081,((173,45,8),(253,133,27)),.94,-.32)
        # Heat from the orange pocket is absorbed by moving clumps of soil.
        heat=np.exp(-((x-.492)/.132)**2-((y-.743)/.094)**2)
        folds=fb(423,w,18,.68)
        tint=sat(.67+.35*folds+.19*fb(326,w,61))
        can[:,:,:3]*=1-.33*(heat*tint)[...,None]
        can[:,:,:3]+=vec([58,26,4])*(heat*can[:,:,3]*(1-tint))[...,None]
    for i in range(9):
        dx=r.uniform(-.22,.22)
        puff(can,i,.5+dx*(.64+.49*side),.833-r.uniform(.004,.124)-t*.065,
             .108+.025*t,.044+.082*side,SOIL,.8*(1-smooth(.17,.79,t)),dx*1.92,.63,t)
    if t==0:
        reflected=np.exp(-((x-.5)/.126)**2-((y-.761)/.103)**2)
        can[:,:,:3]+=vec([38,10,1])*(reflected*can[:,:,3]*sat(.7+.27*fb(92,w,12)))[...,None]
    u=x+.0058*tex(fb(59,w,9),x-.04*t,y+.13*t)
    v=y+.0067*tex(fb(60,w,8),x-.04*t,y+.13*t)
    can=warp(can,sat(u-.5/w),sat(v-.5/w))
    if decay:
        er=tex(fb(12,w,9,.7),u-.1*t,v+.17*t)
        can*=(smooth(4.9*decay-4.8,4.9*decay-1.7,er)*(1-smooth(.73,1,t)))[...,None]
    # Fine grains at the ballistic tips travel ahead of the gas.
    r=rng(842)
    for j in range(440):
        th=r.uniform(-1.41,1.41)
        speed=r.uniform(.34,.66)
        age=t+r.uniform(.052,.101)
        travel=speed*(1-exp(-9.4*age))
        px=.5+.76*travel*sin(th)
        py=.827-travel*cos(th)*1.08+2.79*age*age
        val=(1-smooth(.847,.89,py))*(1-smooth(.1,.47,age))
        dot(can,px,py,r.uniform(.00062,.0039),[47,33,23] if j%4 else [192,142,91],val,.85+r.uniform(0,.73))
    debris(can,t*1.6,4.5,'blast')
    return can

def pressure(t,w,stun):
    can=area(w);x,y=grid(w);r=rng(547)
    dx=x-.5;dy=y-.5
    dist=np.hypot(dx,dy)
    p=(1-(1-t)**(2 if stun else 2.36))
    radius=.109+.31*p if stun else .089+.303*p
    die=1-smooth(.12,1,t)
    q=1/(radius*2.8)
    u=dx*q+.5;v=dy*q+.5
    rough=tex(fb(330,w,10,.7),u,v)
    grit=tex(fb(318,w,20,.72),u+.04*t,v-.07*t)
    curl=tex(fb(51,w),u,v)
    # Soft, slightly trailing body, crenellated front, scattered rolling grit.
    fr=dist-radius+(.002 if stun else .016)*rough+(.003 if stun else .026)*curl
    dr=fr/((.024 if stun else .069)+.036*t)
    path=(.31+.12*grit+.076*curl)*np.exp(-np.abs(dr+.77)*1.25)
    over(can,vec([177,158,131]),path*die)
    for j in range(58 if stun else 94):
        b=tau*(j+r.random())/(58 if stun else 94)
        rad=radius-r.uniform(.005,.068 if not stun else .027)+.013*sin(b*8)
        h=r.uniform(.024,.061)*(.43+.85*p)*(.58 if stun else 1)
        puff(can,j,.5+cos(b)*rad,.5+sin(b)*rad,h*1.22,h*r.uniform(1.01,2.65),SAND,
            die*r.uniform(.36,.94)*(.69 if stun else 1),b+.44*t,.99,t*.79)
    if stun:
        # Compressed dark leading line with a pale, non-emissive back edge.
        over(can,vec([49,41,35]),die*.85*np.exp(-np.abs(fr-.002)*270))
        over(can,vec([201,188,163]),die*.86*np.exp(-np.abs(fr+.003)*243))
        over(can,vec([111,100,83]),die*sat(.51+.29*grit)*np.exp(-np.abs(fr+.017)*181))
        puff(can,6,.5,.5,.097+.083*t,.073+.075*t,SAND,.73*die,0,.83,t)
        over(can,vec([108,60,18]),smooth(.028,.008,dist+.003*grit)*die)
        over(can,vec([229,135,39]),smooth(.014,.009,dist+.001*rough)*die)
    else:
        over(can,vec([116,84,62]),sat(.31+.23*grit)*np.exp(-np.abs(dr)*3.1)*die)
    for i in range(390):
        b=r.uniform(-pi,pi);d=radius*r.uniform(.77,1.13)
        dot(can,.5+d*cos(b),.5+d*sin(b),r.uniform(.00055,.0027),
            (67,49,39) if i%3 else (210,180,139),die*.88)
    return can

def veil(t,w):
    x,y=grid(w);can=area(w)
    m=sin(pi*t)**1.75
    u=x*2-1;v=y*2-1
    radial=np.hypot(u,v)
    n=fb(722,w,3,.39)
    n2=fb(723,w,4,.35)
    edge=radial+.044*n+.034*n2*m
    # Two curtains spilling in from the temples, with a clear point of focus.
    side=np.abs(u+.065*v+.041*n2)
    cloud=.68*smooth(1.12-.95*m,1.59-.65*m,edge)+.23*smooth(.88-.74*m,1.26-.31*m,side)
    a=m*(.05+.87*cloud)
    c=mix(vec([6,12,21]),vec([42,58,73]),sat(.89-.69*edge+.148*n2)[...,None])
    over(can,c,a)
    return can

def dot(can,x,y,rad,c,a,aspect=1,soft=1.6):
    w=len(can)
    if rad<=0 or a<.002:return
    rx=max(.5,w*rad);ry=max(.5,rx*aspect);px=x*w;py=y*w
    x1=max(0,int(px-rx*2.34));y1=max(0,int(py-ry*2.34))
    x2=min(w,math.ceil(px+rx*2.34));y2=min(w,math.ceil(py+ry*2.34))
    if x1>=x2 or y1>=y2:return
    dy,dx=np.ogrid[y1:y2,x1:x2]
    fall=np.exp(-soft*(((dx+.5-px)/rx)**2+((dy+.5-py)/ry)**2))
    over(can[y1:y2,x1:x2],vec(c),fall.astype(F)*a)

def put(can,im,soft=False):
    # Downsample premultiplied colour and coverage separately in floating
    # point. 8-bit premultiplication can turn dim, subpixel chips black.
    w=len(can)
    p=np.asarray(im,dtype=F)
    a=p[:,:,3]/255
    def shrink(v):
        obj=Image.fromarray(v).resize((w,w),Image.Resampling.BILINEAR)
        q=np.asarray(obj)
        if soft:
            # Separable Gaussian, with no intermediate byte conversion.
            weights=np.exp(-.5*(np.arange(-5,6)/1.58)**2)
            weights=(weights/weights.sum()).astype(F)
            for axis in (0,1):
                q=sum(v*np.roll(q,i-5,axis=axis) for i,v in enumerate(weights))
        return q
    alpha=shrink(a)
    can*=1-alpha[...,None]
    for k in range(3):
        can[:,:,k]+=shrink(p[:,:,k]*a)
    can[:,:,3]+=alpha
def debris(can,sec,size,kind):
    glass=kind=='bottle'; soil=kind=='blast'
    r=rng(876 if glass else 477 if soil else 153)
    w=len(can); ss=3; W=w*ss
    im=Image.new('RGBA',(W,W))
    d=ImageDraw.Draw(im)
    trail=Image.new('RGBA',im.size)
    pen=ImageDraw.Draw(trail)
    count=104 if glass else 295 if soil else 178
    for j in range(count):
        sign=(-1 if j%2==0 else 1)
        angle=r.uniform(.15,1.49)
        vx=sign*size*r.uniform(.38,1.26)*sin(angle)
        vertical=r.uniform(1.95,5.86)*cos(angle)**.72+(.83 if soil else .22)
        if glass:vertical*=.806
        if kind=='stone':
            # Low skippers and the faster, near-vertical splinters.
            vertical*=.68 if j%3==0 else 1.27
            vx*=1.19
        if soil:vx*=1.58
        drag=3.86 if soil else 2.5
        floor=(.81 if glass else .84)+r.uniform(-.048,.052)
        dt=sec+r.uniform(.048,.14) if soil else sec+r.uniform(.048,.101)
        x=.5+vx*(1-exp(-drag*dt))/(drag*size)
        tf=vertical*2/9.81
        time2=dt; velocity=vertical
        bounces=0
        while time2>tf and bounces<3:
            bounces+=1
            time2-=tf
            velocity*=.38
            tf=velocity*2/9.81
        time2=min(time2,tf)
        y=floor-(velocity-4.905*time2)*time2/size
        life=r.uniform(.53,1.03) if soil else r.uniform(.64,.87)
        intensity=1-smooth(.53*life,life,dt)
        rad=(0.0024+.017*r.random()**2.5)*(.49 if soil else 1.19 if glass else 1.21)
        spin=r.uniform(-16,16)*min(dt,vertical*.24)+r.uniform(0,tau)
        shape=r.uniform(.18,.72)*(.66+.34*cos(j+spin))
        rgb=(34,50,43) if glass else (44,33,25)
        tint=r.uniform(.67,1.51)
        n=4 if glass else 6
        corners=[]
        for i in range(n):
            ang=tau*i/n
            ax=rad*cos(ang)*r.uniform(.64,1.32)
            ay=rad*sin(ang)*shape*r.uniform(.65,1.48)
            corners.append((int(W*(x+ax*cos(spin)-ay*sin(spin))),int(W*(y+ay*cos(spin)+ax*sin(spin)))))
        if not intensity or min(x,1-x,y,1-y)<.015:continue
        alpha=intensity*(.82 if glass else 1.)
        def ink(bright=1,opacity=1):
            return tuple(int(min(255,v*tint*bright)) for v in rgb)+(int(255*opacity*alpha),)
        # Short shutter along the actual tangent, broken edges catch the key.
        ux=vx*exp(-dt*drag)/size;uy=(9.81*time2-velocity)/size
        blur=.025 if soil else .024
        for k in range(6,0,-1):
            pen.line([(W*x,W*y),(W*(x-blur*ux*k/6),W*(y-blur*uy*k/6))],ink(1.28,(7-k)*.061),max(1,int(rad*.63*W)))
        d.polygon(corners,ink(.7))
        d.polygon(corners[:n//2+1],ink(1.48+.4*sin(spin)))
        light=min(range(n),key=lambda i:sum(corners[i]))
        color=((202,212,191) if glass else (202,160,118))+(int(alpha*220),)
        d.line([corners[light-1],corners[light]],color,max(1,int(rad*W*.178)))
        d.line([corners[light],corners[(light+1)%n]],ink(2.6),max(1,int(rad*W*.20)))
        if rad>.004:
            d.polygon([corners[-1],corners[0],(W*x,W*y)],ink(1.2))
    put(can,Image.alpha_composite(trail,im))

def shards(t,w):
    can=area(w)
    debris(can,t*.745,4.5,'stone')
    return can

def spark(t,w,cutter):
    # A constant flux of filings or two finite showers from the cutter.
    r=rng(8976 if cutter else 923)
    can=area(w)
    ss=4; W=w*ss
    core=Image.new('RGBA',(W,W))
    pen=ImageDraw.Draw(core)
    glow=Image.new('RGBA',(W,W))
    halo=ImageDraw.Draw(glow)
    ox,oy=(.16,.26) if cutter else (.12,.19)
    for i in range(138 if cutter else 112):
        launch=(.023+r.uniform(-.061,.043)+.369*(i%2)) if cutter else i*.8/112
        dt=.8*t+.069-launch if cutter else (.8*t-launch)%.8
        life=r.uniform(.107,.434)
        speed=r.uniform(1.19,2.98)
        theta=r.normal(.18,.38) if cutter else r.normal(.29,.225)
        vx=cos(theta)*speed; vy=sin(theta)*speed
        width=r.uniform(.43,1.27)
        shutter=r.uniform(.031,.073)
        if dt>=life or dt<=0: continue
        def position(s):
            d=(1-exp(-2.23*s))/2.23
            return (ox+vx*d,oy+vy*d+2.63*s*s)
        x,y=position(dt)
        opacity=(1-smooth(.48,1,dt/life))*smooth(0,.013,dt)
        hot=(1-dt/life)
        if min(1-x,1-y,x,y)<.053:opacity*=smooth(.014,.053,min(1-x,1-y,x,y))
        if opacity<.01:continue
        p=position(max(0,dt-shutter))
        for j in range(1,9):
            s=j/8;u,v=position(max(0,dt-shutter*(1-s)))
            xy=[(p[0]*W,p[1]*W),(u*W,v*W)]
            op=int(255*opacity*s**.62)
            halo.line(xy,(231,73,9,int(op*.68)),width=max(3,int(4*width*ss*s)))
            pen.line(xy,(244,int(55+106*s+34*hot),int(6+s*46*hot),op),max(1,int(ss*width*(.5+s*.94))))
            p=u,v
    put(can,glow,soft=True)
    put(can,core)
    energy=max(exp(-((t-.05)/.132)**2),exp(-((t-.494)/.114)**2)) if cutter else .84
    dot(can,ox,oy,.046,(218,74,12),.44*energy)
    dot(can,ox,oy,.009,(249,164,46),energy)
    if not cutter:
        # A few sparks stay in the stream, fed from the same cutting grooves.
        focus=Image.new('RGBA',(W,W))
        draw=ImageDraw.Draw(focus)
        for j in range(9):
            angle=.018+.062*j+.013*sin(t*tau+j)
            length=.148+.092*cos(3*j)+.038*sin(t*tau+7*j)
            for k in range(11):
                line=[]
                for q in (k,k+1):
                    l=length*q/11
                    line.append((W*(ox+cos(angle)*l),W*(oy+sin(angle)*l+.35*l*l)))
                draw.line(line,(249,145-j*4,21,132-11*k),max(1,ss-k//4))
        put(can,focus)
    return can
def gold(t,w):
    x,y=grid(w);can=area(w)
    r=rng(199);a=t*tau
    beam=np.exp(-((x-.22-y*.54-.024*sin(a))*4.15)**2)*np.sin(pi*y)**2
    over(can,vec([205,161,76]),beam*.066)
    for j in range(149):
        phase=r.uniform(0,tau)
        u=r.uniform(.076,.916)+.009*cos(a+phase)+.0039*sin(a+phase*3)
        v=r.uniform(.094,.92)+.014*sin(a+phase*.75)
        glow=(.5+.5*cos(phase*7+a))**3
        rad=r.uniform(.0022,.0055)
        focus=r.random()
        power=(.29+.65*focus)*(.61+.39*glow)
        if j%18==0:
            rad*=3
            power*=.36
        if j<6:
            rad=.007
            power=.56+.42*glow
            dot(can,u,v,.024,(218,151,42),.24*glow)
            dot(can,u,v,.021,(253,195,96),.74*glow,.118)
            dot(can,u,v,.0028,(255,201,106),.7*glow,5.3)
        dot(can,u,v,rad*2.07,(103,55,14),power*.56)
        dot(can,u,v,rad,(255,199+24*glow,93+52*glow),power*1.23)
    return can

@lru_cache(15)
def flow(seed,w,k):
    # More detail across than along a stream of fuel.
    r=rng(seed)
    a=np.zeros((w,w),F);amp=1.
    nx,ny=k*2,k
    while nx<=w:
        z=r.standard_normal((ny,nx),dtype=F)
        a+=amp*np.asarray(Image.fromarray(np.pad(z,2,'wrap')).resize(
          (w,w),Image.Resampling.BICUBIC,box=(2.,2.,nx+2.,ny+2.)))
        nx*=2;ny*=2;amp*=.49
    return (a-a.mean())/a.std()
def convection(w,t,seed,u,v):
    # Tile in the direction of rising gas. Three frequencies form thin,
    # folded reaction fronts, with faster gases at the fine scales.
    a=tex(flow(seed,w,2),u,v+t)
    b=tex(flow(seed+2,w,3),u+.058*a,v+.022*a+t)
    c=tex(flow(seed+6,w,5),u+.042*b,v+.035*a+t)
    return a,b,c
def heat_ramp(field):
    # Red transmission at the rim, honey-yellow cores and no white.
    c=np.empty((*field.shape,3),F)
    c[:,:,0]=163+89*smooth(-.29,.32,field)
    c[:,:,1]=29+100*smooth(-.05,.47,field)+77*smooth(.42,1.04,field)
    c[:,:,2]=7+21*smooth(.19,.78,field)+67*smooth(.67,1.23,field)
    return c

def flame(name,t,w):
    end=name=='fire-end'
    hand=name=='fire-hand'; drum=name=='barrel-burn'; floor=not (hand or drum)
    age=t if end else 0
    # At extinction the fuel fragments and the burning surface pulls in.
    phase=t*.74 if end else t
    seed=91 if hand else 35 if drum else 49
    can=area(w);x,y=grid(w)
    r=rng(seed)
    base=.87
    ht=(.655 if hand else .69 if drum else .66)*(1-.79*age)
    width=.107 if hand else .28 if drum else .42
    col=x-.5
    z=(base-y)/ht
    a,b,c=convection(w,phase,seed,x*(1.17 if hand else 1.54),y*.92)
    drift=(.033 if hand else .057 if drum else .042)
    sway=sin(tau*phase)
    wind=(-.093+.046*sway) if hand else .066+.031*sway
    up=sat(z)
    u=col+drift*(a*.81+b*.47+.32*c)*(.165+up*.98)-wind*up**1.5
    q=tex(fb(seed+4,w,7,.54),x+.091*b,y+.035*c+phase)
    f=tex(flow(seed+5,w,3),x*1.32+.41*u,y+.075*a+.054*b+phase)
    h=z+.049*(.52*b+c*.67)-.032*f
    # Jet profiles come from a common fuel bed. Each has its own flow width.
    env=1-(np.abs(u)/width)**(2 if hand else 3 if drum else 8)
    taper=1.06 if hand else 1.41 if drum else 1.81
    main=env-h*taper-.12
    jets=np.full_like(x,-3.)
    num=1 if hand else 6 if drum else 12
    for k in range(num):
        origin=(k-(num-1)/2)/num*width*1.82
        radius=width*.76 if hand else r.uniform(.039,.089)
        height=1.04 if hand else r.uniform(.68,1.09)
        height+=.076*sin(k*4.75+tau*phase)
        bend=0 if hand else r.uniform(-.15,.15)
        tongue=1-(h/height)-((u-origin-bend*up+.029*c*up)/radius)**2
        jets=np.maximum(jets,tongue)
    contour=np.maximum(main*.87,jets*.76-.022)
    hot=contour+(.162*f+.128*b+.082*q+.085*a)*(.45 if hand else .86)
    if hand:
        hot-=1.81*smooth(.21,0,z)*(u/width)**2-.033
    hot-=.29*smooth(.84,1.09,z)
    ridge=1-smooth(.02,.21,np.abs(hot))
    detail=.23*q+.49*c+.28*a
    # Cap the lift without cutting a hard edge. Fuel burns away in pockets.
    mask=smooth(-.043,.042,z+.01*q+.013*b)*smooth(1.2,.84,z)
    if not hand:
        mask*=smooth(.47 if floor else .431,.373 if floor else .285,np.abs(col)+.014*c)
    if end:
        erosion=tex(fb(316,w,5,.63),x+.03*b,y+.15*age)
        mask*=smooth(-5.3+age*6,-3+age*6,erosion)*(1-smooth(.66,1,age))
    # Soot is a separate slower flow lifted above the tongues.
    if not hand:
        for j in range(9):
            off=r.uniform(-width*.68,width*.68)
            cycle=(phase+r.random())%1
            lift=.13+.55*cycle
            puff(can,j,.5+off+.083*cycle,base-lift,.125+.1*cycle,.148+.12*cycle,
                 SOOT, (.49 if drum else .25)*sin(cycle*pi)**1.5*(1-age)+
                 .42*sin(cycle*pi)**2*age*(1-smooth(.67,1,age)),.18*sin(cycle*5+j),.9,age)
    over(can,vec([205,58,7]),.29*mask*smooth(-.65,.25,hot))
    intensity=hot+.12*ridge+.109*detail
    alpha=smooth(-.13,.19,hot)*mask
    over(can,heat_ramp(intensity),alpha*.964)
    # Front sheets shear past the back face. Cooler gaps divide the base.
    low=hot-.078+q*.281+.169*c-.42*up
    over(can,heat_ramp(low+.11),.78*mask*smooth(-.06,.16,low))
    blue=1-smooth(.013,.112 if hand else .062,z+.017*c)
    over(can,vec([68,87,130]),alpha*blue*(.94 if hand else .29))
    if not hand:
        for i in range(25 if drum else 11):
            cycle=(phase+r.uniform(0,1))%1
            u=.5+r.uniform(-width*.73,width*.73)+.071*sin(cycle*5+i)*cycle
            v=base-.106-cycle*r.uniform(.38,.72)
            dot(can,u,v,r.uniform(.001,.004),[232,105+54*(1-cycle),26],
                .87*sin(pi*cycle)*(1-age),1.85)
    return can

def fuel(t,w):
    # A low spreading pool with a faster serrated lip and darker burning wake.
    can=area(w);x,y=grid(w)
    a,b,c=convection(w,.77*t,113,x*1.8,y)
    flowline=tex(fb(812,w,11,.52),x+.031*b,y+.037*a+.37*t)
    r=.116+.314*(1-(1-t)**2.9)
    col=x-.5
    dist=np.abs(col)
    lif=1-smooth(.48,1,t)
    y0=.819+.008*b+.009*np.cos(13*col)
    oil=np.hypot(col,(y-y0)*6.4)
    lip=smooth(r+.02,r-.055,oil+.018*c)
    over(can,vec([88,36,12]),lip*.66*lif)
    over(can,vec([220,73,16]),lif*.79*lip*smooth(.061,.015,np.abs(oil-r+.045+.042*a))*(.61+.29*c))
    # Burning rivulets stick to the floor as the outer sheet lifts.
    crest=oil-r+.038+.017*a+.026*c
    over(can,vec([245,133,36]),lif*lip*np.exp(-113*np.abs(crest))*sat(.61+.36*flowline))
    for j in range(2):
        env=np.exp(-((dist-r*.74)/(.061+.21*r))**2)
        h=(.117+.134*env+.051*j+.047*a)*(1-.53*t)
        h=np.maximum(h,.03)
        z=(y0-y)/h
        up=sat(z)
        u=col-.05*up*(a+.8*b)-.107*up*col
        flame=.88-1.04*z+.232*c+.221*b+.17*a-.26*j+.22*flowline
        mask=smooth(-.24,.12,z)*smooth(1.39,.69,z)*smooth(r+.069,r-.01,np.abs(u))
        mask*=lif*smooth(-.21,.31,flame)*(1-.22*j)
        over(can,heat_ramp(flame-.073+.11*flowline),mask)
    rand=rng(9833)
    for j in range(52):
        side=1 if j%2 else -1
        age=t+.07
        u=.5+side*rand.uniform(.265,.47)*(1-exp(-4.7*age))
        v=.815-rand.uniform(.36,1.27)*age+1.61*age*age
        radius=rand.uniform(.0019,.0074)
        power=lif*smooth(.839,.761,v)
        dot(can,u,v,radius*1.7,[174,53,12],.54*power,1.18)
        dot(can,u,v,radius,[251,156,38],power*1.2,1.71)
    debris(can,t*.746,2.5,'bottle')
    return can

def cutting_smoke(t,w):
    can=area(w);x,y=grid(w)
    z=(.9-y)*1.17
    a,b,c=convection(w,t,378,x,y)
    h=sat(z)
    for i in range(3):
        spread=(.009+.166*h**1.21)*(1+.22*i)
        u=x-.49+.14*h+.094*h*np.sin(7*h-t*tau+2+i*.39)
        u+=spread*(.72*a+.39*b+.42*c+h*.23*i)
        d=u/spread
        density=(.43*np.exp(-d*d)+.29*np.exp(-np.abs(d-.45)*6)+.26*np.exp(-np.abs(d+.54)*4))
        density*=smooth(-.009,.058,z)*smooth(1,.086,z)*sat(.84+.39*b)
        over(can,vec([64,77,79]),density*.56)
        over(can,vec([183+i*8,192+i*8,192+i*8]),density*.65*smooth(-1.1,.17,c+.38*b))
    return can

def vault(t,w):
    can=area(w);x,y=grid(w)
    r=rng(1544);s=t*2.4+.123
    # The seam follows the shoulder of the circular door in the vault reference.
    for j in range(29):
        th=r.uniform(-1.59,1.59)
        ox=.5+.276*sin(th)
        oy=.488-.298*cos(th)
        age=s-r.uniform(-.17,.26)
        drift=r.uniform(-.058,.041)
        speed=r.uniform(.35,.92)
        half=r.uniform(.03,.058)
        if age<0:continue
        y0=oy+.84*age**1.82*speed
        thick=half+.064*age
        puff(can,j,ox+drift*age,y0,thick,.085+.246*age,SAND,
             .46*(1-smooth(.36,1.17,age))*smooth(-.09,.13,age),-drift*2,.93,age*.68)
    for i in range(618):
        th=r.uniform(-1.68,1.68)
        ox=.5+.276*sin(th)
        oy=.488-.298*cos(th)
        age=s-r.uniform(-.168,.55)
        x0=ox+r.normal(0,.054)*age
        y0=oy+age*age*1.021+age*r.uniform(.068,.31)
        size=r.uniform(.0007,.0027)
        if age>0 and y0<.861:
            dot(can,x0,y0,size,(102,74,47) if i%4 else (217,187,139),.92,1+age*4)
    can*=smooth(.895,.849,y)[...,None]
    # Frontal river of low cold air. Each lobe has a different start time.
    r=rng(432)
    fog=area(w)
    for j in range(41):
        q=r.uniform(-1,1)
        age=max(0,t+.077-r.uniform(0,.249))
        spread=1-exp(-6.3*age)
        dx=(.093+.284*spread)*q
        py=.857-.033*spread-r.uniform(.008,.112)*spread*(1-q*q)+age*.059*sin(j)
        plume_age=r.uniform(.7,1.32)*t
        puff(fog,j,.5+dx,py,(.077+.105*spread)*r.uniform(.65,1.09),
             (.033+.108*spread)*r.uniform(.41,1),FOG,
             r.uniform(.55,1)*smooth(0,.11,age)*(1-smooth(.34,1,plume_age)),
             .077*sin(j*4+age*7),.82+.29*abs(q),.8*plume_age)
    u=x+.019*tex(fb(557,w,6),x,y+t*.16)
    v=y+.008*tex(fb(553,w,13),x,y+t*.09)
    fog=warp(fog,sat(u-.5/w),sat(v-.5/w))
    fog*=(smooth(.954,.89,y)*(1-smooth(.61,1,t)))[...,None]
    atop(can,fog)
    return can

def render(name,t,w):
    if name=='blast':return blast(t,w)
    if name=='blast-shards':return shards(t,w)
    if name in ('blast-ground','stun'):return pressure(t,w,name=='stun')
    if name.startswith('smoke-'):return smoke(name,t,w)
    if name=='stun-veil':return veil(t,w)
    if name=='bottle-burst':return fuel(t,w)
    if name.startswith('fire-') or name=='barrel-burn':
        if name=='fire-end':
            high=flame(name,t,512)
            return high.reshape(w,2,w,2,4).mean((1,3))
        return flame(name,t,w)
    if name.endswith('-sparks'):return spark(t,w,name.startswith('cutter'))
    if name=='drill-smoke':return cutting_smoke(t,w)
    if name=='vault-opens':return vault(t,w)
    if name=='gold-dust':return gold(t,w)
    raise ValueError(name)

def bleed(data):
    # Carry a nearby visible texel's *straight* RGB out to every transparent
    # pixel within this frame. Do not allow paint to cross atlas boundaries.
    w=len(data);mask=data[:,:,3]>0
    if mask.all() or not mask.any():return
    y,x=np.indices((w,w),np.int32)
    left=np.maximum.accumulate(np.where(mask,x,-w*4),1)
    right=np.minimum.accumulate(np.where(mask,x,w*4)[:,::-1],1)[:,::-1]
    ix=np.where(x-left<right-x,left,right)
    iy=y.copy()
    best=(x-ix)**2
    step=w//2
    while step:
        for src,dst in [(slice(step,None),slice(None,-step)),(slice(None,-step),slice(step,None))]:
            dist=(x[dst]-ix[src])**2+(y[dst]-iy[src])**2
            take=dist<best[dst]
            best[dst]=np.minimum(best[dst],dist)
            ix[dst]=np.where(take,ix[src],ix[dst])
            iy[dst]=np.where(take,iy[src],iy[dst])
        step//=2
    data[:,:,:3]=data[iy,ix,:3]
def build(name):
    start=time.monotonic()
    desc=META[name];w=desc['width'];n=desc['frames']
    sheet=Image.new('RGBA',(w*4,desc['rows']*w))
    x,y=grid(w)
    d=np.minimum(np.minimum(x,1-x),np.minimum(y,1-y))*w
    trim=smooth(6,6+w*.036,d)
    last=None
    for i in range(n):
        t=i/(n if desc['loop'] else n-1)
        art=render(name,t,w)
        if name!='stun-veil':art*=trim[:,:,None]
        px=rgba(art)
        if not px[:,:,3].any():
            if last is not None:px[:,:,:3]=last[:,:,:3]
            else:px[:,:,:3]=(15,25,37)
        else:bleed(px)
        last=px
        sheet.paste(Image.fromarray(px),(i%4*w,i//4*w))
    sheet.save(OUT/desc['file'],compress_level=6)
    print(f"{name:16} {n:2} frames   {time.monotonic()-start:.1f}s",flush=True)

def build_all(names):
    with ProcessPoolExecutor(max_workers=min(os.cpu_count() or 2,5)) as p:
        list(p.map(volume,range(10)))
        list(p.map(build,names))
    (OUT/'effects.json').write_text(json.dumps(META,indent=2)+'\n')

# Background plates are confined to the viewer and proof, never the atlases.
@lru_cache(None)
def plates():
    def crop(name,rect):
        source=Image.open('refs/concept-'+name+'.jpg')
        return source.crop(rect).resize((512,512),Image.Resampling.LANCZOS)
    def grade(im,mid,contrast,noise):
        p=np.array(im,F)
        p=(p-p.mean(axis=(0,1)))*contrast+vec(mid)
        p+=noise*fb(588,512,28,.85)[...,None]
        return Image.fromarray(np.uint8(np.clip(p,0,255)))
    concrete=grade(crop('tunnel',(437,530,699,792)),(194,187,173),1.18,2)
    rock=grade(crop('yard',(467,290,568,391)),(141,74,51),1.1,3.8)
    corridor=crop('tunnel',(264,0,1164,900))
    p=np.array(corridor,F)*vec([.385,.483,.57])+vec([2,6,9])
    return concrete,rock,Image.fromarray(np.uint8(p))

MOMENTS=[[0,2,7,13],[0,2,5,8],[0,2,4,7],
         [0,3,7,15],[0,4,8,12],[0,4,7,10],[0,1,3,6],[0,4,7,11],
         [0,2,5,9],[0,4,8,12],[0,3,6,9],[0,3,6,9],
         [0,3,6,9],[0,4,8,12],[0,1,3,5],[0,3,6,10],
         [0,4,8,12],[0,4,8,12]]
def frames(name):
    w=META[name]['width']
    im=Image.open(OUT/META[name]['file'])
    for i in range(META[name]['frames']):
        x=i%4*w;y=i//4*w
        yield im.crop((x,y,x+w,y+w))

@lru_cache(None)
def font(size,bold=False,mono=False):
    file='/System/Library/Fonts/'+('Menlo.ttc' if mono else 'HelveticaNeue.ttc')
    try:return ImageFont.truetype(file,size,index=int(bold))
    except OSError:
        try:return ImageFont.truetype('DejaVuSans'+('Mono' if mono else '')+('-Bold' if bold else '')+'.ttf',size)
        except OSError:return ImageFont.load_default(size=size)

def proof():
    d=247;gap=4;cw=4*d+gap*3;row=d+83;edge=48
    width=2*cw+3*edge
    paper='#131716';white='#eae8dc';amber='#efab5d';muted='#a4ada7'
    img=Image.new('RGB',(width,9*row+176),paper)
    draw=ImageDraw.Draw(img)
    def label(pos,txt,sz,col=white,bold=False,mono=False,align='ls'):
        draw.text(pos,txt,font=font(sz,bold,mono),fill=col,anchor=align)
    draw.rectangle((edge,32,edge+9,83),fill=amber)
    label((edge+30,82),'Canyon station',57,white,True)
    label((width-edge,57),'EFFECTS   /   18 SEQUENCES',22,amber,True,True,'rs')
    label((width-edge,86),'Four selected frames per sequence',22,muted,False,False,'rs')
    for j,(name,m) in enumerate(META.items()):
        x=edge+j%2*(edge+cw);y=120+j//2*row
        draw.line((x,y,x+cw,y),fill='#404742',width=2)
        label((x,y+37),f'{j+1:02}',21,amber,True,True)
        label((x+47,y+37),name,31,white,True)
        mode='LOOP' if m['loop'] else 'ONCE'
        label((x+cw,y+36),f"{m['frames']} FR    {m['seconds']:g} s    {mode}",19,muted,False,True,'rs')
        images=list(frames(name))
        bg=plates()[2] if name=='stun-veil' else None
        if bg is None:
            backdrop=[0,1,2,7,13,15]
            ink=[117,105,94] if j in backdrop else [34,40,39]
            bg=Image.blend(Image.new('RGB',(512,512),tuple(ink)),plates()[0 if j in backdrop else 2],.21)
        for i,k in enumerate(MOMENTS[j]):
            cell=bg.copy()
            if name=='stun-veil':
                cell.paste(bg.filter(ImageFilter.GaussianBlur(9)),mask=images[k].getchannel('A'))
            layer=images[k].resize(cell.size,Image.Resampling.LANCZOS)
            cell.paste(layer,mask=layer)
            off=x+i*(d+gap)
            img.paste(cell.resize((d,d),Image.Resampling.LANCZOS),(off,y+52))
            label((off+d//2,y+row-9),f'{k+1:02}',15,muted,False,True,'ms')
    img.save(OUT/'sheet.jpg',quality=94,subsampling=0)

VIEWER="""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="dark">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self' data: file:; script-src 'unsafe-inline'; style-src 'unsafe-inline'">
<title>Canyon station · Effects</title>
<style>
*{box-sizing:border-box}
:root{background:#080908;color:#f1f1ec;font:14px/1.43 "Helvetica Neue",Arial,sans-serif;--mute:#b4b4b4;--amber:#edac5c;accent-color:var(--amber);font-variant-numeric:tabular-nums}
body{width:min(1200px,100% - 48px);margin:auto;padding-bottom:40px}
header,.row,nav,.controls,.transport,button,.title,footer{display:flex;align-items:center}
header,nav,.controls,.transport,footer{gap:14px}
header{height:56px;color:var(--mute)}
.title{font-size:16px;font-weight:650;color:#fff;gap:10px}
header a:first-of-type,nav,footer a{margin-left:auto}
a{text-decoration:none;color:var(--mute)}a:hover{color:white;text-decoration:underline}
main{padding-top:14px}
h1,h2,p,figure{margin:0} h1{font-size:24px;letter-spacing:-.02em}h2{font-size:18px}
p,figcaption,footer,.info{color:var(--mute)}
button,select{font:inherit;font-weight:500;cursor:pointer;border-radius:6px;color:#eee;min-height:36px;padding:0 12px;background:#222;border:1px solid #414141}
button{justify-content:center;gap:6px}button:hover,select:hover{background:#303030}
button:focus-visible,select:focus-visible,input:focus-visible,a:focus-visible{outline:2px solid var(--amber);outline-offset:2px}
.tools{justify-content:space-between;background:#141514;padding:14px 16px;border-radius:8px;gap:16px}
.tools p{font-size:13px}
nav{gap:8px}
[hidden]{display:none!important}
input{margin:0;cursor:pointer;min-width:0}
.controls{margin:18px 0 12px;justify-content:space-between;flex-wrap:wrap}
.controls label{display:flex;gap:8px;align-items:center}
#wall[aria-pressed=true]{color:black;background:#eee}
#step{display:flex;gap:4px}
#step button,nav button{padding:0;width:36px}
#play{min-width:98px;border-radius:18px;background:#eee;color:#0a0a0a;border:0}
#play:hover{background:#fff}
svg{display:block;flex:none}
#progress{flex:1}
.transport{margin:16px 0 42px}
output{min-width:60px;text-align:right}
#elapsed{min-width:98px}
small{font-size:12px;color:var(--mute)}
/* 3 x 392 + 2 x 12 = 6 x 190 + 5 x 12 = 1200 */
.grid{display:grid;gap:12px;grid-template-columns:repeat(3,minmax(0,1fr))}
canvas{display:block;width:100%;aspect-ratio:1;background:#181818;border-radius:6px}
figcaption{margin-top:7px;font-size:13px}
#library{grid-template-columns:repeat(6,minmax(0,1fr));row-gap:18px}
.tile{padding:0;display:block;min-width:0;text-align:left;background:transparent;border:none;font-weight:500}
.tile span{display:block;padding:6px 0;color:var(--mute);overflow-wrap:anywhere}
.tile:hover,.tile[aria-pressed=true]{background:transparent}
.tile[aria-pressed=true] span,.tile:hover span{color:#fff}
.tile[aria-pressed=true] canvas{outline:2px solid white;outline-offset:2px}
#one{display:none}
footer{margin-top:30px;font-size:13px}
#message{margin-top:22px}
@media(max-width:950px){#library{grid-template-columns:repeat(4,minmax(0,1fr))}}
@media(max-width:710px){
body{width:calc(100% - 32px)}header,nav,.transport,.controls{gap:8px}
main{padding-top:4px}.crumb,.extra,#elapsed,footer span{display:none}
#library{grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
#stage{display:block}#stage figure{display:none}#stage figure.current{display:block}
#one{display:block}figcaption{display:none}
button,select{min-height:44px;padding:0 8px}
.tools{padding:10px;gap:6px}h1{font-size:20px}.tools p{font-size:12px}
#step button,nav button{width:39px}#play{min-width:82px;border-radius:22px}
.transport{margin-bottom:30px}small{display:none}
input[type=range]{height:40px}#library span{font-size:13px}#wall{order:4}
}
@media(max-width:420px){#library{grid-template-columns:repeat(2,minmax(0,1fr))}.controls{gap:6px}}
</style>
<header>
<div class="title"><svg aria-hidden="true" width="26" height="26" viewBox="0 0 26 26" fill="none" stroke="#edac5c" stroke-width="2.2"><circle cx="13" cy="13" r="11"/><circle cx="13" cy="13" r="4.3"/><path d="M13 2v7m0 8v7M3.5 7.5l6 3.5m7 4l6 3.5M3.5 18.5l6-3.5m7-4l6-3.5"/></svg>Canyon station</div>
<span class="crumb">/ &nbsp; Effects</span>
<a href="sheet.jpg">Proof sheet</a><a href="notes.md">Notes</a></header>
<main>
<div class="row tools">
<div><h1 id="name">Effects</h1><p id="meta">Loading local sheets…</p></div>
<nav aria-label="Select effect">
<a class="extra" id="atlas" download>Save PNG</a>
<button id="prev" aria-label="Previous effect"></button><button id="next" aria-label="Next effect"></button>
</nav></div>
<div id="message" role="status" hidden></div>
<div class="controls">
<select aria-label="Viewing distance at 70 degree horizontal field of view" id="distance">
<option value="0">Fit frame</option><option value=".5">0.5 m</option><option value="1">1 m</option><option value="2">2 m</option><option value="4">4 m</option><option value="8">8 m</option><option value="15">15 m</option><option value="25">25 m</option><option value="40">40 m</option></select>
<select id="one" aria-label="Stage background"></select>
<small id="scale"></small>
<button id="wall" hidden aria-pressed="false">4 m wall</button>
<label><input id="blend" type="checkbox" checked>Smooth</label>
<select id="speed" aria-label="Playback speed"><option value="1">1×</option><option value=".5">0.5×</option><option value=".25">0.25×</option></select>
</div>
<div id="stage" class="grid"></div>
<div class="transport">
<button id="play" title="Space">Pause</button>
<div id="step"><button id="back" aria-label="Previous frame"></button><button id="forth" aria-label="Next frame"></button></div>
<input id="progress" type="range" min="0" max="1" step="1" value="0" aria-label="Frame">
<output id="counter" for="progress"></output><output id="elapsed"></output>
</div>
<div class="controls"><h2>All effects</h2><select id="ground" aria-label="Library background"></select></div>
<div id="library" class="grid"></div>
</main>
<footer><span>Space to play or pause &nbsp; · &nbsp; Left and right arrows to step</span><a href="effects.json">Metadata</a></footer>
<script>
'use strict';
const data=__META__, names=Object.keys(data), photos=__PHOTOS__;
const $=id=>document.getElementById(id);
const labels=['Pale concrete','Red rock','Dark corridor'];
const icon=d=>'<svg viewBox="0 0 20 20" width="18" height="18" stroke="currentColor" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.7" aria-hidden="true"><path d="'+d+'"/></svg>';
$('prev').innerHTML=icon('M12 4l-6 6 6 6');
$('next').innerHTML=icon('M8 4l6 6-6 6');
$('back').innerHTML=icon('M4 4v12M16 4L7 10l9 6z');
$('forth').innerHTML=icon('M16 4v12M4 4l9 6-9 6z');
function picture(src){
 const im=new Image();im.src=src;
 im.onerror=()=>{$('message').hidden=false;$('message').textContent='A local image could not be loaded. Keep the page next to its PNGs and reload.'};
 return im;
}
function canvas(w){
 const can=document.createElement('canvas');can.width=can.height=w;return can;
}
const art=names.map(n=>picture(data[n].file)), bg=photos.map(picture);
const stages=labels.map((label,i)=>{
 for(const id of ['one','ground'])$(id).add(new Option(label,i));
 const f=document.createElement('figure'),caption=document.createElement('figcaption');
 const can=canvas(512);caption.textContent=label;
 f.append(can,caption);$('stage').append(f);return can;
});
const tiles=names.map((n,i)=>{
 const button=document.createElement('button'),title=document.createElement('span'),can=canvas(232);
 button.className='tile';title.textContent=n;
 button.append(can,title);$('library').append(button);
 button.onclick=()=>{choose(i);window.scrollTo(0,0)};
 return can;
});
let active=0,meta=data[names[0]],clock=0,libraryTime=0,wall=false;
let playing=!matchMedia('(prefers-reduced-motion: reduce)').matches,ready=false;
const layer=canvas(512), soft=canvas(512), blurred=bg.map(()=>canvas(512));
function choose(i){
 active=(i+names.length)%names.length;clock=0;meta=data[names[active]];
 $('name').textContent=names[active];
 $('meta').textContent=meta.frames+' frames · '+meta.seconds+' s · '+meta.width+' px · '+(meta.loop?'Loop':'One shot');
 $('atlas').href=meta.file;
 $('progress').max=meta.frames-1;
 tiles.forEach((t,j)=>t.parentElement.setAttribute('aria-pressed',active===j?'true':'false'));
 $('wall').hidden=names[active]!=='smoke-loop';wall=false;
 $('wall').setAttribute('aria-pressed','false');
 $('distance').disabled=names[active]==='stun-veil';
 repaint();
}
function repaint(){
 const veil=names[active]==='stun-veil';
 $('scale').textContent=veil?'Full screen · alpha controls blur':
   (wall?'4 pieces · 1 m spacing':meta.size+' m wide · '+(meta.faces==='ground'?'Top view':'Camera facing'))+
   (+$('distance').value?' · 70° field of view':'');
 stages.forEach((c,i)=>c.parentElement.classList.toggle('current',i===+$('one').value));
 if(ready) draw(true);
}
function pause(state){
 playing=!state;$('play').innerHTML=playing?icon('M7 4v12M13 4v12')+'Pause':icon('M6 4l10 6-10 6z')+'Play';
}
function seek(frame){
 pause(true);clock=(frame+meta.frames)%meta.frames*meta.seconds/meta.frames;
 if(ready)draw(true);
}
function position(m,s){
 const slot=s%(m.seconds+(m.loop?0:.64));
 const index=Math.min(slot/m.seconds*m.frames,m.frames-1e-6);
 const frame=Math.floor(index+1e-8);
 if(slot>m.seconds){
   // A soft reset in the review player only. Atlas timing ends at m.seconds.
   const x=(slot-m.seconds)/.64;
   return {frame:m.frames-1,next:0,f:x*x*(3-2*x),time:m.seconds,reset:true};
 }
 const next=m.loop?(frame+1)%m.frames:Math.min(m.frames-1,frame+1);
 return {frame,next,f:Math.max(0,index-frame),time:Math.min(m.seconds,slot)};
}
function stamp(c,i,k,opacity=1,x=0,y=0,w=c.canvas.width){
 const m=data[names[i]],s=m.width;
 c.globalAlpha=opacity;
 c.drawImage(art[i],k%4*s,Math.floor(k/4)*s,s,s,x,y,w,w);
 c.globalAlpha=1;
}
function draw(force=false){
 const state=position(meta,clock),veil=names[active]==='stun-veil';
 const distance=+$('distance').value;
 const span=distance&&!veil ? meta.size/(2*distance*Math.tan(35*Math.PI/180)) : (wall ? .5 : 1);
 const w=span*512;
 const stage=layer.getContext('2d');
 stage.clearRect(0,0,512,512);
 const smooth=$('blend').checked;
 for(let j=0;j<(wall?4:1);j++){
   const p=wall?position(meta,clock+j*meta.seconds/4):state;
   const part=soft.getContext('2d');
   part.clearRect(0,0,512,512);
   const f=(smooth||p.reset)?p.f:0;
   stamp(part,active,p.frame,1-f);
   if(f){part.globalCompositeOperation='lighter';stamp(part,active,p.next,f);part.globalCompositeOperation='source-over'}
   const x=(512-w)/2+(wall?(j-1.5)*w/meta.size:0);
   const y=wall?(256-.42*w):(512-w)/2;
   stage.drawImage(soft,x,y,w,w);
 }
 stages.forEach((can,i)=>{
   const c=can.getContext('2d');c.drawImage(bg[i],0,0);
   if(veil){
     const mask=soft.getContext('2d');
     mask.clearRect(0,0,512,512);mask.drawImage(layer,0,0);
     mask.globalCompositeOperation='source-in';mask.drawImage(blurred[i],0,0);
     mask.globalCompositeOperation='source-over';c.drawImage(soft,0,0);
   }
   c.drawImage(layer,0,0);
 });
 $('progress').value=state.frame;
 $('counter').textContent=(state.frame+1)+' / '+meta.frames;
 $('elapsed').textContent=state.time.toFixed(2)+' / '+meta.seconds.toFixed(2)+' s';
 const plate=+$('ground').value;
 tiles.forEach((can,i)=>{
   const m=data[names[i]];
   const p=i===active?state:position(m,libraryTime);
   const f=(smooth||p.reset)?Math.round(p.f*8)/8:0;
   const key=p.frame+f/2;
   if(can.last===key&&!force)return;
   can.last=key;
   const c=can.getContext('2d');
   c.clearRect(0,0,can.width,can.height);
   stamp(c,i,p.frame,1-f);
   if(f){c.globalCompositeOperation='lighter';stamp(c,i,p.next,f)}
   c.globalCompositeOperation='destination-over';c.drawImage(bg[plate],0,0,can.width,can.height);
   c.globalCompositeOperation='source-over';
 });
}
$('play').onclick=()=>{pause(playing);repaint()};
$('back').onclick=()=>seek(+$('progress').value-1);
$('forth').onclick=()=>seek(+$('progress').value+1);
$('progress').oninput=e=>seek(+e.target.value);
$('prev').onclick=()=>choose(active-1);
$('next').onclick=()=>choose(active+1);
$('wall').onclick=()=>{wall=!wall;$('wall').setAttribute('aria-pressed',String(wall));repaint()};
for(const id of ['distance','blend','one','ground'])$(id).onchange=repaint;
document.addEventListener('keydown',e=>{
 if(['INPUT','SELECT'].includes(e.target.tagName))return;
 if(e.code==='Space'){e.preventDefault();pause(playing);repaint()}
 if(['ArrowLeft','ArrowRight'].includes(e.key)){e.preventDefault();seek(+$('progress').value+(e.key==='ArrowRight'?1:-1))}
});
let last;
function tick(now){
 if(playing&&!document.hidden){
   const dt=last===undefined?0:(now-last)*.001*Number($('speed').value);
   clock+=dt;libraryTime+=dt;draw();
 }
 last=now;requestAnimationFrame(tick);
}
document.addEventListener('visibilitychange',()=>last=undefined);
$('one').value=$('ground').value='2';
pause(!playing);
Promise.all([...art,...bg].map(im=>im.decode())).then(()=>{
 blurred.forEach((can,i)=>{const c=can.getContext('2d');c.filter='blur(8px)';c.drawImage(bg[i],0,0)});
 ready=true;choose(0);requestAnimationFrame(tick);
}).catch(()=>{$('message').hidden=false;$('message').textContent='Check the local PNG files and reopen this page.'});
</script>
</html>"""

def viewer():
    urls=[]
    for plate in plates():
        buffer=io.BytesIO()
        plate.save(buffer,format='JPEG',quality=92)
        urls.append('data:image/jpeg;base64,'+base64.b64encode(buffer.getvalue()).decode())
    text=VIEWER.replace('__META__',json.dumps(META)).replace('__PHOTOS__',json.dumps(urls))
    (OUT/'preview.html').write_text(text,encoding='utf-8')

NOTES="""# Canyon station

Open [preview.html](preview.html) beside the PNGs. Space pauses playback and the arrow keys step through frames. The player adds a 0.64 s dissolve between one-shot replays. Turn off Smooth to see individual frames. The distance check uses a 70° horizontal field of view with a square, front-facing image. The backgrounds are graded crops of the supplied concepts.

## Placement

- Read the four columns left to right, starting at the top. Stop at `frames`. The JSON gives cell dimensions, top-left-relative anchors and full quad widths in metres. Use straight alpha with normal blending. Each cell has its own RGB edge extension.
- Align blast and splinters at the grenade. Lay blast-ground flat. Place four smoke pieces 1 m apart, offset by four frames each, for 4 m of opaque cover with softer edges beyond. Start and end meet loop frame 1. The floor fire is calibrated for 0.8 m tongues on a 1.21 m quad. Match fire-end to loop frame 1.
- Stun-veil covers the screen. Its size of 1 denotes the full viewport. Use its alpha to mix a blurred scene copy into the sharp scene before drawing the tint. A PNG alone cannot blur the world behind it.

## Limits

Lighting comes from the upper left. Overlapping smoke can repeat at the crest. The finest glints, chips and sparks lose contrast at long range, especially on sunlit concrete. Keep gameplay silhouettes at their model scale. The sheets contain effects only.

Rebuild with `python3 make.py` in the parent folder. Python, NumPy, Pillow and the local references are sufficient. The ten light and density maps in `work/` are disposable.
"""

def verify():
    # Inspect the serialized results and catch silent layout or alpha changes.
    assert len(META)==18 and sum(m['frames'] for m in META.values())==256
    assert META==json.loads((OUT/'effects.json').read_text())
    for n,m in META.items():
        w=m['width']
        with Image.open(OUT/m['file']) as im:
            assert im.mode=='RGBA' and im.size==(4*w,m['rows']*w),n
            p=np.array(im).reshape(-1,w,4,w,4).transpose(0,2,1,3,4).reshape(-1,w,w,4)
        assert not p[m['frames']:,:,:,3].any(),n
        a=p[:m['frames'],:,:,3]
        if n!='stun-veil':
            assert not (a[:,:6].any() or a[:,-6:].any() or a[:,:,:6].any() or a[:,:,-6:].any()),n
        for f in p[:m['frames']]:
            if f[:,:,3].any():
                empty=f[:,:,3]==0
                assert (f[empty,:3].max(axis=1)>0).all(), n
        if m['loop']:
            # Compare an extra, unsaved sample at t=1 with t=0.
            delta=rgba(render(n,0,w)).astype(np.int16)-rgba(render(n,1,w))
            assert abs(delta).max()<=1,n
        if n=='smoke-loop':
            assert a[:,139:433,176:336].min()==255
        if n=='stun-veil':
            assert not a[0].any() and not a[-1].any()
            assert np.array_equal(a,a[::-1])
    loop=np.asarray(next(frames('smoke-loop')))
    assert np.array_equal(loop,np.asarray(list(frames('smoke-start'))[-1]))
    assert np.array_equal(loop,np.asarray(next(frames('smoke-end'))))
    print('Verified 18 sheets, 256 frames, margins, edge colors, loops, veil symmetry and smoke coverage.')

def main():
    targets=sys.argv[1:] or list(META)
    for name in targets:
        if name not in META:raise SystemExit('Unknown effect '+name)
    build_all(list(dict.fromkeys(targets)))
    if all((OUT/m['file']).exists() for m in META.values()):
        verify()
        proof()
        viewer()
        (OUT/'notes.md').write_text(NOTES,encoding='utf-8')

if __name__=='__main__':
    main()

