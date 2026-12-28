#!/usr/bin/env python3
"""Run python3 make.py here to rebuild the nine atlases, review images and reel.
Requires Pillow, numpy, and ffmpeg with libx264. No random state crosses frames.
Coordinates in the animation code are complex numbers in frame pixels, y down.
"""
import argparse
import base64
import io
import json
import math
import os
from pathlib import Path
import random
import subprocess
import time
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageChops

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
OUT, REV = Path('out'), Path('review')
OUT.mkdir(exist_ok=True)
REV.mkdir(exist_ok=True)
# Width means full quad width, including the inset. Anchors measured from upper left.
FX = {}
def effect(name, n, seconds, metres, face, anchor=(.5,.5), square=False, loop=False):
    FX[name]=dict(file=name+'.png',columns=4,rows=(n+3)//4,frames=n,width=512,
                  height=512 if square else 256,seconds=seconds,loop=loop,
                  anchor=list(anchor),size=metres,faces=face,blend='normal')
effect('noose-whirl',12,.6,5.8,'ground',square=True,loop=True)
effect('rope-lash',10,.5,5.5,'up',(.06,.69))
effect('rope-snap',10,.6,3.4,'camera',square=True)
effect('spool-sweep',10,.55,6.4,'ground',(.5,.15))
effect('unwind',12,.8,8,'ground',square=True)
effect('ink-cut-light',10,.4,3.3,'camera',(.5,.54))
effect('ink-cut-heavy',12,.65,3.9,'camera',(.5,.5))
effect('ink-ward',10,.5,2.25,'camera',square=True)
effect('ink-leap',10,.55,4.6,'up',(.19,.87))

PI=math.pi
TAU=math.tau
sin,cos=np.sin,np.cos
def rot(a):
    return cos(a)+1j*sin(a)
def sat(t):
    return np.minimum(1.,np.maximum(0.,t))
def sm(a,b,t):
    v=sat((t-a)/(b-a))
    return v*v*(3-2*v)
def mix(x,y,k):
    return x+(y-x)*k
def ballistic(t,drag=2):
    return -math.expm1(-drag*t)/drag
def arc(z,rx,ry,a):
    return z+rx*cos(a)+1j*ry*sin(a)
def bez(s,a,b,c,d):
    p=1-s
    return p**3*a+3*p*p*s*b+3*p*s*s*c+s**3*d

# Source plates. Keep a separate pigment value for the flecked, pale hemp.
plate=np.asarray(Image.open('paint/brush.png').convert('L'))
runner=Image.open('paint/shade.png').convert('L').crop((0,145,1254,1180))
def mask(im):
    return sat((249.-np.asarray(im,dtype='f'))/232)
def noise(w,h,seed,scales):
    rand=np.random.default_rng(seed)
    f=np.zeros((h,w),dtype='f')
    for nx,ny,weight in scales:
        a=rand.normal(0,weight,(ny,nx)).astype('f')
        f+=np.asarray(Image.fromarray(a).resize((w,h),Image.Resampling.BICUBIC))
    return f
PAPER, SILVER, FLAX, ASH, SOOT, INK=239,199,161,115,51,12
def lamina(x1,y1,x2,y2,seed,kind):
    raw=mask(plate[y1:y2,x1:x2])
    h,w=raw.shape
    y,x=np.indices(raw.shape,dtype='f')
    n=noise(w,h,seed,[(19,4,.115),(55,11,.11),(135,36,.095),(423,97,.06),(w,h,.05)])
    tint=noise(w,h,seed+43,[(34,8,5),(202,43,6),(w,h,7)])
    value=tint
    density=raw
    if kind=='rope':
        # The bright diagonal threads are still opaque inside the braid.
        rope=sat((raw-.026)*3.7)
        body=sm(46,31,abs(y-(653-y1)-3*cos(x*.056)))*sm(1010,931,x)
        density=np.maximum(rope,.98*body)
        value=12+195*(1-raw)**1.55+tint*.7
    if kind=='wash':
        density=sat(raw*1.36)
    strength=(.5+n+.22*(density-.5)).clip(.03,.97)
    # Bilinear data laid out together to keep pigment and coverage registered
    return np.stack([density,value,strength],axis=-1).astype('f')
tex={k:lamina(0,a,1254,b,26+i,k)
     for i,(k,a,b) in enumerate([('dry',16,248),('wet',271,525),
                                ('rope',534,776),('wash',788,998),('spray',1008,1240)])}

# Bilinear lookup into a brush. Mesh UVs are attached to the moving material.
def sample(src, u, v):
    h,w=src.shape[:2]
    x=np.clip(u*(w-1),0,w-1.001)
    y=np.clip(v*(h-1),0,h-1.001)
    i=x.astype('i'); j=y.astype('i')
    fx=(x-i).astype('f')[:,None]; fy=(y-j).astype('f')[:,None]
    return mix(mix(src[j,i],src[j,i+1],fx),mix(src[j+1,i],src[j+1,i+1],fx),fy)

