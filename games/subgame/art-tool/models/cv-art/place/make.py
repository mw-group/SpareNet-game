"""Offline build. Run python3 make.py. Requires only NumPy, Pillow,
art/ (source plates, notes and page template) and refs/ (inspection backgrounds).
Supply effect names to repaint just those sheets. Use --proof for extra contacts.
"""
from pathlib import Path
from functools import lru_cache
import base64, io, json, math, random
from math import sin, cos, exp, sqrt, pi
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'
OUT.mkdir(exist_ok=True)
TAU = 2*math.pi
F = np.float32
SHEETS = {}

def spec(key, frames, seconds, size, anchor=(128,128), loop=True, large=False,
         faces='camera', blend='normal'):
    n = 512 if large else 256
    SHEETS[key] = dict(file=key+'.png', columns=4, rows=(frames+3)//4,
        frames=frames, width=n,height=n,seconds=seconds,loop=loop,
        anchor=[round(q/256,6) for q in anchor],size=size,faces=faces,blend=blend)

spec('dust-beam',16,8,3.6,large=True)
spec('sand-drift',16,4,4.5,(128,177),large=True)
spec('dust-devil',16,3,3.2,(128,227))
spec('heat',16,4,3.8,(128,227))
spec('steam-jet',16,1.6,1.65,(15,154),large=True)
spec('steam-soft',16,6,2.4,(128,221),large=True)
spec('drip',10,1.2,1.25,(128,19),False)
spec('water-ring',12,2,.84,loop=False,faces='ground')
spec('papers',16,5,1.55,(128,218))
spec('leaves',16,4,1.55,(128,197))
spec('tube-moths',16,4,.44)
spec('cable-sparks',12,.9,1.5,(127,20),False)
spec('step-dust',8,.4,.82,(121,188),False)
spec('land-dust',10,.6,1.86,(128,195),False)
spec('slide-dust',10,.7,2.15,(49,185),False)
spec('case-smoke',10,1.2,.38,(111,227),False)
spec('birds',16,4,10.5,faces='up')
spec('cloud',12,12,36,loop=False,faces='up')

def sat(x):
    return np.clip(x,0,1)

def smooth(a,b,x):
    z=sat((x-a)/(b-a))
    return z*z*(3-2*z)

def gauss(x):
    return np.exp(-np.minimum(x*x,70))

def window(a,b,w,x):
    return smooth(a,a+w,x)*smooth(b,b-w,x)

def unit(rgb):
    return np.asarray(rgb,F)/255.

def u8(arr):
    return np.uint8(sat(arr)*255+.5)

def lerp(a,b,f):
    return a+(b-a)*f

def palette(lo,hi,value):
    return lerp(unit(lo),unit(hi),sat(value)[...,None])

def bilinear(tex,x,y,repeat=False):
    h,w=tex.shape[:2]
    if not repeat:
        x=np.clip(x,0,w-1.001)
        y=np.clip(y,0,h-1.001)
    ix=np.floor(x).astype('i')
    iy=np.floor(y).astype('i')
    fx=x-ix.astype(F)
    fy=y-iy.astype(F)
    if repeat:
        ix &= w-1
        iy &= h-1
        jx,jy=(ix+1)&(w-1),(iy+1)&(h-1)
    else:
        jx,jy=ix+1,iy+1
    if tex.ndim==3:
        fx=fx[...,None]
        fy=fy[...,None]
    return lerp(lerp(tex[iy,ix],tex[iy,jx],fx),lerp(tex[jy,ix],tex[jy,jx],fx),fy)

@lru_cache(None)
def turbulence(seed):
    """Periodic fractal noise in material space. No per-frame random numbers."""
    rng=np.random.default_rng(seed)
    f=np.zeros((512,512),F)
    for i in range(7):
        n=8<<i
        tile=rng.standard_normal((n,n)).astype(F)
        edge=3
        tiled=Image.fromarray(np.pad(tile,edge,mode='wrap'))
        f += .62**i*np.asarray(tiled.resize((512,512),Image.Resampling.BICUBIC,
                          box=(edge,edge,n+edge,n+edge)))
    return (f-f.mean())/f.std()

def noise(x,y,seed=9):
    # One tile per 256 drawing units
    return bilinear(turbulence(seed),2*x,2*y,True)

@lru_cache(None)
def swatch(k):
    boxes=[(11,60,408,362),(424,64,832,334),(850,19,1249,402),
           (27,462,394,815),(513,426,750,831),(839,469,1254,764),
           (5,963,416,1107),(424,950,829,1121),(839,951,1249,1116)]
    src=np.asarray(Image.open(ROOT/'art/air.png').crop(boxes[k]),F)/255
    lum=np.max(src,axis=-1)
    # Remove the black plate and preserve high contrast self-shadow.
    mask=smooth(.009,.055,lum)
    y,x=np.indices(lum.shape,dtype=F)
    mask*=window(0,lum.shape[1]-1,9,x)*window(0,lum.shape[0]-1,10,y)
    if k<=2:
        a=sat(lum*1.5)**.64
        c=palette((83,57,48),(255,211,150),lum**.91)
    elif k<=5:
        a=sat(lum*1.32)**.79
        c=palette((62,81,103),(248,247,237),lum**.86)
    else:
        a=sat(lum*1.6)**.75
        c=src/np.maximum(.05,a[...,None])
        c=lerp(c,palette((74,83,114),(253,199,149),lum),.46)
    return np.dstack((c,a*mask)).astype(F)

def over(layer,c,a):
    a=sat(a)[...,None]
    layer[...,:3]+=a*(c-layer[...,:3])
    layer[...,3:]+=a*(1-layer[...,3:])

@lru_cache(None)
def axis(n):
    return (np.arange(n,dtype=F)+.5)*256/n

