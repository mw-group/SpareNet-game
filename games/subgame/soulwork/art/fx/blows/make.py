#!/usr/bin/env python3
"""Rebuild the one-shot effects, proof sheets and offline player. No downloads.
python3 make.py               full build, H.264 via ffmpeg
python3 make.py --proof       quick art pass without encoding the movie
python3 make.py --show        rebuild presentation from existing atlases
"""
from pathlib import Path
import argparse, base64, io, json, os, subprocess, time
from functools import lru_cache
from math import cos, sin, exp, pi, atan2, hypot
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter, ImageChops
import numpy as np

ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
OUT=Path('out')
ART=Path('art')
CHECK=Path('review')
for directory in (OUT,CHECK): directory.mkdir(exist_ok=True)
SPEC={
#                 W    H    frames seconds   pivot in pixels    metres   faces
 'hit-light':  (512, 256,   8, .32,           138,158,            2.08, 'camera'),
 'hit-heavy':  (256, 256,  10, .50,           123,135,            2.12, 'camera'),
 'hit-thrust': (512, 256,   8, .32,           136,128,            2.26, 'camera'),
 'hit-blunt':  (256, 256,  10, .50,           128,123,            1.98, 'camera'),
 'block':      (256, 256,   8, .30,           111,148,            1.02, 'camera'),
 'parry':      (256, 256,  12, .60,           128,128,            1.76, 'camera'),
 'wall':       (256, 256,   8, .35,           159,118,            1.12, 'camera'),
 'swing':      (512, 256,   8, .28,           256,212,            3.30, 'ground'),
 'critical':   (512, 512,  14, .90,           222,372,            3.65, 'camera'),
}
INFO={k:dict(file=k+'.png',columns=4,rows=(n+3)//4,frames=n,width=w,height=h,seconds=s,
             loop=False,anchor=[x/w,y/h],size=size,faces=f,blend='normal')
      for k,(w,h,n,s,x,y,size,f) in SPEC.items()}

# Colours are unassociated sRGB. The framebuffer holds colour times coverage
# until AFTER the box resolve. Bleed never contributes to alpha.
SOOT=(15,14,15)
INK=(26,24,24)
SLATE=(65,62,60)
ASH=(132,126,118)
DUST=(185,175,161)
BONE=(225,215,196)
PAPER=(244,235,215)
HONEY=(236,161,59)
GOLD=(255,198,97)
UMBER=(120,72,26)
AA=2

def sat(a): return np.clip(a,0.,1.)
def smooth(a,b,x):
    z=sat((x-a)/(b-a))
    return z*z*(3.-2.*z)
def rush(t,k=3.5): return (1-exp(-t*k))/(1-exp(-k))
def rot(x,y,a): return x*cos(a)+y*sin(a),y*cos(a)-x*sin(a)
def grid(h,w):
    return np.meshgrid((np.arange(w*AA,dtype=np.float32)+.5)/AA,
                       (np.arange(h*AA,dtype=np.float32)+.5)/AA)
def field(w,h,rng,scales):
    f=np.zeros((h,w),np.float32)
    for dx,dy,amount in scales:
        cells=rng.uniform(-1,1,(max(2,round(h/dy)),max(2,round(w/dx)))).astype('f')
        f+=np.asarray(Image.fromarray(cells).resize((w,h),Image.Resampling.BICUBIC))*amount
    return f

# Source coordinates are art direction, not connected-component thresholds.
# The source plates are retained so the seed and the cutouts never change.
@lru_cache(None)
def plate(n): return np.asarray(Image.open(ART/(n+'.png')).convert('L'))
RECTS={
 'load': ('ink',3,145,632,297), 'rake': ('ink',649,129,1246,308),
 'flick':('ink',1,474,609,765), 'burst':('ink',645,430,1245,825),
 'wash': ('ink',5,881,615,1205),
 'drop': ('ink',764,953,836,1014), 'dot':('ink',692,943,725,976),
 'bean': ('ink',1109,1098,1148,1142),'blot':('ink',788,1043,900,1132),
 'enso': ('marks',4,5,583,582), 'torn':('marks',600,1,1252,617),
 'fan':  ('marks',18,583,598,1249),'grit':('marks',599,620,1252,1251),
 'rock': ('marks',807,734,964,890),
}
@lru_cache(None)
def paint(mark):
    page,l,t,r,b=RECTS[mark]
    a=sat((246.-plate(page)[t:b,l:r].astype('f'))/224.)
    h,w=a.shape
    rng=np.random.default_rng(72+list(RECTS).index(mark))
    grain=field(w,h,rng,[(67,50,.21),(25,19,.15),(10,8,.12),(4,3,.10),(1,1,.07)])
    if mark in ('rake','load'):
        grain+=field(w,h,rng,[(53,3,.22),(21,2,.09)])
    if mark=='rock':
        a=smooth(.44,.83,a)
    # Large pores cluster around thin washes. This map is carried by the ink.
    return a.astype('f'),(.34+.28*a+grain).astype('f')

def read_tex(name,u,v,tear=-1,contrast=1):
    """Sample on the moving material, including the breakup field.
    A narrow soft threshold avoids popping at the tiny end of the wash."""
    tex,grain=paint(name)
    h,w=tex.shape
    ok=(u>=0)&(u<1)&(v>=0)&(v<1)
    if not ok.any(): return np.zeros_like(u)
    i=np.flatnonzero(ok)
    x=u.flat[i]*(w-1)
    y=v.flat[i]*(h-1)
    l=x.astype(np.int32)
    t=y.astype(np.int32)
    x-=l
    y-=t
    def fetch(p):
        return ((1-y)*(p[t,l]*(1-x)+p[t,l+1]*x)
                 + y*(p[t+1,l]*(1-x)+p[t+1,l+1]*x))
    d=fetch(tex)
    if contrast!=1: d=sat(d*contrast)
    if not np.isscalar(tear) or tear>-.2:
        threshold=tear if np.isscalar(tear) else tear.flat[i]
        d*=smooth(-.15,.15,fetch(grain)-threshold)
    out=np.zeros(u.shape,'f')
    out.flat[i]=d
    return out