class Painting:
    """Premultiplied neutral value and alpha until the final area sample."""
    def __init__(self,h,scale):
        self.S=scale
        self.h=h
        self.w=512
        self.H=h*scale
        self.W=self.w*scale
        self.l=np.zeros((self.H,self.W),dtype='f')
        self.a=np.zeros_like(self.l)
        self.threads=Image.new('LA',(self.W,self.H))
        self.pen=ImageDraw.Draw(self.threads)
    def lay(self,l,a,x=0,y=0):
        if a.size==0:return
        h,w=a.shape
        dst=np.s_[y:y+h,x:x+w]
        self.l[dst]=self.l[dst]*(1-a)+l*a
        self.a[dst]=self.a[dst]*(1-a)+a
    def flush(self):
        box=self.threads.getbbox()
        if box:
            p=np.asarray(self.threads.crop(box),dtype='f')
            self.lay(p[...,0],p[...,1]/255,*box[:2])
            self.threads.paste((0,0),box)
    def brush(self,points,width,key='dry',val=INK,alpha=1,loss=0,seed=0,
              uv=(0,1),edge=0,turn=False):
        if alpha<.004 or loss>=1.12:return
        # Inverse map the trapezoids between successive normals. Project each
        # sample onto the strip, preventing gaps on the outside of tight turns.
        S=self.S
        z=np.asarray(points,dtype='complex64')*S
        w=np.broadcast_to(np.array(width,dtype='f'),z.shape)*S
        tangent=np.gradient(z)
        tangent/=np.maximum(.0001,abs(tangent))
        normal=1j*tangent
        q0=z-w*normal*.5
        q1=z+w*normal*.5
        a,b=np.minimum(q0.real,q1.real),np.maximum(q0.real,q1.real)
        c,d=np.minimum(q0.imag,q1.imag),np.maximum(q0.imag,q1.imag)
        x0=np.maximum(0,np.minimum(a[1:],a[:-1]).astype('i')-1)
        x1=np.minimum(self.W,np.maximum(b[1:],b[:-1]).astype('i')+2)
        y0=np.maximum(0,np.minimum(c[1:],c[:-1]).astype('i')-1)
        y1=np.minimum(self.H,np.maximum(d[1:],d[:-1]).astype('i')+2)
        dx=(x1-x0).clip(0); dy=(y1-y0).clip(0)
        count=dx*dy
        offsets=count.cumsum()
        if not offsets[-1]:return
        k=np.repeat(np.arange(len(count),dtype='i'),count)
        j=np.arange(len(k),dtype='i')-(offsets-count).astype('i')[k]
        x=x0[k]+j%dx[k]
        y=y0[k]+j//dx[k]
        p=x.astype('f')+.5+1j*(y.astype('f')+.5)
        da=((p-z[k])*tangent[k].conj()).real
        db=((z[k+1]-p)*tangent[k+1].conj()).real
        good=(da>=0)&(db>0)
        f=da[good]/(da[good]+db[good])
        k=k[good]
        v=((p[good]-mix(z[k],z[k+1],f))*mix(normal[k],normal[k+1],f).conj()).real
        v=.5+v/np.maximum(.01,mix(w[k],w[k+1],f))
        u=(k.astype('f')+f)/(len(z)-1)
        v=v+.019*sin(13*u+seed)+.012*cos(29*u+seed*6)
        keep=(v>0)&(v<1)
        y=y[good][keep];x=x[good][keep]
        u=u[keep];v=v[keep]
        if turn:v=1-v
        m=mix(uv[0],uv[1],u)
        if key=='rope' and (max(uv)>1 or min(uv)<0):
            # A phase matched repeat, spanning six full lays.
            m=(105+np.mod(m*1254,738))/1254
        den,l,n=sample(tex[key],m,v).T
        if key!='rope':
            l=(l+val).clip(3,251)
        elif val!=INK:
            l=(l+val-INK).clip(5,235)
        if loss>0:
            # Stagger erosion along the length. The source noise never changes
            # with the frame, even as the stroke turns.
            n+=.096*sin(27*u+seed)+.06*sin(52*u+seed*3+v*3)
            den*=sm(loss-.13,loss+.16,n)
        if edge:
            den*=sm(0,edge,np.minimum(u,1-u))
        den*=alpha
        if val<0:
            # A near-empty split brush lifts pigment clear back to the stone.
            self.l[y,x]*=1-den
            self.a[y,x]*=1-den
            return
        self.l[y,x]=self.l[y,x]*(1-den)+den*l
        self.a[y,x]=self.a[y,x]*(1-den)+den
    def line(self,z,width,val,alpha=1,profile=None):
        if alpha<=.005 or width<.02:return
        z=np.asarray(z)*self.S
        n=len(z)
        if profile is None:
            profile=.13+.87*np.maximum(0,np.sin(np.linspace(0,PI,n)))**.65
        w=width*self.S*profile
        if np.max(w)<1.4:
            alpha*=min(1,np.max(w)/1.4)
            w=w*1.4/max(.01,np.max(w))
        tang=np.gradient(z)
        offset=.5j*w*tang/np.maximum(.001,abs(tang))
        verts=np.r_[z+offset,(z-offset)[::-1]]
        self.pen.polygon(list(zip(verts.real.tolist(),verts.imag.tolist())),
                         fill=(int(val),int(255*sat(alpha))))
    def chip(self,p,r,val,alpha=1,angle=0,stretch=1,style=0):
        if alpha<=.005 or r<.06:return
        q=p*self.S
        r*=self.S
        if r<.92:alpha*=r/.92;r=.92
        if q.real<-r*stretch or q.real>self.W+r*stretch or q.imag<-r*stretch or q.imag>self.H+r*stretch:return
        col=(int(val),int(255*sat(alpha)))
        if stretch<1.18 and r<5:
            self.pen.ellipse((q.real-r,q.imag-r,q.real+r,q.imag+r),fill=col)
        else:
            a=bead[style%len(bead)]
            verts=q+r*(a.real*stretch+1j*a.imag)*rot(angle)
            self.pen.polygon(list(zip(verts.real.tolist(),verts.imag.tolist())),fill=col)
    def finish(self):
        self.flush()
        # Truncate invisible dust in the safety band, feather on the inside.
        def down(ch):
            return np.asarray(Image.fromarray(ch).resize((self.w,self.h),Image.Resampling.BOX))
        A=down(self.a)
        v=down(self.l)/np.maximum(1.e-7,A)
        y,x=np.ogrid[:self.h,:self.w]
        margin=np.minimum(np.minimum(x,self.w-1-x),np.minimum(y,self.h-1-y))
        a=np.rint(255*A*sm(6,15,margin)).clip(0,255).astype('uint8')
        # Neutral warm black, untreated flax and a warm white, no amber light.
        v=np.clip(v,3,248)
        warmth=np.minimum(v*.078,10)
        rgb=np.stack([v+warmth*.46,v,v-warmth*.79],axis=-1)
        return np.dstack((np.rint(rgb).clip(0,255).astype('uint8'),a))

# The leading bulb of each drop stays round as the trailing thread stretches.
ang=np.arange(18)*TAU/18
bead=[]
for j in range(8):
    R=np.random.default_rng(180+j)
    bead.append((cos(ang)+1j*sin(ang)*(1+.37*cos(ang)))*R.uniform(.92,1.1,len(ang)))
u=np.linspace(0,1,101)
s=np.linspace(0,1,29)
v=np.linspace(0,1,13)
def rng(seed):return random.Random(seed)
def ridge(u,seed):
    return .55*sin(u*15+seed*1.7)+.3*sin(u*31+seed*7)+.15*cos(u*67+seed*3.7)
def unit(z):
    return z/np.maximum(1.e-4,abs(z))