class Film:
    """Linear coverage, premultiplied working buffers. Screen Y points down."""
    def __init__(self,n):
        self.n=n
        self.s=n/256
        self.im=np.zeros((n,n,4),F)
        self.x=axis(n)[None,:]
        self.y=axis(n)[:,None]

    def patch(self,cx,cy,rx,ry):
        l=max(0,int((cx-rx)*self.s))
        r=min(self.n,math.ceil((cx+rx)*self.s))
        t=max(0,int((cy-ry)*self.s))
        b=min(self.n,math.ceil((cy+ry)*self.s))
        if l>=r or t>=b: return None
        return self.im[t:b,l:r], self.x[:,l:r]-cx, self.y[t:b]-cy

    def wash(self,c,a):
        over(self.im,c,a)

    def mist(self,cx,cy,rx,ry,col,opacity,slant=0):
        p=self.patch(cx,cy,rx*2.55,(ry+abs(slant)*rx)*2.55)
        if p is None or opacity<.001: return
        layer,x,y=p
        over(layer,unit(col),opacity*gauss(x/rx)*gauss((y-slant*x)/ry))

    def fleck(self,cx,cy,r,col,opacity,dx=0,dy=0):
        if r<.04 or opacity<.003: return
        p=self.patch(cx,cy,r+abs(dx)+1,r+abs(dy)+1)
        if p is None: return
        layer,x,y=p
        k=sat((x*dx+y*dy)/max(.0001,dx*dx+dy*dy))
        d=np.sqrt((x-k*dx)**2+(y-k*dy)**2)
        a=sat(.5+(r-d)*self.s)*(1-.52*min(1,(dx*dx+dy*dy)/max(.01,r*r))*k)*opacity
        over(layer,unit(col),a)

    def puff(self,k,cx,cy,w,h,alpha,angle=0,warp=.03,phase=0,erosion=0,
             seed=0,shade=1,flip=False,slope=0):
        if alpha<=.002 or min(w,h)<1:return
        src=swatch(k)
        co,si=cos(angle),sin(angle)
        rx=abs(w*co)+abs(h*si)
        ry=abs(h*co)+abs(w*si)+abs(slope*rx)
        p=self.patch(cx,cy,.69*rx,.69*ry)
        if p is None:return
        layer,x,y=p
        y=y-x*slope
        u=(co*x+si*y)/w
        v=(co*y-si*x)/h
        if flip:u=-u
        a=u*99+seed*43
        b=v*99+seed*69
        if warp:
            du=warp*noise(a+12*sin(phase),b+10*cos(phase))
            dv=warp*noise(a-19+11*cos(phase),b+105+14*sin(phase),12)
            u=u+du
            v=v+dv
        sample=bilinear(src,(u+.5)*(src.shape[1]-1),(v+.5)*(src.shape[0]-1))
        cov=sample[...,3]
        if erosion>0:
            cov*=smooth(erosion*1.55-.84,erosion*1.55+.13,
                        .47*cov+.32*noise(1.72*a,1.72*b,13))
        over(layer,sat(sample[...,:3]*shade),cov*alpha)

    def finish(self,n):
        if n!=self.n:
            self.im=np.stack([np.asarray(Image.fromarray(self.im[...,j]).resize(
                (n,n),Image.Resampling.BOX)) for j in range(4)],axis=-1)
        a=self.im[...,3]
        # Soft safety roll-off before the completely untouched six-pixel band.
        ramp=window(6,n-6,8 if n==256 else 16,np.arange(n)+.5)
        alpha=u8(a*ramp[None,:]*ramp[:,None])
        rgb=u8(self.im[...,:3]/np.maximum(.00001,a[...,None]))
        bleed(rgb,alpha>0)
        return np.dstack([rgb,alpha])

def bleed(rgb,valid):
    """Extend the actual straight colour to the full tile, never between tiles.
    First resolve the fine contours, then jump-flood the empty interior."""
    if not valid.any():return
    h,w=valid.shape
    yy,xx=np.indices((h,w),dtype='i')
    sy,sx=np.where(valid,yy,-1),np.where(valid,xx,-1)
    dist=np.where(valid,0,9999999).astype('i')
    for stride in [1,2]+[1<<k for k in range(int(math.log2(w))-1,-1,-1)]:
        # Separating X/Y lets each pass include diagonals.
        for axis_id in (0,1):
            for d in (-stride,stride):
                src=[slice(None),slice(None)]
                dst=src.copy()
                src[axis_id]=slice(max(0,-d),min(w,w-d))
                dst[axis_id]=slice(max(0,d),min(w,w+d))
                src,dst=tuple(src),tuple(dst)
                i,j=sy[src],sx[src]
                nd=(i-yy[dst])**2+(j-xx[dst])**2
                take=(i>=0)&(nd<dist[dst])
                np.copyto(dist[dst],nd,where=take)
                np.copyto(sy[dst],i.copy(),where=take)
                np.copyto(sx[dst],j.copy(),where=take)
    rgb[:]=rgb[sy,sx]

def beam(f,t):
    x,y=f.x,f.y
    a=TAU*t
    v=x+.68*y-216
    cone=1+.001*(y-120)
    g=gauss(v/(31*cone))
    extent=window(11,247,70,y)*window(13,245,32,x)
    bands=(gauss((v+21)/(9*cone))*.33+gauss((v-12)/(4*cone))*.21+
           gauss((v-24)/(15*cone))*.45+g)
    f.wash(unit((216,143,72)),extent*bands*.146)
    f.wash(unit((255,211,135)),extent*g*.068*(1+.15*noise(v*2,y*.33+5*sin(a))))
    rng=random.Random(24)
    for i in range(44):
        y0=rng.uniform(24,229)
        d=rng.gauss(0,25)
        p=a+rng.random()*TAU
        cy=y0+sin(p)*rng.uniform(2,11)+2*sin(2*p)
        cx=216-.68*y0+d+cos(p)*rng.uniform(2,13)+1.7*sin(2*p)
        r=rng.uniform(.32,1.24)*(1.35 if i%9==0 else 1)
        light=exp(-((cx+.68*cy-216)/40)**2)
        opacity=window(10,245,20,cy)*window(15,241,22,cx)*(.35+.63*light)*(.86+.14*sin(p))
        if i%7==0:
            f.mist(cx,cy,r*1.85,r*1.85,(255,219,154),opacity*.61)
        else:
            f.mist(cx,cy,r*2.7,r*2.7,(255,189,100),opacity*.19)
            f.fleck(cx+.25,cy+.37,r*1.22,(107,69,37),opacity*.9)
            f.fleck(cx,cy,r,(255,234,180),opacity,.26*cos(p),.39*sin(p))

def sand(f,t):
    rng=random.Random(78)
    a=TAU*t
    x,y=f.x,f.y
    e=window(8,249,56,x)
    f.mist(128,179,68,7,(90,49,32),.27)
    for j,(cy,rad,slant,w,scale) in enumerate([
            (158,15,-.079,.29,1.1),(167,6,.035,.45,1.6),
            (172,4,-.037,.6,1.25),(177,3,-.014,.37,1.8)]):
        u=x*scale-t*256+63*j
        v=y-cy-slant*(x-128)
        v=v+(.27*rad)*noise(u*.5-t*128+22*j,y*.75,18)+.17*rad*np.sin(u*pi/32+j)
        body=gauss(v/rad)*e
        s=noise(u+v*1.5,v*5+65*j)
        fil=noise(u*2+v,v*18+21*j,12)
        a1=body*(.56+.22*s+.17*fil)
        f.wash(palette((108,60,34),(255,209,139),.52-.35*v/rad+.17*s),a1*w)
    for j in range(9):
        p=(t+rng.random())%1
        cx=18+218*p
        h=rng.uniform(9,31)
        f.puff([0,2][j%2],cx,172-h*.35+sin(TAU*p+j)*4,87,h,
            .24*sin(pi*p)**2,warp=.043,phase=TAU*p,seed=j,slope=-.11)
    # Long fine filaments shearing away above the faster ground streaks.
    for j in range(4):
        v=x-256*t+62*j
        h=y-166+5*j+.06*(x-95)+2.7*noise(v,.25*y+j*27)
        f.wash(unit((241,189,125)),gauss(h/(2.4+.56*j))*e*sat(.11+.064*noise(v,h*4)))
    for i in range(135):
        p=(rng.random()+t)%1
        y0=rng.uniform(168,183)
        cy=y0-rng.expovariate(.1)*abs(sin((p*2+rng.random())*pi))
        r=rng.uniform(.17,.51)
        f.fleck(14+p*225,cy,r,[(255,223,158),(99,56,34),(238,165,96)][i%3],
                .73*window(0,1,.19,p),-rng.uniform(.34,2.1),.05)