def bleed(rgb,alpha):
    """Propagate the nearest straight RGB into the whole cell, including holes.
    Vectorized jump flooding followed by a local nearest-site refinement."""
    h,w=alpha.shape
    yy,xx=np.indices((h,w),dtype=np.int32)
    sites=np.where(alpha>0,yy*w+xx,-1)
    dist=np.where(sites>=0,0,1<<27)
    for k in [1<<s for s in reversed(range((max(w,h)-1).bit_length()))]+[1]:
        for dy,dx in ((k,0),(-k,0),(0,k),(0,-k)):
            if abs(dy)>=h or abs(dx)>=w: continue
            dst=np.s_[max(0,dy):h+min(0,dy),max(0,dx):w+min(0,dx)]
            src=np.s_[max(0,-dy):h-max(0,dy),max(0,-dx):w-max(0,dx)]
            p=sites[src]
            dsq=(yy[dst]-p//w)**2+(xx[dst]-p%w)**2
            better=(dsq<dist[dst])&(p>=0)
            dist[dst][better]=dsq[better]
            sites[dst][better]=p[better]
    return rgb.reshape(-1,3)[sites]

class Cel:
    def __init__(self,name,frame):
        self.name=name
        w,h,n,sec,ax,ay,*_=SPEC[name]
        self.w,self.h,self.ax,self.ay=w,h,ax,ay
        self.t=t=frame/(n-1)
        self.r=rush(t)
        # A thinner ink film as the shape opens. Follow the attack with a
        # single decaying envelope, leaving the very last frame almost dry.
        loss={'hit-light':.166,'hit-heavy':.201,'hit-blunt':.124,'critical':.141,
              'parry':.148,'wall':.13,'block':.042,'hit-thrust':.048}.get(name,0)
        self.weight=(1-loss*smooth(1,2.32,frame))*(1-.54*smooth(.86,1.,t))
        if name=='hit-heavy':
            # The opening exposes pale bristles against dark armour.
            self.weight*=1-.069*smooth(1,2.4,frame)-.057*smooth(2,4,frame)
        self.x,self.y=grid(h,w)
        self.x-=ax
        self.y-=ay
        self.buf=np.zeros((4,h*AA,w*AA),'f')
        self.rng=np.random.default_rng(1340+list(SPEC).index(name))
        self.peak=.87+.13*smooth(0,1,frame)
        self.body=self.peak*(1-.89*smooth(.185,1.06,t))
        # Compensate for the increase in painted area as these rings expand.
        if name in ('hit-heavy','hit-blunt','parry','critical','wall'):
            self.body*=1-.17*smooth(1,3.6,frame)
        self.powder=1-.91*smooth(.47,1.04,t)
        self.tear=-.054+.89*t**1.13
    def layer(self,a,c,region=None):
        a=sat(a)
        buf=self.buf if region is None else self.buf[:,region[0],region[1]]
        buf*=1-a
        for ch in range(3): buf[ch]+=c[ch]*a
        buf[3]+=a
    def ink(self,a,amount=.98,tint=SOOT,wash=ASH):
        self.layer(a*amount,tuple(b+(p-b)*a for b,p in zip(wash,tint)))
    def coords(self,x,y,w,h,theta=0,origin=(.5,.5)):
        u,v=rot(self.x-x,self.y-y,theta)
        return u/w+origin[0],v/h+origin[1]
    def stamp(self,name,x,y,w,h,angle=0,tear=None,origin=(.5,.5),contrast=1):
        u,v=self.coords(x,y,w,h,angle,origin)
        return read_tex(name,u,v,self.tear if tear is None else tear,contrast)
    def speck(self,x,y,length,width,a,mark,color,opacity,outline=None,fract=0):
        # subpixel sprite sampling in a small region; +x points along velocity
        if width<=0 or opacity<=0: return
        side=max(length,width)*.81+2
        l=max(0,int(AA*(self.ax+x-side)))
        r=min(self.w*AA,int(AA*(self.ax+x+side))+1)
        t=max(0,int(AA*(self.ay+y-side)))
        b=min(self.h*AA,int(AA*(self.ay+y+side))+1)
        if l>=r or t>=b: return
        region=np.s_[t:b,l:r]
        X,Y=self.x[region]-x,self.y[region]-y
        if mark in ('drop','bean'):
            # Rotate the diagonal source droplet so its rounded head leads.
            u,v=rot(X,Y,a)
            z=-v/width
            s=-u/length
            u,v=(s+z)*.86+.43,(z-s)*.86+.56
            if mark=='bean': u,v=1-u,1-v
        else:
            u,v=rot(X,Y,a)
            u,v=u/length+.5,v/width+.5
        d=read_tex(mark,u,v,fract)
        if outline:
            self.layer(np.roll(d,(-AA,-AA),axis=(0,1))*opacity*.86,outline,region)
        self.layer(d*opacity,color,region)
    def drops(self,count,vel,diameter,gravity,stretch=1.2,drag=1.7,start=.28,
              life=.69,cols=(SOOT,INK,SOOT,SLATE,BONE),origin=(0,0),heavy=False):
        """Fixed population. Analytic drag plus a falling term in screen space.
        vel chooses the hypothetical landing vector before gravity is applied."""
        t,rng=self.t,self.rng
        R=rng.uniform
        for j in range(count):
            dx,dy=vel(R,j)
            s=R(start*.66,start*1.21)
            k=drag*R(.8,1.25)
            g=gravity*R(.65,1.14)
            travel=s+(1-s)*rush(t,k)
            speed=(1-s)*k*exp(-k*t)/(1-exp(-k))
            x=origin[0]+dx*travel
            y=origin[1]+dy*travel+g*t*t
            vx,vy=dx*speed,dy*speed+2*g*t
            scale=diameter[0]+(diameter[1]-diameter[0])*R(0,1)**2.5
            end=R(life,1.18)
            shrink=smooth(end-.33,end+.02,t)
            col=cols[rng.integers(len(cols))]
            alpha=R(.74,1.)*(1-shrink)*self.powder
            size=scale*(1-.52*shrink)
            ratio=1+stretch*min(hypot(vx,vy)/max(self.w*.7,150),1.5)
            if heavy: ratio+=.52*smooth(.48,.97,t)
            mark=('bean' if j%3 else 'drop') if scale>=2.35 else 'dot'
            self.speck(x,y,size*ratio,size,atan2(vy,vx),mark,col,alpha,
                       BONE if scale>5 and col in (SOOT,INK) else None)
    def chip(self,x,y,radius,angle,stone,opacity,seed):
        # Two broken faces painted on an irregular, rotating chunk of lead/stone.
        rng=np.random.default_rng(2040+seed)
        n=6
        angles=np.arange(n)*2*pi/n+rng.uniform(-.24,.24,n)
        p=np.array([np.cos(angles),np.sin(angles)*rng.uniform(.4,.77)])*rng.uniform(.66,1.21,n)
        p=(np.array([[cos(angle),-sin(angle)],[sin(angle),cos(angle)]])@p).T*radius
        s=int(radius*1.55+2)*AA
        cx,cy=round((x+self.ax)*AA),round((y+self.ay)*AA)
        p=p*AA+s
        c=[tuple(b) for b in p]
        img=Image.new('RGBA',(2*s,2*s))
        pen=ImageDraw.Draw(img)
        pen.polygon(c,(39,35,31) if stone else (23,23,24))
        m=tuple((p[1]+p[5])*.5)
        pen.polygon([c[2],c[3],c[4],c[5],m],(170,161,145) if stone else (100,99,97))
        pen.polygon([c[4],c[5],c[0],m],(235,223,201) if stone else (181,178,171))
        pen.line([c[3],c[4],c[5]],(226,215,195),max(1,AA//2))
        src=np.asarray(img).astype('f')
        # Broken facets share the same charcoal grain as the flying grit.
        Y,X=np.mgrid[-s:s,-s:s].astype('f')/(radius*AA)
        i,j=rot(X,Y,angle)
        texture=read_tex('grit',.48+i*.24,.48+j*.28)
        veins=read_tex('rock',.5+i*.41,.52+j*.54)
        src[:,:,:3]*=(.99-.29*texture+.07*veins)[:,:,None]
        src[:,:,3]*=.86+.14*veins
        region=np.s_[cy-s:cy+s,cx-s:cx+s]
        if self.x[region].shape!=src.shape[:2]: raise ValueError(('chip border',x,y))
        self.layer(src[:,:,3]*(opacity/255.),src.transpose(2,0,1)[:3],region)
    def finish(self,proof=False):
        # A clear safety margin is checked again on the saved sheets.
        arr=self.buf.reshape(4,self.h,AA,self.w,AA).mean((2,4))
        alpha=arr[3]
        rgba=np.empty((self.h,self.w,4),'uint8')
        rgba[:,:,:3]=np.rint(np.clip(arr[:3]/np.maximum(alpha,1e-6),0,255)).transpose(1,2,0)
        rgba[:,:,3]=np.rint(sat(alpha*self.weight)*255)
        a=rgba[:,:,3]
        if (a[:6].any() or a[-6:].any() or a[:,:6].any() or a[:,-6:].any()):
            y,x=np.nonzero(a)
            print('check margin',self.name,round(self.t,2),x.min(),x.max(),y.min(),y.max())
            if not proof: raise ValueError('art crossed the guard band')
        if not proof: rgba[:,:,:3]=bleed(rgba[:,:,:3],a)
        return Image.fromarray(rgba)

# --- Contact and release -------------------------------------------------
def light(c):
    t,r,b=c.t,c.r,c.body
    # Pressure travels along the blade. Only the lip of the flick is wetted.
    x=c.x-34*r
    line=c.y+.30*x+4*r-.00046*(x-32)**2-13*t*t
    u=(x+110)/(306+106*r)
    v=.5+line/(39+11*r)
    tear=c.tear+.24*(1-u)*t
    c.layer(read_tex('rake',u,v+.17,tear,1.6)*b*.96,PAPER)
    streak=read_tex('load',u,v,tear)
    c.ink(streak*smooth(.01,.36,u),b*.91)
    # Narrow root and splayed tips that leave the curved cut.
    U=x/(229+87*r)+.068
    V=.64+(line+3+6*U)/(109+46*r)
    throw=read_tex('flick',U,V,c.tear+.23*t*(1-U))
    c.layer(read_tex('flick',U+.006,V+.015,c.tear)*b*.92,BONE)
    c.ink(throw,b)
    c.layer(read_tex('rake',U+.04,V-.024,tear,1.38)*b*.44,BONE)
    c.layer(read_tex('rake',u+.023,(v-.34)*2+.46,tear,1.7)*b*.89,PAPER)
    def path(R,j):
        dx=R(48,348)
        return dx, -dx*R(.048,.335)+R(-17,40)
    c.drops(44,path,(1.35,8.1),34,1.9,start=.36)
    c.drops(14,lambda R,j:(R(-82,36),R(-33,40)),(1.4,4.5),38,.84,life=.53)

def heavy(c):
    t,r,b=c.t,c.r,c.body
    x=c.x-6*r
    y=c.y+3*r-11*t*t
    u,v=rot(x,y,-.32-.09*r)
    radius=np.hypot(u+3*np.cos(.09*v),v*1.14)
    theta=np.arctan2(v,u)
    rag=3.6*np.sin(3*theta+1.9)+2.1*np.cos(8*theta)+1.35*np.cos(17*theta+.3)+.67*np.sin(37*theta)
    distance=radius-(66*r-14)+rag
    hole=smooth(-1,1.7,distance)
    w=144+87*r
    U,V=u/w+.46,v/(.83*w)+.52
    split=read_tex('burst',U,V,c.tear*.98)
    W=124+79*r
    u2,v2=rot(x,y,-1.59+.20*r)
    U2,V2=u2/W+.48,v2/(W*.97)+.515
    halo=read_tex('torn',U2,V2,c.tear*.93)
    c.layer(read_tex('burst',U-.012,V-.01,c.tear*.95,1.68)*smooth(-4,-1,distance)*b*.83,BONE)
    c.layer(read_tex('torn',U2-.018,V2+.025,c.tear,1.59)*b*.95,PAPER)
    c.layer(read_tex('burst',U+.016,V+.032,c.tear)*b*.56,DUST)
    c.ink(split*hole,b)
    c.ink(halo*smooth(-3,2,distance+6),b*.98)
    c.layer(read_tex('torn',U2+.014,V2-.021,c.tear,1.92)*smooth(4,-2,distance)*b*.82,PAPER)
    c.layer(read_tex('rake',U,(V-.31)*2,c.tear,1.4)*hole*b*.72,DUST)
    # A second pressure line, confined to the torn rim facing the incoming cut.
    c.layer(read_tex('rake',U,(V-.085)*2,c.tear,1.64)*hole*b*.78,BONE)
    def path(R,j):
        a=R(-1.37,.3) if j%4==0 else R(0,6.28)
        d=R(.54,1)
        return 119*d*cos(a), (109 if sin(a)<0 else 71)*d*sin(a)-9
    c.drops(69,path,(1.15,8.6),39,.92,start=.35,heavy=True)
    for j,(dx,dy,size) in enumerate([(-97,16,9),(-51,-98,7),(72,-78,12),(111,-23,9),(49,44,8)]):
        step=.41+.59*rush(t,2.15)
        c.speck(dx*step,dy*step+50*t*t,size*2.21,size*1.36,atan2(dy*(1-t)+62*t*t,dx*(1-t)),
                'bean' if j%2 else 'drop',SOOT,c.powder,PAPER,.51*t)

def thrust(c):
    t,r,b=c.t,c.r,c.body
    # A short back-spit and a long, taut central jet with a split tip.
    x=c.x-66*r
    y=c.y+.031*c.x-3*t*t
    a=118+24*r
    u=(x+a)/(369+72*r)
    v=y/(32-12*r)+.52
    p=smooth(.015,.34,u)*smooth(.98,.5,u)
    tear=c.tear+.25*t*(1-u)
    c.layer(read_tex('load',u,v+.26,tear)*p*b,PAPER)
    c.ink(read_tex('load',u,v,tear)*p,b)
    c.layer(read_tex('rake',u,y/13+.54,tear,1.85)*b,SOOT)
    c.ink(c.stamp('flick',29*r,0,-(107+38*r),59+8*r,.07,tear=c.tear+.12,origin=(.125,.6)),b*.78)
    tip=260+77*r
    U=(c.x-39*r)/tip+.05
    V=y/57+.625
    c.layer(read_tex('rake',U,V+.03,tear,2)*b*.89,BONE)
    c.ink(read_tex('flick',U,V,tear,1.2),b)
    # Taper the very fine capillary core. Advect it off the entry point.
    s=(c.x-97*r+32)/(297-55*r)
    center=smooth(3.7,.28,abs(y)/(1.14-.77*sat(s)))*smooth(.02,.21,s)*smooth(1,.54,s)
    c.layer(center*b*smooth(.8,.25,t),SOOT)
    c.layer(read_tex('load',u,v*3.8-.97,tear)*p*b*.88,BONE)
    def path(R,j):
        dx=R(38,353)
        return dx,R(-24,24)*(1.1-dx/470)-dx*.032
    c.drops(41,path,(1.62,6.3),15,3.64,start=.43)
    c.drops(13,lambda R,j:(R(-104,22),R(-30,15)),(1.5,3.8),16,1.8,life=.5)

def blunt(c):
    t,r,b=c.t,c.r,c.body
    # The sides roll out as the centre compresses.
    x,y=c.x+2*r,c.y-4*r-9*t*t
    u,v=rot(x,y,.06)
    w,h=143+74*r,66+24*r
    rad=np.hypot(u/(w*.47),v/(h*.44))
    theta=np.arctan2(v/h,u/w)
    ridge=rad+.037*np.cos(7*theta)+.026*np.sin(11*theta)
    mask=smooth(.05+.37*r,.29+.46*r,ridge)
    for j in range(9):
        angle=2*pi*j/9+.34+.13*np.sin(j*9)
        px=cos(angle)*w*.294
        py=sin(angle)*h*.343
        huff=(63+12*sin(2.1*j))*(.81+.28*r)
        py+=10*t*t-9*r
        cloud=c.stamp('wash',px,py,huff,50+10*sin(4.2*j),.67*cos(j*2.34),c.tear*.86,contrast=1.59)
        c.layer(cloud*b*mask*.98,(INK,ASH,SLATE,SOOT,SLATE,INK,SLATE,ASH,SLATE)[j])
        c.layer(c.stamp('grit',px,py-5,huff*.94,63,angle,c.tear*.85,contrast=1.62)*b*mask,
                PAPER if j%3 else SOOT)
    U,V=rot(u/w,v/h,.17*r-.35)
    U+=.47
    V+=.52
    # The lip of the compression is smooth below the powdered crown.
    V+=.017*np.sin(11*theta+.4)+.011*np.cos(19*theta)
    p=read_tex('enso',U,V,c.tear*.89,1.27)
    fray=read_tex('grit',U,V,.52*c.tear,1.72)
    p*=1-fray*.58
    c.layer(read_tex('enso',U+.002,V+.055,c.tear*.93,1.2)*b*(.94-.42*fray),BONE)
    c.ink(p*mask,b*.74)
    c.ink(c.stamp('rake',-2,9,w*.99,h*.48,.07,c.tear,contrast=1.6)*mask,b*.86)
    c.layer(c.stamp('rake',-8,3,w*.92,h*.46,.07,c.tear,contrast=1.85)*mask*b*.96,PAPER)
    c.drops(96,lambda R,j:(R(-114,113),R(-48,27)),(1,3.8),32,.43,start=.41,
            cols=(INK,ASH,SOOT,BONE,DUST))
    for j,(dx,dy,s) in enumerate([(-91,-87,11),(-32,-113,9),(42,-109,13),(96,-52,9),
                                   (64,12,6),(-69,9,5),(-59,-43,3.6)]):
        q=.34+.66*rush(t,1.8)
        c.chip(dx*q,dy*q+78*t*t,s*(1-.42*t*t),.6+j+(-1)**j*2.3*t,False,c.powder,j)

# --- Guard and stone -----------------------------------------------------
def block(c):
    t,r,b=c.t,c.r,c.body
    # Three parallel scrapes that bend off at slightly different angles.
    for i,(dx,dy,w,h,a) in enumerate([(8,-11,151,10,-.79),(21,-5,111,14,-.71),(-8,-5,112,6,-.87)]):
        x,y=dx+22*r,dy-21*r+7*t*t
        u,v=c.coords(x,y,w*(.8+.3*r),h*(1.24-.47*t),a)
        v+=.7*(u-.42)**2
        fade=smooth(.0,.23,u)
        g=c.tear+.21*t*(1-u)
        c.layer(read_tex('load',u,v-.24,g)*b*fade,SOOT)
        c.layer(read_tex('load',u,v,g,1.5)*b*fade,PAPER if i<2 else BONE)
        c.layer(read_tex('rake',u,(v+.76)*.37,g,1.75)*b*.96,PAPER)
    c.layer(c.stamp('rake',3+10*r,-7-7*r,131+49*r,80,-.89,contrast=1.8)*b*.8,BONE)
    c.drops(24,lambda R,j:(R(-48,96),R(-113,38)),(1.2,4.4),34,1.3,
            cols=(PAPER,BONE,ASH,DUST,INK))
    embers=[(-82,-58,5.2),(-60,-98,7.7),(-76,-22,4),(-33,-43,4.45),(74,-90,4.8),(22,-62,3),(46,-56,2)]
    for j,(dx,dy,s) in enumerate(embers):
        q=.18+.82*rush(t,1.7)
        a=atan2(dy+91*t*t,dx)
        c.speck(dx*q,dy*q+56*t*t,s*(1.93-.83*t),s,a,'bean',GOLD if j%3 else HONEY,
                c.powder,UMBER,t*.52)

def parry(c):
    t,r,b=c.t,c.r,c.body
    # Radial compression, with an opening in the finest part of the turn.
    x,y=rot(c.x,c.y,-.55+.76*r)
    radius=np.hypot(x,y)
    angle=np.arctan2(y,x)
    R=61+43*r
    wall=1.1-.94*smooth(.01,.59,t)
    norm=(radius-R)/R
    src=1+norm/wall
    U=.5+.481*src*np.cos(angle)
    V=.50+.488*src*np.sin(angle)
    openarc=smooth(-.6,.02,np.cos(angle+pi)+.43+1.1*r)
    cut=(src>.34)*openarc
    tear=-.11+smooth(.18,1,t)*.95
    matte=read_tex('enso',U,V,tear,1.18)*cut
    rim=read_tex('enso',U+.023,V+.018,tear,1.44)*cut
    c.layer(rim*b*.99,PAPER)
    c.ink(matte,b*.99)
    # An unbroken stroke is revealed from under the leading edge.
    wid=1.32-.74*t
    offset=norm*R+1.73+.69*np.sin(angle*3+.81)
    arc=smooth(-.01,1.03,-np.cos(angle)+1.47*r)
    line=smooth(wid+.43,wid-.46,abs(offset))*arc
    c.layer(smooth(1.31,.12,abs(offset-1.43))*arc*b*.96,BONE)
    c.layer(line*b*.97,INK)
    # Small moving cluster of lamplight in the hollow.
    u,v=c.coords(6*r,-7*r,39+27*r,23,-.85)
    c.layer(c.stamp('blot',0,0,29-13*t,14,-.85,c.tear)*b*.9,UMBER)
    c.layer(c.stamp('bean',1,-2,14-7*t,13-5*t,-.42,c.tear)*b,GOLD)
    c.layer(read_tex('flick',u,v,c.tear)*b,UMBER)
    c.layer(read_tex('rake',u,v+.02,c.tear,1.85)*b,GOLD)
    def sparks(R,j):
        a=R(-.56,.55)-.83+pi*(j%3==1)
        length=R(15,65)
        return length*cos(a),length*sin(a)
    c.drops(19,sparks,(1.97,7.6),17,.9,start=.18,life=.67,cols=(HONEY,GOLD,GOLD,UMBER))
    for j in range(7):
        a=2.25+j*.31+.48*r
        dist=R*(1.02+.052*sin(j*19))
        c.speck(dist*cos(a),dist*sin(a),3.7+(j%4)*2,1.45,a+1.48,'drop',
                BONE if j%2 else INK,b,None,t*.61)

def wall(c):
    t,r,b=c.t,c.r,c.body
    # Dust thrown clear of a single gouge. The mark stays on the stone.
    x,y=-19-37*r,-11-22*r+43*t*t
    u,v=c.coords(x,y,119+57*r,69+45*r,.6)
    dust=read_tex('wash',u,v,c.tear*.84,1.6)
    c.layer(dust*b*.81,tuple(p+(q-p)*dust for p,q in zip(SLATE,BONE)))
    grit=c.stamp('grit',x-3,y+7,105+54*r,123+14*r,1.18,contrast=1.48)
    c.layer(grit*b*.7,INK)
    c.layer(c.stamp('grit',x-4,y+2,97+52*r,105+12*r,1.19,contrast=1.4)*b*.83,DUST)
    u,v=c.coords(0,2,123+26*r,10,-1.32)
    line=smooth(.015,.21,u)
    c.layer(read_tex('load',u,v,c.tear,1.5)*b*line,SOOT)
    c.layer(read_tex('load',u,(v+.023)*1.86,c.tear,1.36)*b*line,PAPER)
    c.layer(read_tex('rake',u,v*.57+.16,c.tear,1.43)*b,BONE)
    c.drops(39,lambda R,j:(R(-124,34),R(-90,24)),(1.3,4.3),72,.56,start=.27,
            cols=(SLATE,DUST,PAPER,ASH,INK))
    for j,(dx,dy,s) in enumerate([(-126,-75,14),(-86,3,10),(37,-34,7)]):
        q=.22+.78*rush(t,1.52)
        c.chip(dx*q,dy*q+98*t*t,s*(1-.32*t*t),.55+2*j+(-1)**j*2.8*t,True,c.powder,36+j)

# --- Blade and finisher --------------------------------------------------
def swing(c):
    t,r,b=c.t,c.r,c.body
    # Map long axial bristles onto one tilted ellipse. Both ends travel
    # clockwise, but the back chases the tip as the blade dries out.
    x,y=rot(c.x,c.y+2,.017)
    X,Y=x/210,y/165
    rho=np.hypot(X,Y)
    angle=np.arctan2(X,-Y)
    u=(angle+1.51)/2.995
    v=.5+(rho-1)*2.38+.067*np.cos(u*4)
    lead=.41+.62*rush(t,4.85)
    tail=-.09+.89*(1-(1-t)**1.16)
    erosion=-.05+.40*t+.14*(1-u)
    # The tip follows the heights of the individual hair bundles.
    hairs=.027*np.sin(41*v+1.3)+.019*np.cos(75*v)+.014*np.sin(113*v)+.012*np.cos(153*v)
    front=smooth(lead+.03,lead-.02,u+hairs)
    back=smooth(tail-.062,tail+.079,u-hairs)
    shape=front*back
    m=read_tex('load',u,v,erosion,1.12)
    rake=read_tex('rake',u,v*1.27-.21,erosion,1.84)
    c.layer(read_tex('load',u,v+.115,erosion)*b*shape*.72,BONE)
    c.ink(m*shape,b*.93)
    c.ink(rake*shape,b*.97)
    c.layer(read_tex('rake',u+.015,(v-.28)*1.68,erosion,1.7)*shape*b*.78,PAPER)
    for j in range(52):
        a=c.rng.uniform(.036,.98)
        rad=c.rng.uniform(.745,1.097)+.044*r
        p=(a+.041*r)*2.995-1.51
        x,y=rot(cos(p-pi/2)*210*rad,sin(p-pi/2)*165*rad,-.034)
        alpha=float(smooth(lead,lead-.08,a)*smooth(tail,tail+.09,a))
        d=c.rng.uniform(1.3,3.6)
        c.speck(x,y,d*2.42,d,p,'drop',INK if j%3 else DUST,b*alpha,None,t*.61)

def critical(c):
    t,r,b=c.t,c.r,c.body
    # Fan's root is fixed on contact. Flow to the tips, where fine wash
    # breaks first. Gravity pulls the last beads away from the contact point.
    x,y=c.x,c.y
    rise=.74+.26*rush(t,5.6)
    fall=121*t*t
    y=y-fall
    h=365*rise
    s=-y/h
    w=(.66+.34*r)*388
    root=smooth(-.027,.082+.72*t,s)
    u=.295+(x+78*s-22*np.sin(3.2*s)*r)/w
    v=.963-s
    tear=-.074+.9*t+.39*t*(1-s)
    # Backwash travels left and splits in the opposite direction.
    U=.295-(x-69*s+13*s*s)/(w*.78)
    V=.96-s*1.24
    c.layer(read_tex('fan',U+.015,V+.009,tear,1.35)*root*b*.9,BONE)
    c.ink(read_tex('fan',U,V,tear)*root,b*.87)
    c.layer(read_tex('fan',u-.015,v+.012,tear-.04,1.45)*root*b*.97,PAPER)
    c.ink(read_tex('fan',u,v,tear)*root,b)
    # Central wet fingers amid paper-thin, drier ones
    I=s*1.19+.054
    J=.61+(x-41*s+34*s*s)/(.75*w)
    c.ink(read_tex('flick',I,J,tear+.078)*root*smooth(.05,.21,I),b*.72)
    c.layer(read_tex('rake',s*1.35,J,tear,1.62)*root*b*.82,BONE)
    c.layer(read_tex('rake',s*1.43,.47+(x-41*s)/(.39*w),tear,1.82)*root*b*.8,PAPER)
    def path(R,j):
        a=R(-.94,.65) if j%3 else R(.27,.78)
        d=R(.49,1.)
        return 268*d*sin(a),-382*d*cos(a)
    c.drops(142,path,(1.9,12.2),172,1.46,drag=3.3,start=.46,life=.85,heavy=True)
    # Independent long-lived beads, parabolic descent after losing thrust.
    for j,(dx,dy,d) in enumerate([(-149,-189,13),(-86,-317,10),(7,-279,14),(112,-270,16),
                                   (162,-202,9),(204,-170,12),(74,-334,9),(-34,-185,12),
                                   (-177,-119,9),(62,-126,8),(23,-380,6)]):
        q=.37+.63*rush(t,3.7)
        g=177+42*sin(j*31)
        x=dx*q
        y=dy*q+g*t*t
        speed=.63*3.7*exp(-3.7*t)/(1-exp(-3.7))
        a=atan2(dy*speed+2*g*t,dx*speed)
        size=d*(1.37-.29*t)
        # Near the apex the bead rounds off before its tail turns over.
        length=size*(1.07+1.71*min(1,hypot(dy*speed+2*g*t,dx*speed)/365))
        c.speck(x,y,length,size,a,'bean' if j%3 else 'drop',SOOT,1-.89*smooth(.69,1.035,t),PAPER,t*.37)
        # Wash trails thin behind the falling beads.
        down=smooth(.39,.76,t)
        c.speck(x-1,y-1.09*size,length*1.56,size*.36,1.53,'drop',INK,down*c.powder*.83,BONE,t*.45)

PAINTERS=dict(zip(SPEC,[light,heavy,thrust,blunt,block,parry,wall,swing,critical]))

def render(proof=False):
    frames={}
    for k,sp in INFO.items():
        start=time.time()
        frames[k]=ims=[]
        w,h=sp['width'],sp['height']
        atlas=Image.new('RGBA',(4*w,sp['rows']*h),(*INK,0))
        areas=[]
        for i in range(sp['frames']):
            c=Cel(k,i)
            PAINTERS[k](c)
            im=c.finish(proof)
            ims.append(im)
            areas.append(round(np.asarray(im.getchannel('A')).sum()/255.))
            atlas.paste(im,(i%4*w,i//4*h))
        if not proof:
            atlas.save(OUT/sp['file'],compress_level=6)
        print(k,areas,'%.2fs'%(time.time()-start),flush=True)
    if not proof:
        (OUT/'effects.json').write_text(json.dumps(INFO,indent=2)+'\n')
    return frames

def saved():
    frames={}
    for k,sp in INFO.items():
        with Image.open(OUT/sp['file']) as im:
            w,h=sp['width'],sp['height']
            assert im.mode=='RGBA' and im.size==(w*4,h*sp['rows'])
            frames[k]=[]
            for i in range(4*sp['rows']):
                x,y=i%4*w,i//4*h
                m=im.crop((x,y,x+w,y+h))
                box=m.getchannel('A').getbbox()
                if i>=sp['frames']:
                    assert box is None
                    continue
                assert box and box[0]>=6 and box[1]>=6 and box[2]<=w-6 and box[3]<=h-6,(k,i,box)
                assert np.asarray(m)[:,:,:3].min()>0,(k,i,'empty RGB')
                frames[k].append(m)
    return frames

@lru_cache(None)
def reference(n):
    return Image.open(f'refs/{n}.jpg').convert('RGB')

@lru_cache(None)
def stone(w,h,dark):
    # Close crop of the arena paving, value-compressed to keep focus on the stroke.
    m=ImageOps.fit(reference(3).crop((20,590,722,954)),(w,h)).convert('L')
    tone=np.asarray(m).astype('f')
    tone-=tone.mean()
    tone*=.38 if dark else .52
    seed=np.random.default_rng(73)
    tone+=field(w,h,seed,[(1,1,4),(4,4,2),(39,34,3)])
    base=(48,46,44) if dark else (211,205,194)
    return Image.fromarray(np.clip(tone[:,:,None]+np.array(base),0,255).astype('uint8'))

@lru_cache(None)
def font(px,kind='body'):
    root='/System/Library/Fonts/Supplemental/'
    choices={'title':[root+'Baskerville.ttc',root+'Georgia.ttf','DejaVuSerif.ttf'],
             'body':[root+'Arial.ttf','DejaVuSans.ttf'],
             'mono':['/System/Library/Fonts/Menlo.ttc','DejaVuSansMono.ttf']}
    for fn in choices[kind]:
        try: return ImageFont.truetype(fn,px)
        except OSError: pass
    return ImageFont.load_default(size=px)

def fit(im,w,h,pad=0):
    return ImageOps.contain(im,(w-pad*2,h-pad*2),Image.Resampling.LANCZOS)

def place(dst,src,x,y):
    dst.paste(src,(round(x-src.width/2),round(y-src.height/2)),src)
def on_stone(m,w,h,dark):
    panel=stone(w,h,dark).copy()
    place(panel,fit(m,w,h),w/2,h/2)
    return panel
# Contact points measured in the original 1920x1080 reference images.
SCENES={
 'hit-light':(4,559,581,153), 'hit-heavy':(3,950,422,186),
 'hit-thrust':(4,540,528,147),'hit-blunt':(3,880,512,191),
 'block':(4,897,612,165),'parry':(5,932,404,151),
 'wall':(4,1422,492,191),'swing':(2,971,664,143),
 'critical':(3,955,546,179)}
def in_game(k,im,w,h):
    n,x,y,scale=SCENES[k]
    ref=reference(n)
    s=INFO[k]
    f=im.resize((round(scale*s['size']),round(scale*s['size']*im.height/im.width)),
                Image.Resampling.LANCZOS)
    px,py=s['anchor']
    view=ref.copy()
    view.paste(f,(round(x-f.width*px),round(y-f.height*py)),f)
    cx=x+f.width*(.5-px)
    cy=y+f.height*(.5-py)
    dx=max(f.width*.65,304,f.height*.605*w/h)
    dy=dx*h/w
    cy=max(dy,min(view.height-dy,cy))
    return view.crop((round(cx-dx),round(cy-dy),round(cx+dx),round(cy+dy))).resize((w,h),Image.Resampling.LANCZOS)

def contact(frames,label='proof'):
    for scene in ('light','dark','game'):
        w,h=264,149
        proof=Image.new('RGB',(w*5,9*(h+2)),INK)
        for row,(name,ims) in enumerate(frames.items()):
            n=len(ims)
            for col,i in enumerate((0,1,round(.33*(n-1)),round(.55*(n-1)),round(.78*(n-1)))):
                tile=in_game(name,ims[i],w,h) if scene=='game' else on_stone(ims[i],w,h,scene=='dark')
                proof.paste(tile,(w*col,row*(h+2)))
        proof.save(CHECK/(label+'-'+scene+'.jpg'),quality=95,subsampling=0)
    # Every neighbouring pair, composited first on two grounds so RGB bleed
    # cannot appear in the difference. Play at 5 fps to inspect small escapes.
    stats={}
    seq=[]
    board=Image.new('RGB',(14*136,9*96),INK)
    for row,(name,ims) in enumerate(frames.items()):
        last=None
        series=[]
        for i,m in enumerate(ims):
            light=on_stone(m,320,190,False)
            dark=on_stone(m,320,190,True)
            combined=Image.new('RGB',(640,190))
            combined.paste(light)
            combined.paste(dark,(320,0))
            if last is None:
                last=Image.new('RGB',combined.size)
                last.paste(stone(320,190,False))
                last.paste(stone(320,190,True),(320,0))
            delta=ImageChops.difference(last,combined).convert('L')
            series.append(round(float(np.mean(np.asarray(delta))),3))
            d=delta.point(lambda p:min(255,round(p*2)))
            board.paste(d.crop((0,0,320,190)).resize((136,94)),(i*136,row*96))
            frame=Image.new('RGB',(960,380),INK)
            frame.paste(combined)
            frame.paste(d,(0,190))
            frame.paste(in_game(name,m,320,190),(640,0))
            pen=ImageDraw.Draw(frame)
            pen.text((666,233),name,font=font(36,'title'),fill=BONE)
            pen.text((666,293),f'{i+1:02d} / {len(ims):02d}',font=font(18,'mono'),fill=DUST)
            seq.append(frame)
            last=combined
        stats[name]=series
    board.save(CHECK/(label+'-delta.jpg'),quality=96)
    (CHECK/(label+'-delta.json')).write_text(json.dumps(stats,indent=2))
    film(CHECK/(label+'-motion.mp4'),5,seq)

def film(path,fps,seq):
    seq=iter(seq)
    first=next(seq)
    cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24',
         '-video_size',f'{first.width}x{first.height}','-r',str(fps),'-i','pipe:0',
         '-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','15','-preset','veryfast',
         '-movflags','+faststart',str(path)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        proc.stdin.write(first.tobytes())
        for frame in seq: proc.stdin.write(frame.tobytes())
        proc.stdin.close()
        if proc.wait(): raise RuntimeError('ffmpeg failed')

# --- Dailies -------------------------------------------------------------
PAGE=(24,23,22)
PARCHMENT=(232,225,211)
MUTED=(178,168,150)
RULE=(72,68,62)

def lettering(pen,xy,words,px,kind='body',color=PARCHMENT,anchor='lm'):
    pen.text(xy,words,fill=color,font=font(px,kind),anchor=anchor)

def ident(frames):
    # A small brush signature repurposed from the parry.
    return frames['parry'][1].resize((96,96),Image.Resampling.LANCZOS)

def header(im,frames,pad,titleY,px,label):
    pen=ImageDraw.Draw(im)
    z=round(px*1.65)
    place(im,fit(ident(frames),z,z),pad+z*.5,titleY)
    lettering(pen,(pad+z+px//3,titleY),'Lighter Than the Dead',px,'title')
    lettering(pen,(im.width-pad,titleY+1),label,round(px*.37),'mono',MUTED,'rm')
def tag(pen,k,x,y,index,scale=1):
    s=INFO[k]
    lettering(pen,(x,y-round(scale*35)),f'{index:02d}',round(scale*13),'mono',MUTED)
    lettering(pen,(x,y),k,round(scale*31),'title')
    lettering(pen,(x,y+round(scale*37)),f"{s['frames']} frames  /  {s['seconds']:.2f} s",
              round(scale*14),'body',MUTED)

def sheet(frames):
    W,H=2048,2658
    pad=44
    tw,th=416,267
    left,top=328,159
    page=Image.new('RGB',(W,H),PAGE)
    header(page,frames,pad,63,58,'WEAPON IMPACTS   /   FOUR MOMENTS')
    d=ImageDraw.Draw(page)
    for i,word in enumerate(('CONTACT','ATTACK','RELEASE','DECAY')):
        lettering(d,(left+i*(tw+4),133),word,17,'mono',MUTED)
    for row,(k,ims) in enumerate(frames.items()):
        y=top+row*(th+6)
        d.line((pad,y,left-25,y),fill=RULE,width=2)
        tag(d,k,pad,y+th//2,row+1,1.53)
        elapsed=[0,1,round(.37*(len(ims)-1)),round(.63*(len(ims)-1))]
        for col,i in enumerate(elapsed):
            x=left+col*(tw+4)
            panel=on_stone(ims[i],tw,th,col%2)
            page.paste(panel,(x,y))
            lettering(d,(x+14,y+th-19),f'{i+1:02d}',15,'mono',MUTED if col%2 else SLATE)
    page.save(OUT/'sheet.jpg',quality=96,subsampling=0)

def chapters(frames):
    w,h=1280,720
    tw,th=254,190
    X=[210,466,746,1002]
    fps=60
    for group,seconds in enumerate((6,6,8)):
        canvas=Image.new('RGB',(w,h),PAGE)
        header(canvas,frames,24,41,38,f'WEAPON IMPACTS    /    0{group+1}   OF   03')
        pen=ImageDraw.Draw(canvas)
        for x,label in [(X[0],'1x    NORMAL SPEED'),(X[2],'1/4x    SLOW MOTION')]:
            lettering(pen,(x,91),label,15,'mono',PARCHMENT)
            pen.line((x+196,91,x+2*tw,91),fill=RULE)
        runs=[]
        for j,k in enumerate(list(frames)[group*3:group*3+3]):
            y=113+j*(th+5)
            tag(pen,k,24,y+th//2,group*3+j+1)
            pen.line((24,y,X[0]-21,y),fill=RULE)
            for slow in range(2):
                # Each take plays in real seconds. Only pauses vary so a take
                # never gets cut off at a chapter change.
                duration=INFO[k]['seconds']*(4 if slow else 1)
                repeats=max(1,round(seconds/(duration+.51)))
                period=seconds/repeats
                if period<duration: period=seconds/(repeats-1)
                runs.append((y,slow,duration,period,k))
                for dark in range(2):
                    canvas.paste(stone(tw,th,dark),(X[slow*2+dark],y))
        samples={k:[fit(m,tw,th) for m in frames[k]] for k in list(frames)[group*3:group*3+3]}
        for step in range(seconds*fps):
            out=canvas.copy()
            for y,slow,duration,period,k in runs:
                t=step/fps+.0000001
                frac=(t%period)/duration
                if frac<1:
                    tiles=samples[k]
                    m=tiles[int(frac*len(tiles))]
                    for dark in range(2):
                        place(out,m,X[2*slow+dark]+tw/2,y+th/2)
            yield out

def dataurl(im,kind='PNG'):
    stream=io.BytesIO()
    im.save(stream,format=kind,quality=94)
    return 'data:image/'+kind.lower()+';base64,'+base64.b64encode(stream.getvalue()).decode('ascii')

def player(frames):
    # Everything including the PNGs is inline. file:// works without fetch,
    # an HTTP server, CDNs or fonts from the web.
    tpl=(ART/'player.html').read_text()
    atlas={k:'data:image/png;base64,'+base64.b64encode((OUT/v['file']).read_bytes()).decode('ascii')
           for k,v in INFO.items()}
    subst={'@SPEC@':json.dumps(INFO),'@ATLAS@':json.dumps(atlas),'@SEAL@':dataurl(ident(frames)),
           '@LIGHT@':dataurl(stone(582,398,0),'JPEG'),'@DARK@':dataurl(stone(582,398,1),'JPEG')}
    for k,v in subst.items(): tpl=tpl.replace(k,v)
    (OUT/'preview.html').write_text(tpl)

NOTES="""# Weapon impacts

The finest parry hairs and the last drops of the critical hit are easy to lose over dark, detailed armor. The hammer chips still read a little angular up close. I kept the highlights small to protect the silhouette of the foe.

I judged scale against the supplied stills. The widths in metres and placement need a check in the moving game camera. Anchors are measured from the top left. Lay swing on the ground and draw the other eight facing the camera. All nine are single plays with normal straight-alpha blending.

Run `python3 make.py` in the parent folder to rebuild from the two paint plates in `art/` and the supplied references. The player and movie insert a short rest between plays. The sheets contain only the timed frames and transparent grid padding.
"""

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    modes=parser.add_mutually_exclusive_group()
    modes.add_argument('--proof',action='store_true')
    modes.add_argument('--show',action='store_true')
    opt=parser.parse_args()
    if opt.proof:
        contact(render(True))
        return
    if not opt.show: render()
    frames=saved()
    contact(frames,'final')
    sheet(frames)
    player(frames)
    (OUT/'notes.md').write_text(NOTES)
    film(OUT/'preview.mp4',60,chapters(frames))
if __name__=='__main__': main()