def filament(C,z,width,val,alpha,seed,fray,amount=7):
    # Shed individual, irregularly spaced bristles from a moving path.
    R=rng(seed)
    for _ in range(amount):
        j=R.randrange(0,len(z)//2)
        k=R.randrange(max(j+4,len(z)//2+1),len(z)+1)
        p=z[j:k]
        local=np.linspace(0,1,len(p))
        bend=R.uniform(-1,1)+ridge(local*.45,R.random()*13)*.31
        p=p+1j*unit(np.gradient(p))*fray*bend
        C.line(p,width*R.uniform(.35,1.2),val,alpha*R.uniform(.42,1))
def cord(C,z,w,alpha,loss,seed,repeat=1.5,fuzz=1,frayed=False):
    n=1j*unit(np.gradient(z))
    b=np.linspace(0,1,len(z))
    w=w*(1+.05*ridge(b,seed))*(.08+.92*sm(0,.156,b))
    # A dry rub under the cord, isolated light fibres, then the twisted core.
    C.brush(z+n*w*.24,3.15*w,'dry',SOOT,.52*alpha,loss*.88,seed,turn=seed%2)
    C.brush(z-n*w*.3,2.85*w,'dry',SILVER,.8*alpha,loss*.97,seed+3,(1,0))
    C.brush(z,w*2.66,'rope',INK,alpha,loss,seed,
            (0,1) if frayed else (seed*.173+1,seed*.173+1+repeat),edge=.045)
    filament(C,z,1.1,FLAX,alpha*sat(1.3-loss*1.4),seed,w.mean()*.93*fuzz,6)
    filament(C,z,1.23,SOOT,alpha*sat(1.25-loss*1.4),seed+315,w.mean()*1.35*fuzz,4)
    C.flush()
def frizz(C,p,d,length,width,count,seed,alpha,open_amt=1):
    R=rng(seed)
    for i in range(count):
        spread=R.uniform(-1,1)
        a=R.uniform(0,TAU)
        l=length*R.uniform(.3,1.15)
        wander=sin(s*R.uniform(3,11)+a)-sin(a)
        y=width*spread*(.21+open_amt*s**1.48)+l*.046*wander*s**.65
        z=p+d*(l*s+1j*y)
        ink=R.choice([INK,SOOT,SOOT,96,FLAX,SILVER])
        C.line(z,R.uniform(.66,2.45),ink,alpha*R.uniform(.5,1),1-.98*s**.86)
    C.flush()
def whipping(C,p,d,w,alpha,seed,loss):
    # A short serving knotted around a bight, viewed from the side.
    for j in range(5):
        q=p+(j-2)*w*.25*d
        z=q+d*w*(.2*(s-.5)+.1*sin(PI*s)+1j*(s-.5)*(1.05+.21*sin(j)))
        C.line(z,.44*w,17,alpha)
        C.line(z-d*.05*w,.21*w,132 if j!=1 else 96,alpha)
        C.line(z[:19]-d*.105*w,.062*w,221,alpha*.94)
        filament(C,z,1.06,64,alpha*.85,23+j,w*.18,3)
    C.flush()

# ----- The Gatherer --------------------------------------------------------
def noose(C,t):
    phase=TAU*t
    a=-.67+phase-.3*math.sin(phase)
    o=256+256j
    d=rot(a)
    # Rough dry circular tracks ride on a shorter period than the eye.
    for j,(r,span,gap,w) in enumerate([(216,2.54,0,39),(202,2.05,3.2,30),
                                        (179,1.85,4.4,11),(225,1.15,2.4,12)]):
        theta=2*phase-.36*sin(phase)+gap-u*span
        rad=r+6*sin(4*u+j)+3*ridge(u,j)
        z=o+rot(theta)*rad
        C.brush(z,w*(1.1-.55*u),'dry',32,.86,.15,j+1)
        C.brush(z+rot(theta)*5,w*.49,'dry',SILVER,.73,.26,j+2)
        filament(C,z,1.2,61,.78,41+j,12,8)
    C.flush()
    # A teardrop loop, crossed throat and free end. The standing part
    # recedes inward to the winch hub, leaving the eye open.
    turn=2*PI*u
    loop=d*((-8+176*cos(turn)+11*sin(2*turn))
            +1j*(sin(turn)*(138-48*cos(turn))+12*cos(turn)+6*sin(3*turn)))
    z=o+loop+3.2*d*ridge(u,6)
    tail=o+d*bez(u,4+10j,68+57j,113-29j,174+15j)
    cord(C,tail,14,.96,0,11,.59)
    C.brush(z-1j*unit(np.gradient(z))*6,53,'dry',32,.83,.06,24,edge=.055)
    cord(C,z,18,.99,0,7,2.23,1.36)
    free=o+d*bez(s,142-3j,186+31j,202+23j,203-29j)
    cord(C,free,15,.98,0,3,.47,frayed=True)
    whipping(C,o+d*(164+12j),d,29,.99,0,0)
    frizz(C,free[-4],d*rot(-1.38),59,19,24,5,.9)
    R=rng(23)
    for i in range(112):
        q=R.choice([.12,2.95,4.9])+R.gauss(0,.37)
        g=rot(q+a+(phase if i%2 else 0))
        p=o+g*R.uniform(181,232)
        C.chip(p,R.uniform(.35,1.34),R.choice([12,35,81,FLAX,SILVER]),.76,
               np.angle(g)+1.42,R.uniform(1.4,6),i)

def dust(C,t,alpha):
    R=rng(142)
    for j in range(4):
        z=(45+u*419+20*t)+1j*(175+j*5-11*t+ridge(u,j)*5)
        w=(24+53*t)*(1+.6*ridge(u,j+1))
        C.brush(z,w,'wash', [102,209,69,171][j],alpha*.74,t*.64,13+j,edge=.09)
    for j in range(5):
        z=54+u*404+27*t+1j*(179+2.3*j+ridge(u,j+6)*2)
        C.brush(z,6+j*.8,'dry',54 if j%2 else 209,alpha*.78,t*.92,42+j,(1,0))
    for i in range(119):
        p=R.uniform(77,459)+1j*R.uniform(167,191)
        vel=R.uniform(17,121)-1j*R.uniform(19,134)
        pos=p+vel*ballistic(t,2)+48j*t*t
        C.chip(pos,R.uniform(.45,2.1),R.choice([48,77,94,155,214]),alpha*R.uniform(.32,.88),
               R.random()*TAU,R.uniform(1,2.8),i)
    C.flush()

def lash(C,t):
    f=sm(.08,1.06,t)
    a=(1-.96*f)*(1-.16*sm(.09,.32,t))
    loss=.95*f
    dust(C,t,(.8+.2*sm(0,.22,t))*a**.74)
    def path(b,time):
        reach=390+53*(1-math.exp(-10*time))-38*sm(.35,1,time)
        # A pulse moves down the rope before the slack settles onto stone.
        height=172-(1-b)**1.52*63*(1-.64*time)
        height+= (47*(1-b)+29*b)*(1-.74*time)*sin(TAU*(1.56*b-.51+.46*time))
        height-=18*sm(.76,1,b)
        return 23+reach*b+1j*height
    z=path(u,t)
    for i in range(3):
        prev=path(u,max(-.025,t-.033*(i+1)))+1j*(-7*i-8)*(1-.5*t)
        C.brush(prev,(1-.6*u)*(35+i*9),'dry',58 if i!=1 else 197,.63*a,loss,8+i,(1,0),edge=.18)
    cord(C,z,(24-10*u)*(1-.54*f),a,loss,31,1.55,1.35)
    tip=unit(z[-1]-z[-3])
    whipping(C,z[-5],unit(z[-3]-z[-6]),15*(1-.3*f),a*(1-f),38,loss)
    frizz(C,z[-4],tip,48-17*t,16,26,88,a*(1-f),1+t)
    R=rng(85)
    for i in range(76):
        from_tip=R.uniform(.905,1.016)
        p=path(from_tip,0)+1j*R.uniform(-15,12)
        vel=R.uniform(78,245)+1j*R.uniform(-344,63)
        now=p+vel*ballistic(t,2.62)+95j*t*t
        length=R.uniform(4,35)
        tilt=R.uniform(-1.45,.48)+t*R.uniform(-2,2)
        val=R.choice([16,44,43,107,174,201])
        curve=length*rot(tilt)*(v+1j*.064*sin(PI*v))
        C.line(now+curve,R.uniform(.59,2.12),val,(1-sm(R.uniform(.17,.51),1.05,t))*.95)

def snap(C,t):
    o=256+256j
    d=rot(-.44)
    k=1-math.exp(-5.4*t)
    loss=sm(.17,1.05,t)
    a=(1-.98*loss)
    for j in range(2):
        g=d*(1 if j else -1)
        # Both loose ends remain inside frame. Bending wave follows recoil.
        curl=(1-math.exp(-9*t))*(1.28 if j else .93)
        pull=10+102*k-17*sin(2.7*PI*t)
        z=o+g*(mix(241,pull,u)+1j*(9*u+curl*(42*sin(4.1*u-2.8*t)*u+49*u**5)))
        z+=1j*(27*t*t*u)
        for i in range(3):
            Z=z+g*(1j*(i+1)*u*13*curl-(6+i*9)*u)
            C.brush(Z,35,'dry',184 if i==1 else 43,.56*a,loss,i+10,(1,0),edge=.21)
        cord(C,z,29-6*loss,a,loss,41+3*j,1.12,1.4,True)
        frizz(C,z[-17],unit(z[-1]-z[-10]),43+29*k,14+19*k,31,49+j,a*(1-.53*loss))
    # A fan of sheared straw. Individual strands tumble under gravity.
    R=rng(123)
    for i in range(205):
        j=R.choice([-1,1])
        q=R.gauss(0,.43)+(1.55 if i%4 else .24)
        g=j*d*rot(q)
        start=o+g*R.uniform(2,63)+d*R.gauss(0,14)
        vel=g*R.uniform(49,441)+37-42j
        r=t+.043
        now=start+vel*ballistic(r,2.48)+1j*R.uniform(69,173)*r*r
        ln=R.uniform(9,74) if i<66 else R.uniform(2,15)
        val=R.choice([21,29,53,65,93,148,184,207])
        swirl=R.uniform(-2,2)
        m=1-sm(R.uniform(.14,.62),R.uniform(.84,1.16),t)
        alpha=R.uniform(.6,1)*m
        p=now+g*rot(swirl*(.16+t*1.6))*ln*(s-.5+1j*sin(PI*s*1.29)*(.076+.125*t)*swirl)
        C.line(p,R.uniform(.67,2.65),val,alpha)
        if i<27:C.line(p+1j*2,1.2,192,alpha*.75)
    # Short loose filaments stay airborne long after the heavy ends recoil.
    for i in range(79):
        g=d*rot(R.gauss(1.55,.55))*R.choice([-1,1])
        p=o+g*(R.uniform(24,77)+R.uniform(24,200)*ballistic(t))+1j*89*t*t
        C.chip(p,R.uniform(.38,1.34),R.choice([18,24,68,145,196]),
               (1-sm(.36,1.04,t))*.87,np.angle(g)+t*2,R.uniform(1,4),i)

def sweep(C,t):
    f=.92*sm(.064,1.18,t)
    a=(1-.93*f)*(1-.24*sm(.12,.49,t))
    o=255+40j
    # Four separated lays sweep the lower half of the winch's footprint.
    def band(j,s,t):
        end=1.025-.291*math.exp(-12*t)-.052*j+.012*t
        start=.012+j*.013+.55*t**1.45
        phi=PI*(1-mix(start,end,s))
        r=220-j*31+4*sin(t*3+j)+2*ridge(s*.54,j)
        return arc(o,r,r*.815,phi)+1j*j*.49
    for j in range(3,-1,-1):
        z=band(j,u,t)
        w=(14-1.82*j)*(.45+.55*sin(PI*u*.72))*(1-.62*f)
        C.brush(z+1j*unit(np.gradient(z))*6,w*2.9,'dry',51,.48*a,f,j+4,(1,0))
        cord(C,z,w,a*(1-j*.055),f,j+5,1.7-j*.1,.89)
        end=unit(z[-1]-z[-3])
        frizz(C,z[-3],end,32,11,16,76+j,a*a)
    R=rng(88)
    for i in range(106):
        j=R.uniform(-.32,3.2)
        q=R.uniform(.12,.99)*(.81+.19*(1-math.exp(-11*t)))
        p=band(j,q,.15)
        angle=PI*(1-q)+TAU*.7
        vel=R.uniform(35,142)*rot(angle+R.gauss(0,.32))
        p+=vel*ballistic(t,2.8)+R.gauss(0,13)*rot(angle+1.57)
        C.chip(p,R.uniform(.34,1.4),R.choice([21,53,87,161,213]),a**.87,angle,R.uniform(2,9),i)

def unwind(C,t):
    o=256+256j
    ang=-.76+TAU*(t+.026*sin(PI*t))
    f=.86*sm(.06,1.23,t)
    a=(1-.9*f)*(1-.71*sm(.64,1.042,t))
    # The outside fence has constant radius throughout the turn.
    for j in range(6):
        q=ang+TAU*j/6-u*1.58
        r=212+5*sin(7*u+3*j)+3*ridge(u,j)
        z=o+rot(q)*r
        C.brush(z,44-16*u,'dry',28,.85*a,.87*f,j*13)
        C.brush(z+rot(q)*6,24,'dry',206,.87*a,.91*f,j+9)
        filament(C,z,1.25,SOOT,a*(1-f),33+j,16,5)
    C.flush()
    for j,gap in enumerate([0,1.83,3.64,4.05]):
        b=ang+gap
        n=rot(b)
        r=[40,62,47,76][j]+[165,148,149,132][j]*(1-(1-u)**1.8)
        theta=b-.13*u-[1.39,.91,1.15,.73][j]*u**2.86
        z=o+rot(theta)*r
        # A shorter brush image behind each rope spans part of the shutter.
        for l in range(1,4):
            C.brush(o+rot(theta-.094*l)*r,(1-.53*u)*(29+8*l),'dry',
                    180 if l==1 else 42,a*(.43-.067*l),f+.12,j*6+l,edge=.21)
        w=[21,13,17,10][j]*(1-.42*u)*(1-.56*f)
        C.brush(z+rot(theta)*6,4.8*w,'dry',45,.76*a,f,j*7+5,(1,0),edge=.18)
        cord(C,z,w,a,f,14+j,.96,1.21)
        frizz(C,z[-4],unit(z[-1]-z[-5]),46,13,17,j+91,a*a)
    R=rng(54)
    for i in range(149):
        q=R.random()*TAU+ang*.65
        p=o+rot(q)*(R.uniform(175,224)+21*t)
        C.chip(p,R.uniform(.35,1.29),R.choice([19,54,116,185,210]),.83*a,q+1.73,R.uniform(1.4,6),i)

# ----- The Shadow ---------------------------------------------------------
def droplet(C,p,r,alpha,dir=0,stretch=1,seed=0,light=.7):
    if r>.78:
        C.chip(p+(.14+.28j)*r,r*1.22,228,alpha*light,dir,stretch*.98,seed)
    C.chip(p,r,9+seed%18,alpha,dir,stretch,seed)
def splinters(C,path,t,seed,amount,speed,fall,scale,side=-1):
    R=rng(seed)
    for i in range(amount):
        # Clusters at two break points, with a thinner scatter between them.
        f=R.choice([R.uniform(.03,.829),R.uniform(.05,.31),R.uniform(.12,.35)])
        p=path(f)
        d=unit(path(f+.002)-p)
        vec=d*rot(side*R.gauss(.75,.79))
        start=p+vec*R.uniform(3,39)+1j*R.gauss(0,6)
        velocity=vec*speed*R.uniform(.17,1)
        now=start+ballistic(t,4)*velocity+1j*fall*t*t*R.uniform(.51,1.36)
        alpha=R.uniform(.62,.99)*(1-sm(R.uniform(.23,.61),R.uniform(.83,1.1),t))
        r=(.36+R.random()**2.9*scale)*(1-.6*t*t)
        stretch=1+(1-.8*sm(0,.54,t))*R.random()**2*3.7
        droplet(C,now,r,alpha,np.angle(vec),stretch,i,.56*sm(16,42,abs(now-p)))
    C.flush()

def light(C,t):
    a=1-.96*sm(.081,1.16,t)
    f=.91*sm(.095,1.26,t)
    def path(b):
        return bez(b,31+169j,153+197j,378+139j,485+33j)
    start=.014+.54*t**1.46
    end=1-.29*math.exp(-14*t)
    b=mix(start,end,u)
    z=path(b)+1j*(9*math.exp(-8*t)-12*t)
    n=1j*unit(np.gradient(z))
    w=(2.7+41*sin(PI*u)**.87*(.83+.35*u))*(1-.55*f)
    # A sharp pale belly and a black pointed lift off the paper.
    C.brush(z-n*w*.31,w*1.57,'dry',63,.5*a,f,14)
    C.brush(z+n*w*.19,w*1.28,'wet',PAPER,.95*a,f*.95,7)
    C.brush(z+n*w*.19,w*1.49,'dry',PAPER,.92*a,f,9,(1,0))
    C.brush(z-n*w*.07,w,'wet',8,a,f,7)
    C.brush(z-n*w*.15,w*.89,'dry',10,.9*a,f,10,(1,0))
    # Broken tip follows the sword. The free end gives up separate beads.
    C.line(z-n*.57*w,2.15,19,a*a)
    C.line(z+n*.49*w,1.95,236,.87*a*a)
    filament(C,z,1.06,24,a*a,441,22,6)
    C.flush()
    C.brush(path(u*.44+.005)+41*ballistic(t,3)+1j*(26*t*t-3),76*(1-.56*f),
            'spray',15,.84*a,f,6,(0,.99),edge=.05)
    splinters(C,path,t,45,111,178,31,3.22)

def heavy(C,t):
    # A descending chop. Drag the loaded brush downhill and peel away the rim.
    h=.88*sm(.068,1.23,t)
    a=(1-.97*h)*(1-.205*sm(.085,.255,t))
    def path(b):
        return bez(b,36+62j,139+79j,272+167j,477+125j)
    end=1-.218*math.exp(-13*t)
    start=.41*t**1.53
    z=path(mix(start,end,u))+(8+12j)*t-6j*math.exp(-10*t)
    n=1j*unit(np.gradient(z))
    w=(6+99*sin(PI*u)**.95*(1.22-u*.51))*(1-.52*h)
    C.brush(z-n*w*.32,w*1.15,'wash',41,.79*a,h*.86,5)
    C.brush(z+n*w*.17,w*1.14,'wet',232,.89*a,.04+h*1.15,6)
    C.brush(z-n*w*.17,w*1.32,'dry',226,.96*a,h+.18,19,(1,0))
    C.brush(z+n*w*.32,w*1.11,'dry',PAPER,.92*a,h+.1,3)
    C.brush(z,w,'wet',9,.97*a,h,16,(.99,.02))
    C.brush(z-n*w*.18,w*1.09,'dry',9,.89*a,h,11)
    C.brush(z+n*w*.015,w*.98,'dry',14,.85*a,h*.93,6,(1,0))
    C.brush(z+n*w*.24,w*.55,'dry',18,.86*a,h,12)
    filament(C,z,2,9,a*a,3,47,8)
    C.flush()
    C.brush(path(.08+.87*u)+39*ballistic(t,2.7)+27j*t*t,113*(1-.35*h),'spray',8,.94*a,h,13)
    # Flying white through the body of the cut. Uneven holes re-expose the foe.
    C.brush(z-n*w*.086,w*.46,'dry',-1,.67,.16,23,(1,0),edge=.31)
    C.brush(z+n*w*.17,w*.16,'dry',-1,.77,.15,18,edge=.28)
    C.brush(z+n*w*.318,w*.29,'dry',-1,.57,.28,12,(1,0),edge=.18)
    # Gravity draws the liquid out of the lower edge. The necks thin, then
    # detach and leave drops in free fall.
    R=rng(24)
    for i in range(32):
        b=R.uniform(.16,.93)
        p=path(b)+complex(8*t,(7+sin(PI*b)*14)+t*13)
        length=R.uniform(24,113)*(1-.54*b)+8
        starttime=R.uniform(-.07,.25)
        age=sat((t-starttime)*1.32)
        ln=length*(.11+.89*(1-(1-age)**2.7))
        drop=R.uniform(.69,4.4)*(1-b*.39)
        detach=sm(.47,.9,age)
        z=p+1j*(mix(detach*.94,1,s)*ln+43*detach**2)+s**.4*R.uniform(-4,9)+ridge(s*.28,i)*.91
        strength=R.uniform(.69,1)*(1-sm(R.uniform(.24,.5),R.uniform(.84,1.2),t))
        prof=.3+1.26*(1-s)**6+.5*s**8
        C.line(z[10:]+1.13,drop*1.55,216,strength*.7,prof[10:])
        C.line(z,drop*1.2,INK,strength,prof)
        droplet(C,z[-1],drop*.83,strength,1.53,1.56-.53*detach,i,.53*sm(24,50,ln))
    C.flush()
    splinters(C,path,t,551,152,217,58,3.93,1)

def ward(C,t):
    o=256+252j
    close=1-math.exp(-17*t)
    expand=1-math.exp(-2.52*t)
    decay=.86*sm(.08,1.19,t)
    a=(1-.97*decay)*(1-.245*sm(.098,.251,t)-.113*sm(.218,.35,t))*(1-.67*sm(.7,1,t))
    # Wash beneath the catch. A translucent hollow centre leaves the palm visible.
    radius=101+23*(1-close)+55*expand
    z=o+np.linspace(-1,1,33)*radius*.94
    q=np.linspace(0,PI,33)
    C.brush(z,radius*2.2*sin(q)**.53,'wash',64,a*.9,decay+.1,21)
    C.brush(z+9j,radius*1.95*sin(q)**.5,'dry',42,.55*(1-decay)**3,decay+.19,2)
    # Two unequal commas wrap around the wrist. Open, close and release.
    for j in range(2):
        b=.49+PI*j+(1.1*t)+.61*(close-1)
        theta=b-u*((2.41+.96*close)+.11*j)
        r=radius-6*j+5*ridge(u*.7,j)
        z=o+r*rot(theta)
        w=(77-12*j)*(1-.69*u**1.3)*(1-.59*decay)
        C.brush(z+(w*.14)*rot(theta),w*1.36,'wet',PAPER,.84*a,decay+.06,j+3,edge=.061)
        C.brush(z,w*1.34,'dry',222,.9*a,decay,j+3)
        C.brush(z,w,'wet',8,.97*a,decay,j*6+5,edge=.053)
        C.brush(z-rot(theta)*w*.19,w*1.24,'dry',11,.94*a,decay,j+2)
        filament(C,z,1.9,INK,a*a,13+j,37,9)
        C.flush()
    # Thin capillary rings move independently of the turning mass.
    for j in range(3):
        r=[133+104*expand,92+111*expand,46+101*expand][j]
        for i in range(2):
            angle=(i*PI+.86+j*2.1+.5*t)-u*(3.04+.21*i)
            z=o+(r+2.3*ridge(u,j*2+i))*rot(angle)
            w=(1.2-.9*u)*[19,23,14][j]*(1-.4*decay)
            C.brush(z+rot(angle)*3,w*1.24,'dry',PAPER,a*.86,.81*decay,j*4+i)
            C.brush(z,w,'wet',15,.95*a,.94*decay,j*2+i)
            C.line(z+rot(angle)*10,1.6,21,.86*a)
        C.flush()
    # An uneven contact print left by the palm underneath the wash.
    press=(1-sm(.09,.61,t))*.94
    if press>.005:
        g=rot(.24-.17*close)
        center=o+17j
        z=center+g*(-14-43j+(7+105j)*s)
        C.brush(z,132*(.68+.36*sin(PI*s)),'wet',9,press,.12+decay,6)
        C.brush(z+g*20,113*(1-.7*s),'dry',9,press,.1+decay,45)
        for j,(x,y,l,width) in enumerate([(-32,-22,-42,21),(-14,-24,-58,22),(6,-23,-63,23),(26,-21,-55,25),(29,13,-39,27)]):
            b=s*(complex((j-1.6)*9 if j<4 else 35,l))+complex(x,y)
            p=center+g*(b+2*sin(s*PI))
            C.brush(p,width*(1.25-.26*s),'wet',9,press,.07+decay,j)
            C.chip(p[-3],width*.246,14,press,np.angle(p[-1]-p[-3]),1.18,j)
        C.flush()
    R=rng(493)
    for i in range(131):
        q=R.choice([.4,.52,3.89,5.1])+R.gauss(0,.28)
        g=rot(q)
        p=o+g*(R.uniform(104,173)+R.uniform(18,162)*ballistic(t,2.18))
        p+=1j*(42*t*t+R.uniform(11,66)*ballistic(t))*g
        droplet(C,p,(.55+R.random()**3*4.83)*(1-.58*decay),a*.96,q+.59,
                R.uniform(1,2.7)-.28*t,i)

shade=mask(runner.resize((628,518),Image.Resampling.LANCZOS))
shade_noise=noise(628,518,622,[(6,33,.127),(15,59,.11),(62,175,.12),(320,485,.074)])
shadow=np.dstack((shade,shade_noise+.56,np.asarray(runner.resize((628,518)),dtype='f')))
def leap(C,t):
    # Material coordinates for fragments pulled from the back. They accelerate
    # through the waist and rejoin just behind the head, then evaporate.
    progress=1-(1-t)**1.72
    split=sin(PI*sm(.012,.73,t))**1.32
    fade=sm(.73,1.081,t)
    a=(1-.98*fade)*(1-.19*sm(.09,.29,t)-.27*sm(.26,.72,t))
    x=129+267*progress
    y=132-21*sin(progress*PI)
    S=C.S
    def figure():
        Y,X=np.mgrid[:C.H,:C.W].astype('f')/S
        # Advect the silhouette along fine bands in material space.
        v=(Y-y)/168+.5
        band=.44*sin(v*23-.8)+.16*sin(v*56)+.11*cos(v*105)
        U=(X-x+split*(38+band*29))/(196+61*split)+.5
        V=v+split*(.021*sin(4*U+v*7)+.013*cos(12*U+4*v))
        m=(U>0)&(U<1)&(V>0)&(V<1)
        l,n,k=sample(shadow,U[m],V[m]).T
        tear=split*(.72-.28*sm(.54,.94,U[m]))+fade*.82
        l*=sm(tear-.11,tear+.17,n)
        im=np.zeros_like(Y)
        im[m]=l
        blur=Image.fromarray((im*255).astype('uint8')).filter(ImageFilter.MaxFilter(2*S+1))
        rim=np.array(blur,dtype='f')/255
        C.lay(227,(.89-.418*split)*a*rim)
        C.lay(9,.96*a*im)
    R=rng(621)
    # Different launch and landing times for individual locks of ink.
    for i in range(18):
        sy=R.uniform(-79,82)
        ey=sy*.72+R.uniform(-11,11)
        rise=R.uniform(-18,12)
        phase=R.uniform(.0,.23)
        left=R.uniform(14,86)+342*sm(.1+phase,.94,t)
        start=left+1j*(139+sy+24*t*t)
        end=complex(x+ey*.36*-1+R.uniform(-66,36),y+ey)
        p=bez(s,start,start+(end-start)*.41+1j*(rise-35*progress),
              end-(end-start)*.27+1j*(rise+22*sin(phase*29+4*t)),end)
        p+=1j*ridge(s*.72,i)*3
        w=(.26+.74*s**.84)*R.uniform(10,43)*(1-.76*fade)
        strength=(.95-.25*sm(.09,.23,t))*(1-sm(.31+phase,.92,t))**1.32
        C.brush(p+2.2j,w*1.115,'dry',228,strength*(.88-.32*split),fade+.12,i,(1,0))
        C.brush(p,w,'wet' if i%3 else 'dry',12,strength*.96,fade,i,(1,0))
        filament(C,p,1.46,17,strength,i+117,11,3)
    C.flush()
    figure()
    for i in range(126):
        sy=R.uniform(-74,88)
        frac=R.uniform(0,.75)
        pos=sm(frac-.25,frac+.66,t)
        p=complex(mix(R.uniform(28,138),x+R.uniform(-65,33),pos),133+sy)
        p+=-1j*sin(PI*pos)*R.uniform(-17,48)+6j*t*t
        alpha=(1-sm(.34+frac*.27,1.01,t))*(1-.42*split)*R.uniform(.55,1)
        droplet(C,p,R.uniform(.36,2.46)*(1-.55*t),alpha,R.gauss(-.06,.18),
                1+R.random()*4*split,i,.49)

DRAW=dict(zip(FX,(noose,lash,snap,sweep,unwind,light,heavy,ward,leap)))

def bleed(rgba):
    """Extend straight colours into the gutters of each cell independently.
    Jump flooding starts with an exact horizontal nearest neighbour pass.
    Distances in the other axis use a binary search from coarse to fine."""
    a=rgba[:,:,3]
    h,w=a.shape
    y,x=np.indices(a.shape,dtype=np.int32)
    left=np.maximum.accumulate(np.where(a,x,-2048),axis=1)
    right=np.minimum.accumulate(np.where(a,x,2048)[:,::-1],axis=1)[:,::-1]
    best=np.where(x-left<right-x,left,right)
    dist=(x-best)**2
    source=np.where((best>=0)&(best<w),y*w+best,-4096*w)
    for d in [1<<i for i in reversed(range((h-1).bit_length()))]+[1,2,1]:
        for sign in (1,-1):
            other=np.roll(source,d*sign,axis=0)
            r=(other//w-y)**2+(other%w-x)**2
            win=r<dist
            dist=np.where(win,r,dist)
            source=np.where(win,other,source)
    rgba[:,:,:3]=rgba.reshape(-1,4)[source,:3]
    return rgba

def render(name,scale,quick):
    meta=FX[name]
    n,h=meta['frames'],meta['height']
    atlas=Image.new('RGBA',(2048,h*meta['rows']))
    start=time.monotonic()
    for i in range(n):
        t=i/(n if meta['loop'] else n-1)
        canvas=Painting(h,scale)
        DRAW[name](canvas,t)
        rgba=canvas.finish()
        # Keep the impact on frame two even when the thread fan grows wider.
        if name=='ink-leap':
            gain=1-.12*sm(.095,.24,t)-.06*sm(.28,.41,t)
            rgba[:,:,3]=np.rint(rgba[:,:,3]*gain).astype('uint8')
        if not quick:
            bleed(rgba)
            assert rgba[:,:,0].min()>0
        atlas.paste(Image.fromarray(rgba),((i%4)*512,(i//4)*h))
    if n%4 and not quick:
        # Extend the last valid edge into unused, fully transparent cells.
        right=n%4*512
        y=(n//4)*h
        edge=atlas.crop((right-1,y,right,y+h)).convert("RGB").resize((2048-right,h))
        edge.putalpha(0)
        atlas.paste(edge,(right,y))
    atlas.save((REV if quick else OUT)/meta['file'],compress_level=2 if quick else 7)
    print('%-17s %5.2fs'%(name,time.monotonic()-start),flush=True)

# ----- Contact prints, temporal checks and the review player ------------------
def frames(folder):
    seq={}
    for name,m in FX.items():
        atlas=Image.open(folder/m['file']).convert('RGBA')
        h=m['height']
        assert atlas.size==(2048,h*m['rows'])
        seq[name]=[]
        for j in range(m['frames']):
            x=(j%4)*512;y=(j//4)*h
            frame=atlas.crop((x,y,x+512,y+h))
            box=frame.getbbox()
            assert box and min(box[0],box[1],512-box[2],h-box[3])>=6,(name,j,box)
            seq[name].append(frame)
    return seq

def stone(dark):
    # Mottled stone from the paving in ref 3, with a little paper tooth.
    stone=Image.open('refs/3.jpg').convert('L').crop((48,637,636,909))
    tile=ImageOps.fit(stone,(720,414),method=Image.Resampling.LANCZOS)
    field=np.array(tile.filter(ImageFilter.GaussianBlur(1.2)),dtype='f')
    field-=field.mean()
    patina=noise(720,414,46,[(9,5,1.85),(43,21,1.43),(131,79,1.65),(720,414,2.87)])
    color=[42,41,39] if dark else [212,206,194]
    a=(field*(.46 if dark else .58)+patina)[...,None]+color
    return Image.fromarray(a.clip(0,255).astype('uint8'))

grounds=[stone(False),stone(True)]
def font(px,serif=False):
    for f in (['/System/Library/Fonts/Supplemental/Baskerville.ttc','DejaVuSerif.ttf'] if serif else
              ['/System/Library/Fonts/Supplemental/Arial.ttf','DejaVuSans.ttf']):
        try:return ImageFont.truetype(f,px)
        except OSError:pass
    return ImageFont.load_default(size=px)
def paste(dst,src,x,y,w,h=None):
    if h is None:h=round(w*src.height/src.width)
    src=src.resize((w,h),Image.Resampling.LANCZOS)
    dst.paste(src,(x,y),src)
def inspect(seq):
    # Review all exposures, on stone and with the camera views behind them.
    rows=[(name,ar) for name,ar in seq.items()]
    H=sum(190 if ar[0].height==512 else 105 for name,ar in rows)
    for tone in (0,1,2):
        book=Image.new('RGB',(12*184,H),'#181715')
        y=0
        for name,ar in rows:
            square=ar[0].height==512
            h=184 if square else 99
            for i,im in enumerate(ar):
                if tone==2:
                    bg=Image.new('RGB',(184,h),'#141310')
                    if i<len(ar)-1 or FX[name]['loop']:
                        nex=ar[(i+1)%len(ar)]
                        diff=ImageChops.difference(im.getchannel('A'),nex.getchannel('A'))
                        bg=Image.merge('RGB',[diff]*3).resize(bg.size)
                else:
                    bg=ImageOps.fit(grounds[tone],(184,h))
                    paste(bg,im,0,(h-184)//2 if square else 3,184)
                book.paste(bg,(i*184,y))
            y+=h+6
        book.save(REV/(['light','dark','difference'][tone]+'.jpg'),quality=93)
    book=Image.new('RGB',(3*514,3*292),'#141310')
    for j,(name,ar) in enumerate(rows):
        pic=['1','2','5','3','ink-a','4','5','2','ink-a'][j]
        bg=Image.open('refs/'+pic+'.jpg').convert('RGB').resize((512,288))
        x,y,w,h=[(76,151,374,118),(64,110,404,202),(128,31,250,250),
                 (34,160,426,104),(129,182,326,98),(75,63,336,168),
                 (40,32,410,205),(150,66,186,186),(80,75,388,194)][j]
        paste(bg,ar[1],x,y,w,h)
        book.paste(bg,(j%3*514,j//3*292))
    book.save(REV/'in-game.jpg',quality=95)
    audit=[]
    for name,ar in rows:
        a=np.asarray([np.array(im) for im in ar],dtype='f')
        density=a[:,:,:,3]/255
        cols=a[:,:,:,1]
        table=[]
        for k in [density,density*abs(cols-208)/190,density*abs(cols-40)/190]:
            m=k.sum((1,2))
            table.append(' '.join('%3.0f'%x for x in 100*m/m.max()))
        to_next=abs(density-np.roll(density,-1,axis=0)).sum((1,2))
        if not FX[name]['loop']:to_next=to_next[:-1]
        audit.append(name+'\n'+'\n'.join(l+x for l,x in zip(['coverage   ','on light   ','on dark    '],table))+
                     '\ndelta      '+' '.join('%3d'%x for x in 100*to_next/density.sum((1,2)).max()))
    (REV/'measurements.txt').write_text('\n'.join(audit)+'\n')

CHARCOAL='#1b1a18'
IVORY='#e9e4d8'
GREY='#b3ac9f'
def title(j):
    return 'THE GATHERER' if j<5 else 'THE SHADOW'
def details(m):
    return '%d frames    /    %.2f s    /    %s'%(m['frames'],m['seconds'],'loop' if m['loop'] else 'one shot')
def sheet(seq):
    # The four exposures come from the finished, bled atlases.
    choose=[[0,3,6,9],[0,1,3,5],[0,2,4,6],[0,1,3,5],[0,2,4,7],
            [0,1,3,5],[0,1,4,7],[0,1,3,5],[0,2,4,6]]
    sizes=[401 if FX[name]['height']==512 else 228 for name in seq]
    margin=42
    w=2060
    im=Image.new('RGB',(w,176+sum(sizes)+len(seq)*15+35),CHARCOAL)
    pen=ImageDraw.Draw(im)
    pen.text((margin,35),'LIGHTER THAN THE DEAD',font=font(22),fill=GREY)
    pen.text((margin,74),'Boss attacks',font=font(70,True),fill=IVORY)
    pen.text((w-margin,109),'FOUR EXPOSURES     /     LIGHT AND DARK STONE',font=font(22),fill=GREY,anchor='rm')
    y=176
    for j,(name,ar) in enumerate(seq.items()):
        m=FX[name]
        h=sizes[j]
        pen.line((margin,y,w-margin,y),fill='#534e47',width=1)
        pen.text((margin,y+h//2-59),'%02d    /    %s'%(j+1,title(j)),font=font(17),fill=GREY)
        pen.text((margin,y+h//2-25),name,font=font(45,True),fill=IVORY)
        pen.text((margin,y+h//2+35),'%d frames     %.2f s'%(len(ar),m['seconds']),font=font(21),fill=GREY)
        for col,idx in enumerate(choose[j]):
            cell=ImageOps.fit(grounds[col%2],(413,h-5),method=Image.Resampling.LANCZOS)
            sprite=ar[idx]
            size=389 if sprite.height==256 else h-13
            paste(cell,sprite,(413-size)//2,(h-5-round(size*sprite.height/512))//2,size)
            small=ImageDraw.Draw(cell)
            small.text((15,11),'%02d'%(idx+1),font=font(17),fill=IVORY if col%2 else '#39352f')
            im.paste(cell,(348+419*col,y+10))
        y+=h+15
    im.save(OUT/'sheet.jpg',quality=95,subsampling=0)

def reel(seq):
    # One quarter-speed pass lasts four times the authored clip duration.
    # 60 Hz makes all nine clip boundaries land on integer film frames.
    rate=60
    w,h=1280,808
    cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24',
         '-s',f'{w}x{h}','-framerate',str(rate),'-i','pipe:0','-an','-c:v','libx264',
         '-pix_fmt','yuv420p','-crf','15','-preset','veryfast','-movflags','+faststart',
         '-metadata','title=Lighter Than the Dead | Boss attacks',str(OUT/'preview.mp4')]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as movie:
        for j,(name,ar) in enumerate(seq.items()):
            m=FX[name]
            n=len(ar)
            T=round(m['seconds']*rate)
            stage=Image.new('RGB',(w,h),CHARCOAL)
            d=ImageDraw.Draw(stage)
            d.text((38,23),'LIGHTER THAN THE DEAD     /     '+title(j),font=font(15),fill=GREY)
            d.text((36,45),name,font=font(46,True),fill=IVORY)
            d.text((1243,31),'%02d    /    09'%(j+1),font=font(17),fill=GREY,anchor='rm')
            d.text((1243,72),details(m),font=font(19),fill=IVORY,anchor='rm')
            for row,label in enumerate(('1×','¼×')):
                cy=276+row*337
                d.text((72,cy-12),label,font=font(38,True),fill=IVORY,anchor='mm')
                d.text((72,cy+23),['FULL','SLOW'][row],font=font(13),fill=GREY,anchor='mm')
            pairs=[]
            for frame in ar:
                twin=Image.new('RGB',(1112,328),CHARCOAL)
                for col,g in enumerate(grounds):
                    cell=ImageOps.fit(g,(552,328),method=Image.Resampling.LANCZOS)
                    scale=324 if frame.height==512 else 534
                    paste(cell,frame,(552-scale)//2,(328-round(frame.height*scale/512))//2,scale)
                    twin.paste(cell,(560*col,0))
                pairs.append(twin)
            prev=None
            for tick in range(T*4):
                key=((tick%T)*n//T,tick*n//(4*T))
                if key!=prev:
                    stage.paste(pairs[key[0]],(132,112))
                    stage.paste(pairs[key[1]],(132,448))
                    pixels=stage.tobytes()
                    prev=key
                movie.stdin.write(pixels)
        movie.stdin.close()
        if movie.wait():raise RuntimeError('ffmpeg could not encode preview.mp4')

def url(im):
    data=io.BytesIO()
    im.save(data,format='JPEG',quality=90)
    return 'data:image/jpeg;base64,'+base64.b64encode(data.getvalue()).decode()

def player():
    # Embed the manifest so the player also works under file:// without fetch.
    source="""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Boss attacks • Lighter Than the Dead</title>
<style>
:root{color-scheme:dark;--ivory:#eee8dc;--grey:#bfb8aa;--coal:#1b1a18;--rule:#4a4740}
*{box-sizing:border-box}
body{margin:0;background:var(--coal);color:var(--ivory);font:15px/1.4 Arial,sans-serif}
header,main,footer,nav>div{width:min(94%,1540px);margin:auto}
header{display:flex;justify-content:space-between;align-items:end;padding:42px 0 24px}
small,.index,.label{font:12px/1.35 Arial,sans-serif;letter-spacing:.135em;color:var(--grey);text-transform:uppercase}
h1,h2{font-family:Baskerville,Georgia,serif;font-weight:400;margin:0}
h1{font-size:clamp(44px,5vw,72px);line-height:1.14;margin-top:6px}
h2{font-size:clamp(26px,2.2vw,38px)}
nav{background:var(--coal);position:sticky;top:0;z-index:1}
nav>div,.tools,.row,.links,.label{display:flex;align-items:center;gap:12px}
nav>div{border-block:1px solid var(--rule);padding:11px 0;justify-content:space-between}
a,button{font:inherit;color:inherit;cursor:pointer}
a{color:var(--grey);text-decoration-thickness:1px;text-underline-offset:5px}
a:hover,a:focus-visible{color:white}
.links{gap:22px;padding-bottom:10px}
button{padding:7px 14px;background:none;border:1px solid #767269;border-radius:2px}
button:hover,button:focus-visible{border-color:var(--ivory)}
button[aria-pressed=true],#toggle{color:var(--coal);background:var(--ivory);border-color:var(--ivory)}
#toggle{min-width:108px}
#toggle:hover{background:white}
.tools{gap:6px}
.step{font-size:18px;padding:5px 12px}
.row{flex-wrap:wrap;gap:15px;margin-bottom:14px}
.spec{font-size:14px;color:var(--grey);margin-left:auto;font-variant-numeric:tabular-nums}
section{padding:28px 0 32px;scroll-margin-top:72px;border-bottom:1px solid var(--rule)}
.tests,.pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:17px}
.pair{gap:5px}
.label{grid-column:1/-1;margin-bottom:4px;letter-spacing:.09em}
.label span{margin-left:auto;color:#aca89d;letter-spacing:.04em;font-variant-numeric:tabular-nums}
canvas{display:block;width:100%;height:auto;background:center/cover url(__LIGHT__)}
canvas+canvas{background-image:url(__DARK__)}
main.large .tests{grid-template-columns:1fr;max-width:1120px;margin:auto}
footer{padding:24px 0 38px;color:var(--grey)}
@media(max-width:820px){
.tests{grid-template-columns:1fr}
nav small{display:none}
.row{gap:9px}
.spec{font-size:13px}
header{display:block;padding-top:25px}
.links{padding:13px 0 0}
}
@media(max-width:550px){
.tools{gap:4px}
button,.step{font-size:14px;padding:7px 10px}
#toggle{min-width:86px}
.spec{width:100%}
.label,small,.index{font-size:11px}
#layout{display:none}
section{padding:22px 0}
}
</style>
<header><div><small>Lighter Than the Dead</small><h1>Boss attacks</h1></div>
<div class="links"><a href="sheet.jpg">Contact sheet</a><a href="preview.mp4">Film</a><a href="effects.json">JSON</a></div></header>
<nav aria-label="Playback"><div>
<div class="tools">
<button id="toggle">Pause all</button>
<button class="step" id="prev" aria-label="Previous frame" title="Previous frame (Left arrow)">←</button>
<button class="step" id="next" aria-label="Next frame" title="Next frame (Right arrow)">→</button>
<button id="reset">Restart</button>
</div>
<small>Light stone &nbsp; / &nbsp; Dark stone</small>
<button id="layout" aria-pressed="false">Large view</button>
</div></nav>
<main></main>
<footer>Space pauses playback. Use the arrow keys to step through the frames.</footer>
<script>
const manifest=__FX__, items=[], main=document.querySelector('main')
const byId=id=>document.getElementById(id)
const pad=n=>String(n).padStart(2,'0')
for (const [i,[name,m]] of Object.entries(manifest).entries()){
  const row=document.createElement('section')
  row.id=name
  row.innerHTML='<div class="row"><span class="index">'+pad(i+1)+' &nbsp;/&nbsp; The '+(i<5?'Gatherer':'Shadow')+
    '</span><h2>'+name+'</h2><span class="spec">'+m.width+' × '+m.height+' &nbsp; / &nbsp; '+
    m.frames+' frames &nbsp; / &nbsp; '+m.seconds.toFixed(2)+' s &nbsp; / &nbsp; '+(m.loop?'Loop':'One shot')+
    '</span></div><div class="tests"></div>'
  main.append(row)
  const img=new Image()
  img.src=m.file
  for (const slow of [false,true]){
    const pair=document.createElement('div')
    pair.className='pair'
    pair.innerHTML='<div class="label">'+(slow?'¼× &nbsp; Quarter speed':'1× &nbsp; Full speed')+'<span></span></div>'
    row.querySelector('.tests').append(pair)
    const ctx=['light','dark'].map(tone=>{
      const c=document.createElement('canvas')
      c.width=m.width
      c.height=m.height
      c.setAttribute('aria-label',name+' on '+tone+' stone at '+(slow?'quarter':'full')+' speed')
      pair.append(c)
      return c.getContext('2d')
    })
    items.push({img,m,ctx,label:pair.querySelector('span'),step:1000*m.seconds*(slow?4:1)/m.frames,t:0,frame:-1})
  }
}
let playing=true, ready=false, prevTime=0, pending=0
function schedule(){
  if(pending)cancelAnimationFrame(pending)
  pending=requestAnimationFrame(tick)
}
function render(){
  for (const q of items){
    const {m,ctx,img}=q
    const j=Math.floor(q.t/q.step+1e-7)%m.frames
    if(j===q.frame)continue
    for (const c of ctx){
      c.clearRect(0,0,m.width,m.height)
      c.drawImage(img,(j%m.columns)*m.width,Math.floor(j/m.columns)*m.height,
        m.width,m.height,0,0,m.width,m.height)
    }
    q.frame=j
    q.label.textContent=playing?'':pad(j+1)+' / '+pad(m.frames)
  }
}
function tick(now){
  pending=0
  if(!playing||!ready)return
  if(prevTime)for(const q of items)q.t+=now-prevTime
  prevTime=now
  render()
  schedule()
}
function play(yes){
  if(playing===yes)return
  playing=yes
  byId('toggle').textContent=playing?'Pause all':'Play all'
  prevTime=0
  for(const q of items)q.label.textContent=playing?'':pad(q.frame+1)+' / '+pad(q.m.frames)
  if(playing)schedule()
}
function move(d){
  play(false)
  for(const q of items)q.t=((Math.max(0,q.frame)+d+q.m.frames)%q.m.frames)*q.step
  if(ready)render()
}
byId('toggle').onclick=()=>play(!playing)
byId('prev').onclick=()=>move(-1)
byId('next').onclick=()=>move(1)
byId('reset').onclick=()=>{
  for(const q of items)q.t=0
  prevTime=0
  if(ready)render()
}
byId('layout').onclick=()=>byId('layout').setAttribute('aria-pressed',main.classList.toggle('large'))
document.addEventListener('visibilitychange',()=>{prevTime=0})
document.addEventListener('keydown',e=>{
  if(e.altKey||e.metaKey||e.ctrlKey)return
  if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
    e.preventDefault()
    move(e.key==='ArrowLeft'?-1:1)
  }else if(e.code==='Space'&&e.target.tagName!=='BUTTON'){
    e.preventDefault()
    play(!playing)
  }
})
Promise.all(items.filter((_,i)=>i%2===0).map(q=>q.img.decode())).then(()=>{
  ready=true
  render()
  schedule()
}).catch(()=>{main.textContent='Keep preview.html in the same folder as all nine PNG sheets.'})
</script>
</html>"""
    page=source.replace('__FX__',json.dumps(FX)).replace('__LIGHT__',url(grounds[0])).replace('__DARK__',url(grounds[1]))
    (OUT/'preview.html').write_text(page,encoding='utf8')

NOTES="""# Boss attacks

Run `python3 make.py` from the project folder. The two source paintings and their built-in image tool prompts are in `paint/`. The stone comes from `refs/3.jpg`.

Start at contact. Anchors use the top-left origin. Size is the full quad width in metres. I treated `up` as upright along the attack direction. The lash follows the Gatherer's 4.5 m cast. Other reaches and pivots are visual estimates. I couldn't check them against live collision volumes.

The snap's finest threads disappear early on busy floors. At low camera angles the two inner sweep ropes can run together. The paper edge on the rush is faintest where the body separates.
"""

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--draft',action='store_true',help='2x proof only, under review/')
    parser.add_argument('--preview-only',action='store_true',help='reuse out/ atlases')
    parser.add_argument('names',nargs='*',help='optional subset of atlases to repaint')
    args=parser.parse_args()
    for name in args.names:
        if name not in FX:parser.error('Unknown effect '+name)
    if not args.preview_only:
        for name in args.names or FX:
            render(name,2 if args.draft else 3,args.draft)
    seq=frames(REV if args.draft else OUT)
    inspect(seq)
    if args.draft:return
    (OUT/'effects.json').write_text(json.dumps(FX,indent=2)+'\n')
    (OUT/'notes.md').write_text(NOTES,encoding='utf8')
    sheet(seq)
    player()
    reel(seq)

if __name__=='__main__':
    main()