def devil(f,t):
    x,y=f.x,f.y
    ang=t*TAU
    height=(226-y)/205
    center=128+height*(19+15*sin(ang)) + (6+height*8)*np.sin(7*height+ang)-6*sin(ang)
    width=10+43*sat(height)**1.6+13*gauss((height-.037)/.062)
    local=(x-center)/width
    h=height
    gate=window(-.044,1.01,.14,h)*smooth(-.03,.016,h)
    aa=noise(local*22+14*cos(ang),130*h-23*sin(ang),15)
    edge=local+.16*aa
    swirl=3.4*local-33*h+ang*2+.57*aa
    rib=np.sin(swirl)
    n=noise(24*edge-18*sin(ang),146*h+17*cos(ang)+8*edge,12)
    mist=gauss(edge*.79)*gate*(.22+.09*aa+.09*n)
    f.wash(palette((138,83,54),(249,199,143),.52-.31*edge+.13*n),mist)
    core=(.61+.18*rib+.19*n+.12*aa)*gauss(edge*1.4)*gate
    f.wash(palette((99,63,46),(253,207,148),.55-.44*edge+.18*rib+.14*n),core)
    rng=random.Random(67)
    f.mist(128,227,38,4,(71,46,36),.43)
    for j in range(20):
        p=(t+j/20)%1
        u=p*TAU
        swirl=u*2+j*2.4
        mid=128+p*(19+15*sin(ang))+(6+p*8)*sin(7*p+ang)-6*sin(ang)
        w=14+38*p
        f.puff(2,mid+cos(swirl)*w*.62,225-p*191,w*1.65,w*.88,
            .39*window(0,1,.26,p),angle=-.31,warp=.044,phase=u,
            seed=j,shade=.89+.11*sin(swirl),flip=j%2)
    for j in range(8):
        b=ang+j*TAU/8
        f.puff(j%3 and 2 or 0,128+cos(b)*34,218+7*sin(b),50,18,
               .4,angle=.13*cos(b),seed=j,phase=ang,shade=.9+.1*sin(b))
    for i in range(172):
        p=(rng.random()+t)%1
        spin=p*TAU+rng.random()*TAU
        r=rng.uniform(.27,.89)
        lift=rng.expovariate(.023)
        cx=128+cos(spin)*rng.uniform(23,69)*(1-p*.43)+p*10
        cy=223+sin(spin)*7-lift*p
        f.fleck(cx,cy,r,[(253,194,111),(93,56,31)][i%2],
                .79*window(0,1,.18,p)*smooth(30,61,cy),sin(spin)*1.6,.26)

def heat(f,t):
    x,y=f.x,f.y
    a=t*TAU
    dy=5*np.sin(x*.049+a)+2.5*np.sin(.08*x-.029*y-2*a)
    w=dy+4*noise(x*.45+7*sin(a),y*.8+7*cos(a))
    u=(y+w)*pi/27
    dx=18*np.sin(u+a+.018*x)+9*np.sin(1.67*u+2*a-.044*x)+5*np.sin(3*u+3*a+.012*x)
    dy=22*np.cos(u+a+.018*x)+10*np.cos(2.19*u+2*a-.034*x)+6*np.cos(3*u+3*a+.04*x)
    cov=window(12,244,55,x)*window(15,237,63,y)
    f.wash(np.stack([128+.42*dx,128+.43*dy,155-abs(dx)*.09-abs(dy)*.14],-1)/255,cov)

def jet(f,t):
    x,y=f.x,f.y
    u=(x-15)/217
    a=t*TAU
    k=sat(u)
    # Nozzle, fast entrainment and buoyant turn as the jet loses momentum
    cy=154-3*k-39*k**2.6
    rad=1.7+21*k+37*k*k
    m=(y-cy)/rad
    adv=1.3*x-256*t
    cross=noise(adv,1.32*y,21)
    flow=m+.23*cross+.22*np.sin(.057*x-a*2)*k
    n=noise(adv+cross*4,flow*25+69,14)
    d=noise(adv*2,flow*62+29,20)
    cov=window(14,239,3,x)*smooth(1.05,.46,u)*gauss(flow*.99)
    f.wash(palette((65,83,107),(243,245,240),.52-.4*m+.23*n),
           cov*(.69+.23*n+.12*d)*(.95-.43*k))
    rng=random.Random(321)
    for j in range(15):
        p=(t+j/15)%1
        q=1.24*p-.24*p*p
        w=13+q*88
        cx=18+181*q
        cy=154-3*q-39*q**2.6+q*rng.uniform(-34,29)+7*q*sin(a+j)
        f.puff(3,cx,cy,w,w*(.44+.54*q),.62*window(0,1,.36,p),
              angle=.4*sin(j*8+p*3),phase=a+j,seed=j,erosion=.46*p,flip=j%2)
    f.wash(unit((216,225,231)),gauss(flow*2)*window(13,92,4,x)*smooth(90,25,x)*.57)
    f.puff(5,77,148,134,59,.37,angle=-.114,warp=.015,phase=a)

def soft(f,t):
    x,y=f.x,f.y
    h=(220-y)/195
    a=t*TAU
    k=sat(h)
    u=x-28*k**2-12*k*np.sin(y*.044+a)
    v=1.72*y+256*t
    n=noise(u*.83,v,13)
    lane=noise(u*2.2+8*n,v,15)
    base=window(-.045,1,.22,h)*smooth(-.04,.03,h)*gauss((u-128)/(56+14*k))
    f.wash(palette((62,82,99),(236,241,233),.51+.23*n+.16*lane),
           base*(.2+.088*n+.04*lane))
    rng=random.Random(57)
    for j in range(16):
        p=(t+j*.3125)%1
        drift=rng.uniform(-51,45)
        cx=125+drift*(.78+.24*p)+p*(16*sin(TAU*p+j*3)+p*23)
        cy=218-p*171
        w=rng.uniform(44,74)*(1+.86*p)
        f.puff(3 if j%4 else 4,cx,cy,w*.86,w*1.23,.37*window(0,1,.36,p),
              angle=.25*sin(TAU*p+j),phase=TAU*p,seed=j,warp=.021,
              flip=j%2,erosion=p*.36)
    for i in range(4):
        c=88+27*i
        s=(x-c-12*k*np.sin(y*.058+i+a)+2*n)/(7+20*k)
        f.wash(unit((205,216,210)),gauss(s)*gauss((h-.115)/.17)*smooth(-.024,.079,h)*(.2+.072*n))

    for axis_id in (0,1):
        f.im=sum(np.roll(f.im,i,axis_id)*w for i,w in
                 zip(range(-3,4),(.04,.11,.21,.28,.21,.11,.04)))

def bead(f,cx,cy,r,ry,amount=1,tilt=0,neck=0):
    """Sky reflection, a dark reflected floor and a refracted pool of light."""
    p=f.patch(cx,cy,r*1.5+abs(tilt*ry)+2,ry*1.28+2)
    if p is None:return
    layer,x,y=p
    v=y/ry
    u=(x+tilt*y)/r/(1+neck*np.minimum(.32,v))
    d=np.sqrt(u*u+v*v)
    edge=sat(.5+(1-d)*min(r,ry)*f.s)
    side=sat(.51-.37*u-.49*v)
    base=palette((32,48,56),(129,151,166),side)
    over(layer,base,amount*edge*(.38+.53*smooth(.35,.91,d)))
    over(layer,unit((203,233,238)),amount*edge*gauss((v-.5)*3)*gauss((u-.17)*1.4))
    over(layer,unit((237,245,238)),amount*edge*(.93*gauss((d-.82)*9)*side+
        gauss((u+.36)*3.7)*gauss((v+.43)*5)))
    f.fleck(cx-.43*r+tilt*ry*.4,cy-.42*ry,max(.24,r*.21),(243,249,242),amount*.97)

def ripple(f,cx,cy,r,scale,strength,time,width=1):
    p=f.patch(cx,cy,r+12,r*scale+12)
    if p is None or strength<.001:return
    layer,x,y=p
    y=y/scale
    h=np.arctan2(y,x)
    dist=np.sqrt(x*x+y*y)-r
    d=(dist+.39*np.sin(6*h+.1*r)+.21*np.sin(h*13-.08*r)+.075*np.sin(31*h))/width
    irregular=.58+.24*np.sin(h*5+time*4)+.19*np.cos(h*17+time*5)
    irregular*=.83+.22*np.sin(h*3-.12*r)+.16*np.sin(h*12+.15*r)
    a=strength*irregular
    shade=.47+.53*np.cos(h+1.1)
    over(layer,unit((29,43,51)),a*gauss(d*.75)*.97)
    over(layer,unit((95,130,148)),a*(gauss((d-2.45)*.72)+gauss((d+2.4)*.94))*.46)
    over(layer,unit((220,240,243)),a*(gauss((d+1.65)*1.33)*(.22+1.19*shade)+
                                  gauss((d-1.4)*1.3)*(1.29-shade)))
    over(layer,unit((251,240,208)),a*gauss((d+1.26)*2.7)*smooth(.5,.85,shade))

def drip(f,t):
    b=t*9
    if b<5:
        s=b/5
        cx=128+1.8*s*s
        cy=27+182*s*s
        ry=8+11*s+4*gauss((b-.85)/.76)
        r=6.3-2.48*s
        if b<1.65:
            f.mist(128,24,2.1,6,(141,182,197),.72)
            bead(f,128,23,2.2,6.4,.88)
        bead(f,cx,cy,r,ry,.97,-.012,.51*(1-s))
        if b>=1.65:
            bead(f,cx-.24,cy-ry-4-9*s,1.5,2.3+s*2,.85)
        if b>=3:
            f.mist(cx,cy-ry*.6,r*.61,ry*1.3,(180,213,225),.22)
        f.mist(130,210,11-6*s,1.3,(18,26,30),.39*s*s)
        return
    s=(b-5+.23)/4.5
    ripple(f,130,211,13+s**.76*77,.235,.93*(1-s**1.6),s,2.6)
    ripple(f,130,211,4+s**.86*58,.24,.78*(1-s),s,2.1)
    rng=random.Random(32)
    for i in range(16):
        vx=rng.uniform(-52,52)
        vz=rng.uniform(-8,8)
        duration=rng.uniform(.31,.99)
        h=rng.uniform(8,41)*(1-.34*abs(vx)/52)
        radius=rng.uniform(.85,2.25)
        q=s/duration
        if q>=1:continue
        cx=130+vx*(.2+.8*q)
        cy=210+vz*q-4*h*q*(1-q)
        r=radius*(1-.43*q)
        bead(f,cx,cy,r,r*(1.14+1.3*abs(1-2*q)),smooth(1,.73,q),
             .3*(vx/30)*(1-2*q))
    if s<.53:
        bead(f,130,204-15*sin(pi*s/.53),4.3-4*s,10-s*8,smooth(.53,.2,s),.05,-.22)

def ring(f,t):
    for i,delay in enumerate((0,.14,.237,.319)):
        q=(t+.037-delay)/(1.085-delay)
        if q<=0:continue
        r=(110-i*5.6)*q**.77
        weight=(1-.19*i)*smooth(0,.065,q)*smooth(.97,.4,q)
        if i==0:weight=smooth(1,.39,q)
        ripple(f,128,128,r,1,weight,t,1.72-.59*q-.12*i)
    if t<.34:
        rng=random.Random(55)
        for j in range(16):
            rad=(.11+t)*rng.uniform(42,88)
            theta=rng.uniform(0,TAU)
            bead(f,128+rad*cos(theta),128+rad*sin(theta),1.1,1.25,smooth(.33,.04,t))
        bead(f,128,128,4.9,5.1,smooth(.25,0,t))

def sparks(f,t):
    # Relative units in the vertical plane. Staggered cooling and one weak bounce.
    rng=random.Random(425)
    for j in range(8):
        start=[-.079,-.054,-.004,.003,.051,.084,.138,.19][j]
        q=t-start
        if q<0: continue
        vx=[-75,47,14,80,-39,31,-17,-55][j]
        vy=rng.uniform(54,120)
        grav=267
        stop=198+rng.uniform(-9,15)
        hit=(sqrt(vy**2+4*grav*stop)-vy)/(2*grav)
        age=q/hit
        dx=vx*(1-exp(-1.25*q))/.98
        dy=vy*q+grav*q*q
        alpha=smooth(.004,.098,q)*smooth(1.22,.54,age)
        if q>hit:
            dy=stop-max(0,89*(q-hit)-526*(q-hit)**2)
            alpha*=smooth(.16,.035,q-hit)
        x,y=127+dx,20+dy
        r=rng.uniform(.93,1.55)*(1-.44*sat(age))
        tv=vy+2*grav*q if q<=hit else -89+1052*(q-hit)
        tx=-vx*exp(-1.25*q)*.026
        ty=-tv*.026
        f.mist(x,y,r*5,r*5,(246,99,28),.27*alpha)
        f.fleck(x,y,r*1.76,(126,42,17),alpha*.95,tx*1.05,ty*1.05)
        f.fleck(x,y,r*1.27,(251,117,35),alpha,tx,ty)
        f.fleck(x-.15,y,r*.72,(255,204,112),alpha,tx*.51,ty*.51)

def chips(f,t,kind):
    rng=random.Random(235+kind)
    step,land,slide=kind==0,kind==1,kind==2
    for i in range([73,121,96][kind]):
        d=rng.uniform(0,.36 if slide else .103)
        q=t-d
        dx=rng.uniform(-1,1)
        if slide:dx=.37+.61*dx
        origin=[121,128,49][kind]
        span=[15,31,14][kind]
        x0=origin+span*(dx if land else rng.uniform(-1,1))+(d*270 if slide else 0)
        speed=dx*[103,99,98][kind]+[17,0,21][kind]
        base=[188,195,185][kind]+rng.uniform(-8,8)
        h=rng.uniform(4,[66,69,42][kind])*(1-.58*abs(dx))
        g=[333,457,490][kind]
        flight=2*sqrt(h/g)
        r=rng.uniform(.32,1.12)*(1.41 if i%7==0 else 1)
        spin=rng.random()*6
        if q<0:continue
        z=q
        life=flight
        for b in range(3):
            if z<=life:break
            z-=life
            life*=.32
        height=max(0,g*z*(life-z))
        # Tangential drag on contact lets the chips roll to rest.
        run=min(q,flight)+.12*(1-exp(-4.3*max(0,q-flight)))
        x=x0+speed*run/(1+.39*run)
        y=base-height
        a=window(10,246,17,x)*smooth(1.025,.49,t)*smooth(0,.061,q)*(.56+.44*smooth(flight+.11,flight-.03,q))
        if a<.006:continue
        if r>1.14:
            f.mist(x+height*.17,base,r*1.5+height*.05,.58,(65,45,34),a*.42/(1+.17*height))
        angle=spin+run*11
        sx,sy=r*cos(angle)*.86,r*sin(angle)*.86
        f.fleck(x+.24,y+.33,r,(75,47,33),a,sx,sy)
        f.fleck(x-.19*r,y-.32*r,r*.8,(173,109,61),a,sx,sy)
        f.fleck(x-.28*r,y-.51*r,r*.48,(253,206,144),a*.74,sx,sy)

def impact(f,t,kind):
    step,land,slide=kind==0,kind==1,kind==2
    x0=[121,128,49][kind]
    base=[188,195,185][kind]
    radius=[51,85,74][kind]
    ease=1-exp(-t*5.4)
    travel=147*(1-exp(-t*3.2)) if slide else 0
    middle=x0+travel*.51
    if slide:
        # Hold the trail down so that the isolated late eddy stays attached to the drag.
        for j in range(7):
            age=t-j*.046
            if age<0:continue
            cx=x0+18*j+age*29
            f.puff(2,cx,base-6-age*19,51+76*age,19+25*age,
                .38*smooth(0,.08,age)*smooth(.79,.19,age)*smooth(.94,.68,t),
                slope=-.095,flip=j%2,phase=age*2,seed=j,erosion=.52*age)
    f.mist(middle,base+1,radius*(.53+.36*ease),6,(79,47,33),.42*(1-t)**1.62)
    # Low shear layer hugging the contact plane.
    f.puff(1,middle,base-26,radius*(1+1.21*ease),86,
           1.04*smooth(.45,.049,t),warp=.012,erosion=t*.82,phase=2*t)
    rng=random.Random(186+kind)
    for j in range([10,16,15][kind]):
        p=rng.uniform(-1,1)
        birth=(p+1)*.2 if slide else rng.uniform(-.035,.074)
        q=t-birth
        size=rng.uniform(.61,1.22)
        jitter=rng.uniform(0,1)
        angle=rng.uniform(-.43,.43)
        if q<=0:continue
        speed=1-exp(-q*3.6)
        if slide:
            x=x0+148*(1-exp(-birth*4.2))+speed*42
            y=base-5-speed*(24+24*jitter)
        else:
            x=x0+p*(radius*(.43+.58*speed))+(speed*17 if step else 0)
            y=base-5-(1-abs(p)*.46)*(speed*(22+43*jitter)+7*t)
        w=(22+speed*54+21*q)*size
        h=w*(.92 if step else .77)*(.82+.35*jitter)
        a=.82*smooth(0,.077,q)*smooth(.99,.1,t)*smooth(1,.12,q)
        f.puff([0,2,2,0,2][j%5],x,y,w,h,a,angle+.71*p*q,.038,
               phase=j*.54+q*2.69,erosion=.79*q**1.47,seed=j,
               flip=j%4==2,shade=.94+.07*jitter)
    chips(f,t,kind)

def smoke(f,t):
    u=1-exp(-t*3.7)
    y=227-75-44*u-67*t
    f.puff(4,114+37*t,y+27,61+41*t,149+46*u,.98*smooth(1,.24,t),
           angle=.1+.12*u,warp=.007,phase=2*t,erosion=.81*t**1.5)
    x,y=f.x,f.y
    h=(227-y)/197
    bend=111+54*sat(h)**1.58+(3+12*h)*np.sin(h*11-4*t)+3*h*np.sin(28*h-t*8)
    s=(x-111-h*19-12*h*np.sin(16*h-5*t))/(1.35+5*sat(h))
    f.wash(unit((138,161,181)),gauss(s)*gauss(h/.18)*smooth(-.01,.024,h)*.68*smooth(.55,.09,t))
    v=noise(x*1.8,y+85*t,12)
    core=(x-bend-2*h*v)/(1.19+23*sat(h)**1.6)
    n=noise(x*3,y+126*t,11)
    flow=gauss(core+.48*n)+.68*gauss((core-1)*2-.28*v)
    a=window(-.006-.08*u,.8+.18*t,.18,h)*smooth(1,.11,t)
    a*=smooth(.26*t-.08,.62*t+.01,h)
    f.wash(palette((61,78,93),(226,239,247),.61+.27*v),flow*a*(.36+.141*n))
    for j in range(3):
        q=t+.12*j
        f.puff(4,109+q*32+sin(7*q)*13,199-126*q,43+46*q,88+49*t,
            .59*smooth(1,.3,t),angle=.28*sin(q*8),phase=4*q,warp=.014,seed=j+3,
            erosion=q*.7,flip=j%2)

def clouds(f,i):
    rng=random.Random(37+i)
    k=i%3+6
    y=rng.uniform(122,135)
    slope=rng.uniform(-.09,.035)
    h=rng.uniform(46,76)
    w=rng.uniform(183,235)
    for j in range(2+i%2):
        x=rng.uniform(72,187)
        f.puff(6+(j+i+1)%3,x,y+rng.uniform(-13,14),rng.uniform(86,139),
               h*rng.uniform(.41,.78),rng.uniform(.32,.57),warp=.038,seed=8*j+i,
               slope=slope,flip=rng.random()<.22,shade=.96)
    # Different wind, breaks in the lower deck, and sunset angle for each still.
    if i>=6:
        f.puff(6,120+26*cos(4*i),y-9,w*.76,h*.73,.53,warp=.039,
               seed=22+i,slope=slope*1.3,flip=i%2,shade=.91)
    f.puff(k,128,y,w,h*(.71 if i in [4,7,9] else 1),.92,
           warp=.021+.014*(i//4),seed=i+2,slope=slope,flip=i//3%2)
    v=gauss((f.x-rng.uniform(66,172))/82)
    f.im[...,:3]*=lerp(unit((194,213,243)),unit((255,246,231)),v[...,None])
    if i in [2,3,8,10]:
        f.im*=.84+.16*noise(f.x*.67,1.9*f.y,22+i)[...,None].clip(-2,1)

@lru_cache(None)
def specimen(i):
    boxes=[(57,26,367,466),(464,31,790,469),(871,25,1210,468),
           (3,515,411,825),(415,580,835,742),(843,557,1250,798),
           (4,912,416,1169),(420,912,832,1169),(836,931,1254,1161)]
    src=Image.open(ROOT/'art/specimens.png').crop(boxes[i])
    w,h=src.size
    tex=np.asarray(src.resize((148,round(h*148/w)),Image.Resampling.LANCZOS),F)/255
    a=smooth(.085,.94,tex[...,3])
    c=tex[...,:3]
    # A very thin warm edge catches the low sun on otherwise shaded subjects.
    rim=sat(a-np.roll(np.roll(a,3,1),2,0))
    if i==8:
        c=lerp(c*.65+unit((19,17,19)),unit((245,202,149)),rim[...,None]*.88)
    elif i>2:
        c=lerp(c*.98,unit((255,214,150)),rim[...,None]*.54)
    else:
        c=lerp(c,unit((109,74,42)),(sat(a-np.roll(a,-3,0))*.78)[...,None])
    return np.dstack([c*a[...,None],a]).astype(F),h/w

def rotate(x,y,a):
    return x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)

@lru_cache(None)
def topology(w,h):
    v,u=np.mgrid[-.5:.5:complex(h+1),-.5:.5:complex(w+1)].astype(F)
    ids=np.arange((w+1)*(h+1)).reshape(h+1,w+1)
    first=ids[:-1,:-1].reshape(-1,1)
    tris=(first+[0,1,w+1,1,w+2,w+1]).reshape(-1,3)
    return u,v,tris

def surface(f,i,cx,cy,size,tilt,roll,heading,flex,phase,alpha=1,light=1):
    """Two-sided cloth, leaf and articulated wing meshes, textured after projection.
    Rasterize the triangles in a local depth buffer at subpixel resolution."""
    if hasattr(f,'markers'):
        f.markers.append([round(float(v),4) for v in (cx,cy,heading)])
        return
    if alpha<.003:return
    tex,aspect=specimen(i)
    u,v,tris=topology(16,12)
    x=u
    y=v*aspect
    if i<=2:
        wave=np.sin(5.8*v+2.6*u+phase)
        curl=sat((u+v-.49)*2)
        z=flex*(.14*wave+.39*u*v+.15*curl**2+.024*np.sin(u*10-v*3.5+phase))
        x=x*(1-.09*flex**2*wave**2)-.11*curl**2
        y=y*(1-.17*flex**2)+.025*np.cos(7*u+phase)
    elif i<6:
        z=.59*abs(y)+.23*x**2+.04*np.sin(6*x-phase)+.5*x*y
        y=y*.86
    else:
        # Hinged shoulders, swept outer primaries, fixed central body and tail.
        outer=np.maximum(0,abs(u)-.073)
        tip=np.maximum(0,outer-.26)
        x=u+np.sign(u)*(outer*(cos(flex)-1)+.07*tip*sin(phase))
        y=y+(.14*sin(phase)-.05)*outer+.035*np.sin(phase)*sat(v*2)
        z=outer*sin(flex)-.31*tip*cos(phase)+.15*outer*v
    y,z=rotate(y,z,tilt)
    x,z=rotate(x,z,roll)
    x,y=rotate(x,y,heading)
    dx=np.stack([np.gradient(e,axis=1) for e in (x,y,z)],axis=-1)
    dy=np.stack([np.gradient(e,axis=0) for e in (x,y,z)],axis=-1)
    normal=np.cross(dx,dy)
    normal/=np.maximum(1e-7,np.linalg.norm(normal,axis=2,keepdims=True))
    normal*=np.sign(normal[...,2:])
    incidence=normal@np.array([-.62,-.58,.53],F)
    illum=light*(.64+.57*sat((incidence+.38)*.76))
    if i>=6:illum=.65*light+.35*illum
    proj=size*f.s/(1-z*.12)
    X=(x*proj+cx*f.s-.5).ravel()
    Y=(y*proj+cy*f.s-.5).ravel()
    A=tris[np.argsort(z.ravel()[tris].mean(axis=1))]
    xa,xb,xc=X[A].T
    ya,yb,yc=Y[A].T
    a=xb-xa
    b=xc-xa
    c=yb-ya
    d=yc-ya
    det=a*d-b*c
    det=np.where(abs(det)<1.e-6,1.e-6,det)
    xl=np.ceil(X[A].min(axis=1)).astype('i')
    xr=np.floor(X[A].max(axis=1)).astype('i')
    yt=np.ceil(Y[A].min(axis=1)).astype('i')
    yb=np.floor(Y[A].max(axis=1)).astype('i')
    dy,dx=np.ogrid[:1+max(yb-yt),:1+max(xr-xl)]
    I=xl[:,None,None]+dx
    J=yt[:,None,None]+dy
    xx=I-xa[:,None,None]
    yy=J-ya[:,None,None]
    k=(d/det)[:,None,None]*xx-(b/det)[:,None,None]*yy
    l=(a/det)[:,None,None]*yy-(c/det)[:,None,None]*xx
    it,jr,ic=np.nonzero((k>=-1.e-5)&(l>=-1.e-5)&(k+l<=1.00001)&
                        (I>=0)&(I<f.n)&(J>=0)&(J<f.n))
    ii=xl[it]+ic
    jj=yt[it]+jr
    kk=k[it,jr,ic].astype(F)
    ll=l[it,jr,ic].astype(F)
    def interp(value):
        p0,p1,p2=value.ravel()[A[it]].T
        return p0+kk*(p1-p0)+ll*(p2-p0)
    rgba=bilinear(tex,(interp(u)+.5)*(tex.shape[1]-1),(interp(v)+.5)*(tex.shape[0]-1))
    valid=rgba[:,3]>.005
    rgba[:,:3]*=interp(illum)[:,None]
    rgba=rgba[valid]*alpha
    ii,jj=ii[valid],jj[valid]
    f.im[jj,ii]=rgba+f.im[jj,ii]*(1-rgba[:,3:])

def papers(f,t):
    a=TAU*t
    for i,(ox,oy,s,lag) in enumerate(((61,117,46,1.1),(191,107,40,4.32),(127,158,46,2.82))):
        p=a+lag
        lift=.5+.5*sin(p)
        cx=ox+sin(a-.6)*14+sin(p-.63)*7+5*cos(2*p)
        cy=oy+41*cos(p)+8*sin(2*p-.6)
        angle=.33*sin(p*2)+.71*cos(p)+i*.7-.52
        tilt=.48+.61*sin(p+.56)+.21*cos(2*p)
        roll=.48*cos(p*2+1)-.35*sin(p)
        w=s*(1+.1*sin(p))
        f.mist(cx+6,215+4*i,w*(.74+lift*.16),3.7+3*lift,
               (45,35,28),.19*smooth(74,190,cy))
        surface(f,i,cx,cy,w,tilt,roll,angle,.98+.19*sin(p),p+i*.93,
                light=.98+.04*cos(p))

def leaves(f,t):
    for i,(lag,sz,height,base,turns) in enumerate([
             (.117,32,21,174,2),(.28,38,32,186,1),(.47,26,44,166,2),
             (.638,36,28,186,2),(.781,32,37,155,1),(.92,26,24,185,2)]):
        p=(t+lag)%1
        a=p*TAU
        cx=20+216*p
        q=a+lag*8.1
        hop=abs(sin(q))**1.35
        cy=base-height*hop-8*sin(q*.5)**2
        alpha=window(0,1,.186,p)
        f.mist(cx+hop*5,base+11,sz*.37+hop*5,1.36+hop*1.52,(38,28,23),
               alpha*(.37-.19*hop))
        surface(f,3+i%3,cx,cy,sz,.65*sin(q*2+.22),.5*cos(2*q),
                q*turns+sin(q*2)*.22,0,q,alpha,1.12)

def moths(f,t):
    for i in range(2):
        p=t*TAU+3.47*i
        cx=128+cos(p)*(49+10*i)+sin(2*p+.5)*12
        cy=120+sin(p)*(32+6*i)+sin(2*p+1.8)*14+6*cos(3*p)
        span=(37-5*i)*(1+.09*cos(p+.2))
        heading=p+pi+.32*cos(2*p)+.18*sin(p)
        beat=3*p+.27*sin(p*2)
        surface(f,6+i,cx,cy,span,.2+.32*sin(p),.36*cos(p+.7),
               heading,.35+.69*sin(beat),beat,light=1.12-.14*sin(p))

def birds(f,t):
    for i,(phase,w,rx,ry) in enumerate(((0,42,71,46),(2.17,33,66,58),(4.07,38,78,55))):
        p=t*TAU+phase
        x=126+cos(p)*rx+sin(p*2)*7
        y=121+sin(p)*ry+sin(2*p+i)*9
        heading=math.atan2(ry*cos(p)+18*cos(2*p+i),-rx*sin(p)+14*cos(2*p))+pi*.5
        beat=2*p+i
        glide=.13+.39*sin(beat)*(.6+.4*cos(p-.8))
        surface(f,8,x,y,w*(.94+.085*sin(p)),.17+.35*cos(p),.42+.23*sin(p+.5),
                heading,glide,beat,light=.96+.1*cos(p))

PAINT={'dust-beam':beam,'sand-drift':sand,'dust-devil':devil,'heat':heat,'steam-jet':jet,
       'steam-soft':soft,'drip':drip,'water-ring':ring,'papers':papers,'leaves':leaves,
       'tube-moths':moths,'cable-sparks':sparks,'step-dust':lambda f,t:impact(f,t,0),
       'land-dust':lambda f,t:impact(f,t,1),'slide-dust':lambda f,t:impact(f,t,2),
       'case-smoke':smoke,'birds':birds,'cloud':clouds}

def frame(key,i):
    data=SHEETS[key]
    n=data['width']
    film=Film(768 if key in ('papers','leaves','tube-moths','birds','drip','water-ring') else
              256 if key in ('heat','cloud','dust-devil','case-smoke') else 512)
    t=i/data['frames']
    if key=='drip': t=i/9
    if key.endswith('-dust'): t=lerp(.097,.90,i/(data['frames']-1))
    if key=='cloud': t=i
    PAINT[key](film,t)
    return Image.fromarray(film.finish(n))

def build(key):
    data=SHEETS[key]
    n=data['width']
    sheet=Image.new('RGBA',(4*n,data['rows']*n))
    for i in range(data['frames']):
        sheet.paste(frame(key,i),(n*(i%4),n*(i//4)))
    sheet.save(OUT/data['file'],compress_level=6)
    print(key,flush=True)

@lru_cache(None)
def backdrop(index):
    name,box=[('gate',(1,199,323,521)),('yard',(462,275,565,378)),
              ('gate',(1170,421,1385,636)),('gate',(412,1,747,128))][index]
    src=Image.open(ROOT/'refs'/('concept-'+name+'.jpg')).crop(box)
    src=src.resize((512,512),Image.Resampling.LANCZOS)
    a=np.asarray(src,F)
    y,x=np.indices((512,512),dtype=F)/512
    if index==0:
        val=a@np.array([.32,.52,.16],F)
        a=(val[...,None]-104)*.5+np.array([199,193,179])+((x-y)*12)[...,None]
    if index==1:
        a=(a-np.mean(a,(0,1)))*.97+np.array([129,66,48])
        a+=noise(x*692,y*721)[...,None]*3.3
    if index==2:
        a=a*.49+np.array([2,9,13])
    if index==3:
        a=(a-np.mean(a,(0,1)))*.7 + np.array([126,148,183])
        a+=(y*28)[...,None]
    vig=sat(((x-.5)**2+(y-.5)**2)*1.8)
    a=a*(1-.18*vig[...,None])
    a+=np.random.default_rng(90).standard_normal(x.shape)[...,None]*[3,3,1.1,1][index]
    return Image.fromarray(u8(a/255)).filter(ImageFilter.GaussianBlur([1.15,1.0,1.12,.8][index]))

def open_sheet(key):
    info=SHEETS[key]
    n=info['width']
    sheet=Image.open(OUT/info['file'])
    assert sheet.size==(n*4,n*info['rows']) and sheet.mode=='RGBA'
    arr=np.asarray(sheet).reshape(info['rows'],n,4,n,4).transpose(0,2,1,3,4).reshape(-1,n,n,4)
    assert not np.any(arr[info['frames']:,:, :,3])
    data=arr[:info['frames']]
    for im in data:
        a=im[...,3]
        assert a.any() and not any(a[s].any() for s in
            [np.s_[:6],np.s_[-6:],np.s_[:,:6],np.s_[:,-6:]]),key
        assert np.all(im[...,:3].max(axis=-1)[a==0]>0),key
    return [Image.fromarray(v) for v in data]

def composite(tile,index,n):
    im=backdrop(index).resize((n,n),Image.Resampling.LANCZOS)
    tile=tile.resize((n,n),Image.Resampling.LANCZOS)
    im.paste(tile,(0,0),tile)
    return im

def proof(tag):
    directory=ROOT/'review'
    directory.mkdir(exist_ok=True)
    for j in range(3):
        n=210
        sheet=Image.new('RGB',(7*(n+3),6*(n+3)),(12,14,14))
        for k,name in enumerate(list(SHEETS)[j*6:j*6+6]):
            frames=open_sheet(name)
            count=len(frames)
            ids=[0,1,count//4,count//2,count*2//3,count-2,count-1]
            for m,idx in enumerate(ids):
                sheet.paste(composite(frames[idx],[2,0,1,2,0,1,2][m],n),
                            (m*(n+3),k*(n+3)))
        sheet.save(directory/(tag+'-'+str(j)+'.jpg'),quality=95,subsampling=0)

@lru_cache(None)
def font(size,kind='mono'):
    names={'mono':('Menlo',0),'title':('HelveticaNeue',4),'name':('HelveticaNeue',1)}
    name,index=names[kind]
    try:
        return ImageFont.truetype('/System/Library/Fonts/'+name+'.ttc',size,index=index)
    except OSError:
        return ImageFont.load_default(size=size)

def contact():
    n=242
    band=n*4+12
    border=42
    total=2*band+3*border
    height=164+9*(n+68)+24
    ink,muted,paper,amber='#111516','#a0aaa8','#e3e5de','#e8ad64'
    canvas=Image.new('RGB',(total,height),ink)
    draw=ImageDraw.Draw(canvas)
    def label(x,y,s,size,kind='mono',fill=paper,anchor='lm'):
        draw.text((x,y),s,font=font(size,kind),fill=fill,anchor=anchor)
    def rule(x,y,w,c='#36403f'):
        draw.line((x,y,x+w,y),fill=c,width=2)
    rule(border,27,total-2*border,amber)
    label(border,90,'CANYON STATION',64,'title')
    label(border+501,92,'Ambient effects',37,'name',muted)
    label(total-border,72,'MOTION STUDY    /    18 SHEETS    /    244 FRAMES',23,fill=amber,anchor='rm')
    label(total-border,111,'LEFT TO RIGHT    /    FOUR SAMPLES PER STRIP',18,fill=muted,anchor='rm')
    choices=[2,2,2,2,1,2,2,2,2,0,1,2,2,1,2,2,3,3]
    picks={'drip':[0,4,5,7],'water-ring':[1,3,5,8],'cable-sparks':[1,3,6,9],
           'step-dust':[0,1,3,5],'land-dust':[0,1,3,6],'slide-dust':[0,2,4,6],
           'case-smoke':[0,2,4,6],'cloud':[0,2,6,10]}
    for j,(key,d) in enumerate(SHEETS.items()):
        frames=open_sheet(key)
        x=border+(j//9)*(band+border)
        y=155+(j%9)*(n+68)
        rule(x,y,band)
        label(x,y+29,f'{j+1:02d}',19,fill=amber)
        label(x+48,y+29,key,27,'name')
        mode='STILLS' if key=='cloud' else ('LOOP' if d['loop'] else 'ONCE')
        if key=='heat':mode='RG MAP  /  LOOP'
        info=f"{mode}    {d['frames']:02d} FR    {d['seconds']:.1f} S    {d['width']} PX"
        label(x+band,y+29,info,18,fill=muted,anchor='rm')
        for k,i in enumerate(picks.get(key,[0,4,8,12])):
            im=composite(frames[i],choices[j],n)
            canvas.paste(im,(x+k*(n+4),y+53))
    canvas.save(OUT/'sheet.jpg',quality=95,subsampling=0,optimize=True)

def dataurl(im,kind='jpeg'):
    stream=io.BytesIO()
    im.save(stream,kind,quality=94)
    return 'data:image/'+kind+';base64,'+base64.b64encode(stream.getvalue()).decode()

class Trace:
    """Registration points for the optional preview frame blending."""
    def __init__(self):
        self.markers=[]
    def mist(self,*args):
        pass

def preview():
    tracks={}
    for effect in ('birds','papers','leaves','tube-moths'):
        tracks[effect]=[]
        for j in range(16):
            path=Trace()
            PAINT[effect](path,j/16)
            tracks[effect].append(path.markers)
    # Inline only what the canvas must read back. This works from file:// without
    # special browser permissions, a local server or cross-origin requests.
    maps=np.asarray(Image.open(OUT/'heat.png'),F)
    rg=(maps[...,:2]-128)*maps[...,3:]/255
    pack=Image.fromarray(np.uint8(np.dstack((np.rint(128+rg*5),np.zeros(rg.shape[:2])))))
    page=(ROOT/'art/preview.in.html').read_text()
    for token,data in [('DATA',SHEETS),('TRACKS',tracks),('BACKS',[dataurl(backdrop(i)) for i in range(4)]),
                       ('HEAT',dataurl(pack,'png'))]:
        page=page.replace('__'+token+'__',json.dumps(data,separators=(',',':')))
    (OUT/'preview.html').write_text(page)

def verify_loops():
    for key,d in SHEETS.items():
        if not d['loop']:continue
        tiles=open_sheet(key)
        seq=np.stack([np.asarray(im.convert('RGBa'),F) for im in tiles])
        dframe=np.abs(seq-np.roll(seq,1,axis=0)).mean((1,2,3))
        last=np.asarray(frame(key,d['frames']).convert('RGBa'),F)
        error=np.mean(abs(last-seq[0]))
        assert error<.01 and .55<dframe[0]/dframe.mean()<1.55,(key,error)
        print('%-14s  wrap / mean change  %.2f   endpoint MAE  %.5f'%(key,dframe[0]/dframe.mean(),error))

if __name__=='__main__':
    import argparse
    opts=argparse.ArgumentParser(description=__doc__)
    opts.add_argument('effects',nargs='*')
    opts.add_argument('--proof',action='store_true',help='save all-background review sheets in review/')
    opts.add_argument('--index',action='store_true',help='refresh preview and contact sheet using existing sprites')
    args=opts.parse_args()
    for name in args.effects:
        if name not in SHEETS: opts.error('unknown effect '+name)
    if not args.index:
        for name in args.effects or SHEETS:
            build(name)
    (OUT/'effects.json').write_text(json.dumps(SHEETS,indent=2)+'\n')
    contact()
    if args.proof:proof('proof')
    verify_loops()
    preview()
    (OUT/'notes.md').write_text((ROOT/'art/notes.md').read_text())
