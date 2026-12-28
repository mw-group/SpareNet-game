"""Run python3 make.py to rebuild the atlas set, proofs and offline previews.
Only local source artwork, NumPy, Pillow and ffmpeg are used.
"""
from pathlib import Path
from math import sin, cos, pi, sqrt, exp, atan2, hypot, ceil
from functools import lru_cache
import os, json, subprocess, base64, io
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

os.chdir(Path(__file__).resolve().parent)
OUT = Path('out')
PROOF = Path('review')
for d in [OUT,PROOF]: d.mkdir(exist_ok=True)
# Number of frames, seconds, height, contact, metres, plane
SPEC = {
 'ruler-line':   (12,.9, 256,(.035,.5),6.9,'ground'),
 'ruler-strike': (12,.8, 256,(.035,.75),6.9,'camera'),
 'ruler-sweep':  (10,.45,256,(.5,.25),7.6,'camera'),
 'ruler-thrust': (8,.35, 256,(.05,.5),5.2,'camera'),
 'shoulder-rush':(12,.8, 256,(.83,.785),5.7,'camera'),
 'mountain-sway':(12,.8, 256,(.5,.25),6.6,'camera'),
 'knee-drop':    (12,.9, 512,(.5,.57),5.4,'camera'),
 'palm-press':   (10,.6, 512,(.5,.585),2.55,'ground'),
 'quake-ring':   (14,.9, 512,(.5,.5),10.8,'ground')
}
DATA = {k:dict(file=k+'.png',columns=4,rows=ceil(n/4),frames=n,width=512,height=h,
               seconds=s,loop=False,anchor=a,size=m,faces=f,blend='normal')
        for k,(n,s,h,a,m,f) in SPEC.items()}
def rng(seed): return np.random.default_rng(seed)
def sat(x): return np.clip(x,0,1)
def step(a,b,x):
    t=sat((x-a)/(b-a))
    return t*t*(3-2*t)
def smooth(a,b,t):
    u=min(1,max(0,(t-a)/(b-a)))
    return u*u*(3-2*u)
def gauss(x): return np.exp(-(x*x))
def noise(w,h,s,seed,stretch=1):
    a=rng(seed).normal(0,1,(max(1,ceil(h/s)),max(1,ceil(w/(s*stretch))))).astype('f')
    return np.asarray(Image.fromarray(a).resize((w,h),Image.Resampling.BICUBIC))
def fbm(w,h,k,scale=1,stretch=1):
    return sum(v*noise(w,h,s*scale,k+i,stretch) for i,(s,v) in enumerate(((19,.63),(8,.54),(3,.39),(1.3,.31))))
def sample(a,u,v):
    # Bilinear filtering. Coordinates are in the moving paint, never redrawn per frame.
    h,w=a.shape[:2]
    x=sat(u)*(w-1); y=sat(v)*(h-1)
    ix=np.minimum(x.astype(np.int32),w-2); iy=np.minimum(y.astype(np.int32),h-2)
    dx=x-ix.astype('f'); dy=y-iy.astype('f')
    if a.ndim==3: dx=dx[...,None];dy=dy[...,None]
    lo=a[iy,ix]*(1-dx)+a[iy,ix+1]*dx
    hi=a[iy+1,ix]*(1-dx)+a[iy+1,ix+1]*dx
    return lo+(hi-lo)*dy

brush=Image.open('source/ink.png').convert('L')
def cut(box,poly=None):
    im=brush.crop(box)
    a=(255-np.asarray(im,dtype='f'))/255
    if poly:
        m=Image.new('L',im.size)
        ImageDraw.Draw(m).polygon([(x-box[0],y-box[1]) for x,y in poly],255)
        a*=np.asarray(m.filter(ImageFilter.GaussianBlur(2)))/255.
    a=sat((a-.028)*1.09)
    a[[0,-1]]=0;a[:,[0,-1]]=0
    return a
DRY=cut((5,32,1250,194))
WET=cut((5,225,1250,426))
BANK=cut((3,592,431,794),[(4,594),(367,595),(428,754),(427,792),(3,794)])
CURL=cut((380,453,847,800),[(381,455),(804,455),(829,653),(846,683),(846,798),(464,799),(449,676),(380,638)])
SPRAY=cut((816,463,1253,805),[(818,464),(1253,464),(1253,805),(850,804),(850,652),(817,579)])
SPLASH=cut((7,840,411,1243),[(7,842),(410,842),(411,1020),(362,1196),(291,1243),(7,1243)])
CLOUD=cut((391,840,807,1234),[(449,841),(803,841),(805,1233),(392,1233),(392,1090),(432,1056)])
STONE=cut((809,904,1246,1208))
ATLAS=[BANK,CURL,SPRAY,SPLASH,CLOUD,STONE,DRY,WET]
TEX=[]
for j,a in enumerate(ATLAS):
    h,w=a.shape
    grain=fbm(w,h,j*7+855,2.5)
    TEX.append(np.stack([a,grain],-1))
# Low-pass the ink before a sprite turns or narrows to a few pixels.
@lru_cache(None)
def detail(j,level):
    src=TEX[j]
    if not level:return src
    h,w=src.shape[:2]
    size=(max(4,w>>level),max(4,h>>level))
    planes=[]
    for k in range(2):
        img=Image.fromarray(src[...,k]).resize(size,Image.Resampling.LANCZOS)
        planes.append(np.asarray(img))
    tex=np.stack(planes,axis=2)
    tex[[0,-1],:,0]=0;tex[:,[0,-1],0]=0
    return tex
Y,X=np.indices((512,512),dtype='f')+.5
N=fbm(512,512,15,.86)
F=fbm(512,512,64,.29)
G=noise(512,512,1,58)
HAIR=fbm(512,256,565,.23,16)
class Paint:
    """Work in premultiplied ink density, export unassociated warm greys."""
    def __init__(self,h):
        self.h=h
        self.p=np.zeros((h,512),np.float32);self.a=self.p.copy()
    def lay(self,a,c,sl=None):
        if sl is None: sl=np.s_[:,:]
        a=sat(a)
        self.p[sl]*=1-a
        self.p[sl]+=a*c
        self.a[sl]*=1-a
        self.a[sl]+=a
    def area(self,x,y,rx,ry):
        l=max(0,int(x-rx-1));r=min(512,int(x+rx+2))
        t=max(0,int(y-ry-1));b=min(self.h,int(y+ry+2))
        if l>=r or t>=b:return None,None,None
        sl=np.s_[t:b,l:r]
        return sl,X[sl]-x,Y[sl]-y
    def stamp(self,j,x,y,w,h,opacity=1,angle=0,pivot=(.5,.5),eat=0,tone=0,bend=0,drag=0):
        if opacity<.004 or abs(w)<.4 or abs(h)<.4:return
        a,b=cos(angle),sin(angle)
        mx=w*(.5-pivot[0]);my=h*(.5-pivot[1])
        cx=x+a*mx-b*my;cy=y+b*mx+a*my
        sl,dx,dy=self.area(cx,cy,abs(w*a)*.54+abs(h*b)*.54+abs(w*drag),abs(w*b)*.54+abs(h*a)*.54+abs(w*drag))
        if sl is None:return
        u=(a*dx+b*dy)/w+.5; v=(a*dy-b*dx)/h+.5
        if drag:u+=drag*(v-pivot[1])
        if bend:
            u+=bend*.017*N[sl]
            v+=bend*.021*F[sl]
        level=[1,1,1,1,1,2 if abs(w)>41 else 3,1,1][j]
        tex=sample(detail(j,level),u,v)
        p=tex[...,0];d=tex[...,1]
        if j==5:
            alpha=step(.012,.152,p)
            c=sat(.90-p*1.07+.025*G[sl]+tone)
        elif j in (3,6):
            alpha=sat(1.34*p)
            c=sat(.35-.335*p+tone+.024*G[sl])
        else:
            # Tea-coloured pale edge of dilute ink against the denser carbon core.
            alpha=step(.011,.24,p)*.74+sat(p)*.26
            c=sat(1.04-1.55*p+tone+.04*G[sl])
        if eat>0:alpha*=step(eat-1.22,eat+.07,.73+.26*d+.45*p+.115*F[sl])
        self.lay(alpha*opacity,c,sl)
    def thin(self,mask):
        self.a*=mask
        self.p*=mask
    def ellipse(self,x,y,w,h,a,c,angle=0):
        if a<.002:return
        sn,cs=sin(angle),cos(angle)
        sl,dx,dy=self.area(x,y,abs(cs*w)+abs(sn*h),abs(sn*w)+abs(cs*h))
        if sl is None:return
        q=((cs*dx+sn*dy)/w)**2+((cs*dy-sn*dx)/h)**2
        self.lay(sat((1-q)*min(w,h)*.55+.47)*a,c,sl)
    def finish(self):
        # A gently feathered safety strip keeps scattered grit away from adjacent cells.
        y,x=Y[:self.h],X[:self.h]
        edge=np.minimum(np.minimum(x,512-x),np.minimum(y,self.h-y))
        v=sat(self.p/np.maximum(self.a,1e-6))
        alpha=np.rint(self.a*step(7,16,edge)*255).astype('uint8')
        gray=np.rint(v*255).astype('uint8')
        gray=bleed(gray,alpha>0)
        lut=np.arange(256)/255
        rgb=np.rint(np.stack((14+226*lut,14+220*lut,13+206*lut),-1)).astype('uint8')
        return Image.fromarray(np.dstack((rgb[gray],alpha)))

def bleed(g,mask):
    # Extend genuine edge colour into *all* transparent texels, per cell. Refine
    # the nearest donor around the silhouette, including diagonally adjacent texels.
    if not mask.any():return np.full_like(g,38)
    h,w=g.shape
    x=np.arange(w,dtype=np.int32);y=np.arange(h,dtype=np.int32)[:,None]
    lo=np.maximum.accumulate(np.where(mask,x,-2048),axis=1)
    hi=np.minimum.accumulate(np.where(mask,x,2048)[:,::-1],axis=1)[:,::-1]
    ix=np.where(x-lo<=hi-x,lo,hi)
    rows=mask.any(1)
    top=np.maximum.accumulate(np.where(rows,np.arange(h),-2048))
    bot=np.minimum.accumulate(np.where(rows,np.arange(h),2048)[::-1])[::-1]
    closest=np.where(np.arange(h)-top<=bot-np.arange(h),top,bot)
    dx=(x-ix)**2
    best=dx[closest]+(y-closest[:,None])**2
    out=g[closest[:,None],ix[closest]]
    for r in (128,64,32,16,8,7,6,5,4,3,2,1):
        for s in [r,-r]:
            to=slice(s,None) if s>0 else slice(None,s)
            fr=slice(None,-s) if s>0 else slice(-s,None)
            val=dx[fr]+s*s
            pick=val<best[to]
            iy,xx=np.nonzero(pick)
            out[to][iy,xx]=g[fr][iy,ix[fr][iy,xx]]
            np.minimum(best[to],val,out=best[to])
    return out

class Grit:
    """Supersampled torn facets, droplets and flattened bristle hairs."""
    def __init__(self,B):
        self.B=B
        self.im=Image.new('LA',(1024,B.h*2))
        self.d=ImageDraw.Draw(self.im)
    def poly(self,verts,c,a):
        if a<.007:return
        self.d.polygon([(round(x*2-.5),round(y*2-.5)) for x,y in verts],(round(255*min(1,max(0,c))),round(255*min(1,a))))
    def chip(self,x,y,r,thin,theta,c,a,mode=0):
        if a<.007 or r<.16:return
        u,v=r*cos(theta),r*sin(theta)
        if mode==0:shape=[(-1,-.16),(-.27,-.88),(.55,-.83),(.93,-.25),(.56,.8),(-.39,.57)]
        elif mode==1:shape=[(-1,0),(.4,-.97),(.96,-.35),(.76,.82),(-.2,.6)]
        else:shape=[(-1,-.55),(.87,-1),(1,.62),(-.76,.7)]
        self.poly([(x+u*i-v*k*thin,y+v*i+u*k*thin) for i,k in shape],c,a)
    def flush(self):
        a=np.asarray(self.im.resize((512,self.B.h),Image.Resampling.LANCZOS)).astype('f')/255
        self.B.lay(a[:,:,1],a[:,:,0])
def dissolve(t,delay=0,end=1.07):return 1-smooth(delay,end,t)
def pool(B,x,y,w,h,t,opacity):
    B.stamp(6,x,y,w,h,opacity*.83,eat=t*1.35)
    B.stamp(7,x,y+3,w*1.03,h*1.6,opacity*.7,eat=t*1.5)
def line(B,t):
    x,y=X[:256],Y[:256]-128
    end=76+418*(1-(1-t)**1.13)
    lag=end-x
    start=step(16,21,x+F[:256]*.9)
    head=gauss((lag-5)/22)
    span=start*step(-1,1,lag+.8*N[:256])
    h=HAIR
    # Flood of fresh ink dries back to a scratched hairline.
    l=abs(y)+.31*F[:256]+.38*h
    B.lay(span*step(10+head*13,1,l)*(.36+.11*h),.86)
    B.lay(span*step(3.65,1.85,abs(y+5.1+.22*h))*(.85+.21*h),.94)
    bristle=sample(DRY,(x-11)/487,(y+7)/14)
    B.lay(span*bristle*(.72+.24*h),.05)
    B.lay(span*step(5.3,1.2,l-h*.82-6.5*head),.019+.055*sat(h))
    B.lay(span*step(1.8,.4,abs(y-.1)),.006)
    B.stamp(3,end-5,127,40,27,.93,angle=.14)
    B.stamp(6,end-1,127,53,12,.98,pivot=(.99,.5))
    P=Grit(B);u=rng(35).uniform
    for k in range(132):
        px=u(18,488);dy=u(-1,1);d=(6+u(0,21)**1.05)*dy
        life=max(0,end-px)
        q=1-exp(-life/17)
        size=u(.46,2.35)*(1-.46*q)
        P.chip(px+q*3,128+d*(.4+.6*q),size*u(1,2.5),u(.32,.91),dy*u(.05,.7),u(0,.23),smooth(-4,7,end-px)*u(.31,.95))
    P.flush()
def strike(B,t):
    u=rng(620).uniform
    lift=1-(1-t)**2.8
    power=dissolve(t,.06,1.05)
    pool(B,256,192,483,13-6*t,t,power)
    for k in range(12):
        x=40+k*38+u(-12,12)
        s=u(.63,1.12);dir=1 if k%3 else -1
        B.stamp(2,x,192-19*t,dir*u(47,92)*(1+.4*t),s*(46+54*lift),power*u(.31,.58),
                dir*u(.28,.63),(.88,.92),eat=1.8*t,bend=t*.7)
    B.stamp(7,257,176-12*lift,484,43+23*lift,.67*power,eat=t*1.77,bend=.5,drag=.045)
    B.stamp(7,260,172-14*lift,-472,55+19*lift,.61*power,eat=t*1.67,bend=.44,drag=.052)
    # Connected wall with a common contact plane, isolated curling pockets above it.
    for k in range(9):
        x=46+k*53+u(-8,6)
        w=u(97,151)
        B.stamp(0,x+9*t,195-4*lift-31*t*t,(-1 if k%2 else 1)*w*(.76+.4*lift),
                u(.74,1.12)*(52+44*lift),u(.75,.99)*power,0,(.5,.91),eat=1.72*t,bend=t*.8,drag=.13*t)
    B.thin(sat(.88+.1*N[:256]+.08*F[:256])*(1-.29*lift))
    x,y=X[:256],192-Y[:256]
    m=step(16,21,x)*step(497,492,x)*power
    B.lay(m*step(-1,1,y)*step(27,1,y-4*N[:256]-3*F[:256]-t*5)*sat(.65+.34*F[:256]),.08)
    B.lay(m*step(3,.6,abs(y-4+.38*HAIR))*(.99-.77*t),.96)
    B.lay(m*step(2.9,1,abs(y-.1))*(1-.6*t),.012)
    P=Grit(B)
    for k in range(320):
        x0=u(19,491);tm=t+.081
        dur=u(.38,1.13);phase=tm/dur
        h=u(12,115)*(1.02-.58*dur)
        dx=u(-32,46)
        size=u(.48,1.91)
        ang=u(-.46,.46)-pi/2
        length=1+u(0,3.2)*(1-smooth(0,.52,t))
        c=u(.01,.25) if k%4 else u(.7,.97)
        P.chip(x0+dx*tm,190-4*h*phase*(1-phase),size*length,.67/length,ang+u(-3,3)*t,c,
               u(.5,1)*dissolve(phase,.48,1.02),1)
    P.flush()

def arcxy(q,r,heavy=False):
    theta=(q-.5)*(2.69 if heavy else 2.79)
    return (254+(234+r)*sin(theta),
            (33 if heavy else 51)+(128 if heavy else 134)*cos(theta)*(1+r/234)+(-14 if heavy else -7)*sin(theta))
def arcfield(heavy=False):
    dx=(X[:256]-254)/234
    dy=(Y[:256]-(33 if heavy else 51)+dx*(14 if heavy else 7))/(128 if heavy else 134)
    return np.arctan2(dx,dy)/(2.69 if heavy else 2.79)+.5, (np.hypot(dx,dy)-1)*234
def sweep(B,t):
    q,r=arcfield()
    head=1-.56*max(0,1-t/.51)**2.12
    tail=-.03+.943*t**1.64
    z=(q-tail)/(head-tail+.001)
    mask=step(tail-.032,tail+.09,q+.009*F[:256])*step(head+.002,head-.006,q)*dissolve(t,.37,1.12)
    v=r+F[:256]*.62
    # A razor-thin paper lip and a black, slightly split reverse edge.
    w=6+28*sat(z)**.71
    br=sample(DRY,.3+.68*z,1+v/w)
    wash=sample(WET,.2+.78*z,1+v/(w*1.8))
    B.lay(mask*wash*.88,.28)
    B.lay(mask*br*1.14,.016+.14*(1-br))
    B.lay(mask*step(2.45,.8,abs(v+w*.37+N[:256]))*br*.9,.94)
    B.lay(mask*step(6.0,2.9,abs(r+1.9+.2*F[:256])),.015)
    B.lay(mask*step(2.8,.7,abs(r+2+.19*F[:256])),.99)
    B.lay(mask*step(2.3,.31,abs(r-4.5+.44*F[:256]))*sat(.59+.48*N[:256]),.015)
    P=Grit(B);u=rng(804).uniform
    for k in range(45):
        i=.013+.022*k
        age=max(0,t-.51*(1-sqrt(min(1,(1-i)/.56)))-.054)
        drift=u(.1,.25)*age*age
        s=i+drift
        R=3+u(29,108)*age**1.4
        ang=u(-.25,.3)*age
        length=24 if k%5==0 else (12 if k%2==0 else 8)
        wid=.0031 if k%5==0 else .0019
        a=smooth(i-.018,i+.028,head)*dissolve(t,.53,1.03)*dissolve(age,.13,.58)
        P.poly([arcxy(s-wid,R),arcxy(s+wid,R),arcxy(s+wid+ang*.1,R+length),arcxy(s-wid+ang*.1,R+length*.91)],.024,a)
        P.poly([arcxy(s-wid,R+1),arcxy(s-wid-0.0015,R+1),arcxy(s-wid+ang*.1,R+length*.85)],.94,a*.93)
    for k in range(171):
        i=u(.012,.99);age=max(0,t-.51*(1-sqrt(min(1,(1-i)/.56))))
        s=i+u(.02,.25)*age
        r0=u(-17,14)+u(-33,78)*age
        x,y=arcxy(s,r0)
        xx,yy=arcxy(s+.01,r0)
        a=smooth(i-.025,i+.02,head)*dissolve(age,.05,.56)*dissolve(t,.57,1)
        P.chip(x,y,u(.8,6.1),u(.09,.32),atan2(yy-y,xx-x)+u(-.23,.23),.036 if k%3 else .87,a*u(.37,.92))
    P.flush()
    B.thin(1-.16*smooth(.1,.43,t))

def thrust(B,t):
    x,y=X[:256],Y[:256]-128
    head=491-245*max(0,1-t/.445)**2.25
    tail=18+376*t**1.45
    z=(x-tail)/(head-tail)
    h=HAIR
    mask=step(-.04,.12,z)*step(1.005,.997,z)*dissolve(t,.33,1.055)
    w=36-16*t
    p=sample(DRY,z,(y+.23*h+.23*F[:256])/w+.5)
    k=sample(WET,z,(y+.25*h)/59+.51)
    B.lay(mask*step(.36,.78,k)*.76,.15)
    B.lay(mask*k*sat(h+.39)*.67,.97)
    B.lay(mask*p*(1.07+.15*h)*step(t*1.7-1.54,t*1.7-.27,.28+h*.35+.45*p+.17*F[:256]),.006+.15*(1-p))
    B.lay(mask*step(1.74,.42,abs(y+11.3+.28*h))*(.97+.3*h),.94)
    B.lay(mask*step(1.9,.57,abs(y-12.5+.24*h))*(.82+.33*h),.03)
    B.lay(mask*step(1.5,.76,abs(x-head+12+.3*F[:256]))*step(14,9,abs(y)),.82)
    B.lay(mask*step(7,2,abs(x-head))*step(w*.44,w*.38,abs(y)),.015)
    P=Grit(B);u=rng(43).uniform
    for j in range(84):
        a=u(.12,.87);z0=u(-.28,.87)
        start=tail+(head-tail)*z0
        stop=min(head-2,start+u(8,205)*(1-.7*t))
        y0=u(-38,38)*(.8+.35*t)
        dy=u(-1.7,1.7)
        opacity=a*dissolve(t,.16,.97)
        if stop>start:
            P.poly([(start,128+y0),(stop,128+y0+dy-u(.34,1.45)),(stop-u(1,12),128+y0+dy+.33)],.02 if j%3 else .96,opacity)
    P.flush()
    B.thin(1-.105*smooth(.12,.43,t))

def pebble(B,x,y,w,h,a,angle=0,kind=0):
    # Flip and shear the quarried facets. Tiny stones need a deeper side to turn.
    if kind%3==0:
        B.stamp(5,x,y,w*.95,h,a,angle,bend=.2,tone=-.1,drag=.13)
    elif kind%3==1:
        B.stamp(5,x,y,-w,h*1.07,a,angle,tone=-.24,drag=-.24)
    else:
        B.stamp(5,x,y,w,h,a,angle,bend=.32,tone=-.065,drag=-.14)
def bounce(t,flight):
    # Ballistic segments with an inelastic rebound followed by a short skid.
    u=t/flight
    if u<1:return 4*u*(1-u)
    u=(u-1)/.42
    if u<1:return .1764*4*u*(1-u)
    u=(u-1)/.42
    return .031*4*u*(1-u) if u<1 else 0
def rush(B,t):
    u=rng(2902).uniform
    speed=1-(1-t)**2.1
    a=dissolve(t,.14,1.08)
    base=368+74*speed
    pool(B,base-133,201,307+51*t,14,t,a)
    # A low run of dust under a steep upthrown wake.
    for j in range(3):
        B.stamp(2,base-48*j,200-5*j,291-40*j+38*speed,168-25*j+47*speed,
                a*(.88-.18*j),-.13*j,(.92,.94),1.65*t,bend=.31*t)
    B.stamp(7,base-41,189,342+26*speed,54,a*.92,.17,(.93,.71),eat=t*1.8,drag=-.19)
    for j,(x,y,w,h,tilt) in enumerate([
        (110,164,115,86,.14),(156,203,150,126,-.18),(155,166,152,142,.16),
        (212,185,217,174,-.1),(255,204,163,93,.05),(298,184,143,117,.07),
        (346,203,127,92,-.12),(378,195,72,68,-.06)]):
        dx=(x-268)*.26*speed+45*speed
        B.stamp([4,0,1,1,4,1,0,1][j],x+dx,y-44*t*t,w*(.92+.37*speed),h*(.72+.52*speed),a*.86,
                tilt+.11*t,(.73,.86),eat=t*(2-.07*j),tone=-.15+.032*j,bend=t*.61,drag=-.18)
    B.stamp(2,base-15,201,294,107+57*speed,a*.89,.09,(.97,.93),eat=1.72*t,bend=t*.5)
    B.stamp(0,base-64,203,236,36+37*speed,a,-.03,(.6,.85),eat=1.54*t,bend=t*.43)
    # Let the shoulder show through the diagonal gaps in the drifting dust.
    x,y=X[:256],Y[:256]
    ribbons=fbm(512,256,180,.94,3.1)
    split=sample(ribbons,x/512,(y-.34*(x-250)+52*speed)/256)
    B.thin(step(12,83,x+N[:256]*5)*step(8,38,y+N[:256]*4)*sat(.73+.29*split+.15*N[:256])*(1-.35*speed))
    P=Grit(B)
    for k in range(215):
        x=u(84,382);sx=u(-93,24)
        tm=t+.13+(375-x)*.00051
        dy=u(22,185)*(1-.38*(x/375)**3)
        dur=u(.49,1.09)
        y=198-4*dy*(tm/dur)*(1-tm/dur)
        P.chip(x+sx*tm,y,u(.7,3.63),u(.21,.86),u(-.2,1.4)+u(-4,4)*t,.046 if k%4 else .87,u(.5,.97)*dissolve(tm/dur,.53,1))
    P.flush()
    # Stones are heavier than the dust. Preserve the ground line on the second roll.
    for j in range(36):
        startx=u(136,391);vx=u(-176,131)
        height=u(14,86) if j%4 else u(4,19)
        flight=sqrt(height/225);tm=t+.05
        radius=u(3.4,11.1) if j%5 else u(9.8,16)
        lift=bounce(tm,flight)*height
        x=startx+vx*(tm-.42*tm*tm)
        y=u(190,224)-radius*.52
        angle=u(-1,1)+vx/radius*(tm-.5*tm*tm)*.62
        opacity=dissolve(t,u(.48,.77),1.05)
        B.ellipse(x,y+radius*.51,radius*1.22,radius*.23,.65*opacity/(1+.17*lift),.021)
        pebble(B,x,y-lift,radius*1.86,radius*1.25,opacity,angle,j)

def relic(P,x,y,r,an,k,a):
    # Glimpses of lashings, a bent handle, the corner of a hollow frame.
    dx=r*cos(an);dy=r*sin(an)
    def piece(poly,col):
        P.poly([(x+dx*u-dy*v,y+dy*u+dx*v) for u,v in poly],col,a)
    if k%3==0:
        piece([(-.81,-.42),(.65,-.53),(.92,.6),(-.37,.88)],.042)
        piece([(-.81,-.42),(-.44,-.78),(.75,-.75),(.61,-.41)],.68)
        piece([(-.26,-.42),(-.15,-.43),(.23,.71),(.1,.77)],.53)
        piece([(-.63,.28),(.81,-.11),(.85,.06),(-.56,.4)],.33)
    elif k%3==1:
        piece([(-.7,-.49),(-.47,-.9),(.32,-1),(.66,-.4),(.41,-.4),(.2,-.8),(-.31,-.73),(-.51,-.36)],.09)
        piece([(-.95,-.46),(.68,-.49),(.82,.32),(.35,.87),(-.47,.84),(-.83,.33)],.069)
        piece([(-.95,-.46),(.68,-.49),(.65,-.31),(-.81,-.26)],.78)
    else:
        piece([(-1,-.58),(.78,-.69),(.69,-.37),(-.91,-.28)],.035)
        piece([(-.91,-.51),(-.58,-.42),(-.35,.85),(-.68,.68)],.029)
        piece([(.49,-.51),(.8,-.47),(.84,.62),(.54,.77)],.19)
        piece([(-.57,.21),(.75,.12),(.64,.44),(-.5,.5)],.08)
        piece([(-.94,-.68),(.74,-.74),(.71,-.63),(-.97,-.48)],.84)
def sway(B,t):
    head=1-.58*max(0,1-t/.7)**1.86
    tail=-.08+.83*t**1.43
    a=dissolve(t,.17,1.04)
    q,r=arcfield(True)
    u=rng(94).uniform
    z=(q-tail)/(head-tail)
    s=step(-.03,.21,z)*step(1.017,.875,z+.024*N[:256])
    w=109+18*np.sin(q*23)+8*F[:256]
    v=(r+N[:256]*4.2+F[:256]*2-17*t*t)/w+.57
    p=sample(DRY,.26+.72*z,v)
    wash=sample(WET,.14+.85*z,v*.81+.12)
    B.lay(s*step(.08,.42,wash)*a*.84,sat(.85-1.32*wash))
    B.lay(s*p*a*sat(.89+.1*F[:256]+.22*N[:256]),.028+.085*(1-p))
    B.lay(s*step(8,2,abs(r-41-3*F[:256]-N[:256]*4))*a*wash,.86)
    for j in range(25):
        i=.044+j*.038
        r0=u(-37,34)
        age=max(0,t-.7*(1-min(1,(1-i)/.58)**.54))
        x,y=arcxy(i+.12*age,r0,True)
        tilt=u(-.54,.42)-(i-.5)*1.5
        w=u(61,109); h=u(49,99)
        opacity=a*smooth(i-.09,i+.025,head)*dissolve(age,.16,.73)
        B.stamp((4,1,4,4,1)[j%5],x,y+66*age**2,w*(1+.4*age),h*(1+.63*age),opacity*.9,
                tilt+.19*t,eat=age*1.86,tone=u(-.31,.03),bend=.44*age)
    # Drawn through the broken strata, a pair of darker, fraying veins.
    trail=sample(DRY,.07+.91*z,(r+48-11*t+2.7*N[:256])/71)
    B.lay(trail*a*s*.88,.036)
    B.lay(s*wash*a*step(8,1,abs(r+28-11*t+1.4*F[:256])),.89)
    x,y=X[:256],Y[:256]
    fade=step(10,53,x+4*N[:256])*step(501,459,x+4*N[:256])*step(8,43,y+6*N[:256])
    ripple=sample(HAIR,q*.88,(r+100+28*t)/245)
    B.thin(fade*sat(.82+.19*ripple+.14*N[:256]))
    P=Grit(B)
    for j in range(202):
        i=u(.03,.98)
        age=max(0,t-.7*(1-min(1,(1-i)/.58)**.54))
        x,y=arcxy(i+age*u(.11,.28),u(-84,71),True)
        y+=age*(u(-129,94)+353*age)
        P.chip(x,y,u(.73,5.1),u(.23,.78),u(-1,1)+age*u(-7,7),.058 if j%3 else .88,
               smooth(i-.06,i+.01,head)*dissolve(age,.25,.63)*a)
    P.flush()
    P=Grit(B)
    for j in range(43):
        i=u(.051,.95)
        age=max(0,t-.7*(1-min(1,(1-i)/.58)**.54))
        x,y=arcxy(i,u(-57,64),True)
        x+=u(39,174)*age
        y+=age*(u(-180,50)+385*age)
        r0=u(4,12) if j%4 else u(9,14)
        ang=u(-1.4,1.4)+age*u(-6,6)
        opa=smooth(i-.035,i+.065,head)*dissolve(age,.35,.78)*dissolve(t,.72,1.03)
        if j in (0,4,8,12,16,20):relic(P,x,y,r0,ang,j,opa)
        else:pebble(B,x,y,r0*1.93,r0*u(.85,1.67),opa,ang,j)
    P.flush()
    B.thin(sat(.973+.102*F[:256]+.045*G[:256])*(1-.14*smooth(.08,.42,t)))

def knee(B,t):
    u=rng(327).uniform
    a=dissolve(t,.085,1.075)
    e=1-(1-t)**3.8
    cx,cy=256,292
    radius=121+80*e
    dx,dy=X-cx,(Y-cy)/.374
    th=np.arctan2(dy,dx)
    dist=np.hypot(dx,dy)-radius
    shape=np.sin(th*9+1)+np.sin(th*4+3)+np.cos(th*15)
    d=dist+N*4+F*2+shape*5
    B.lay(gauss(d/32)*sat(.53+.23*N+.15*shape)*a,.073)
    B.lay(gauss((d-13)/8)*sat(.7+.3*F)*a,.88)
    B.lay(gauss((d+3)/9)*sat(.68+.22*N+.39*F)*a,.025)
    B.lay(gauss((dist-6+2*N+F*1.35+shape*3)/5.4)*sat(.92+.33*F)*a,.96)
    # Cut chisel marks in perspective across the contact patch.
    P=Grit(B)
    for j in range(57):
        angle=u(0,2*pi)
        px,py=cos(angle),sin(angle)
        s=u(31,99)
        l=u(51,104)+23*e
        w=u(.006,.078)
        P.poly([(cx+px*s,cy+py*s*.37),(cx+(px+w*py)*(s+l),cy+(py-w*px)*(s+l)*.37),
                (cx+px*(s+l*.88),cy+py*(s+l*.88)*.37)],.035 if j%4 else .92,a*u(.14,.49))
    P.flush()
    for j in range(16):
        ang=2*pi*j/16+u(-.09,.09)
        px,py=cos(ang),sin(ang)
        r=radius*u(.79,1.02)
        h=u(54,115)*(1+.24*e)*(1.19 if px<-.33 else .78)
        B.stamp(2,cx+px*r*.81,cy+.37*py*r-16*t,-np.sign(px)*u(39,92),h,a*u(.28,.63),
                px*.14,(.91,.94),eat=1.85*t,bend=t*.7)
    def bank(front):
        for j in range(11):
            ang=(j+.35)*pi/11+u(-.11,.08)
            px,py=cos(ang),sin(ang)*(1 if front else -1)
            r=radius*u(.93,1.04)
            width=u(88,144)*(1+e*.23)
            h=u(49,105)*(1-.38*front)*(.89+.34*e)*(1.2 if px<-.33 else .85)
            B.stamp(0,cx+px*r,cy+.374*py*r-21*t*t,width*(-1 if j%2 else 1),h,a*u(.79,1),
                    -px*.28*np.sign(py),(.54,.9),eat=1.54*t,bend=.8*t,drag=.23*px)
    bank(False)
    bank(True)
    B.thin(step(8,48,X+4*N)*step(505,464,X+4*N)*sat(.86+.19*N+.12*F)*(1-.24*e))
    # A stone's base stays on the floor. The far edge lifts, hangs, then beds down.
    slabs=[(-2.93,83,50,-1,.14),(-.65,62,41,1,.19),(-2.27,47,36,-1,.08),
           (.24,75,51,1,.23),(2.43,102,60,-1,.124),(1.22,52,39,1,.08)]
    for j,(ang,w,h,sgn,peak) in enumerate(slabs):
        px,py=cos(ang),sin(ang)
        s=112+e*(41+10*sin(ang*3))
        x=cx+px*s; y=cy+.37*py*s
        lift=sin(pi/2*min(1,.42+.58*t/peak))*(1-smooth(peak,.58+.07*(j%3),t))
        roll=sgn*(.19-lift*(.44+.19*cos(j*3)))
        opa=dissolve(t,.55,1.065)
        B.stamp(7,x,y+1,w*1.53,21,opa*.76,roll*.19,eat=.78*t)
        B.ellipse(x,y+1,w*.46,5,opa*.6,.04,roll*.24)
        B.stamp(6,x,y,w*1.38,11,opa*.82,roll*.17,eat=t*1.25)
        B.stamp(5,x,y,sgn*w,h*(.43+.57*lift),opa,roll,(.5,.87),tone=-.058-.06*j/4,drag=.14*sin(j))
        B.stamp(0,x+10*sgn,y+3,w*1.19,20+7*lift,opa*.69,roll*.15,(.51,.89),eat=1.2*t,bend=.3)
    for j in range(6):
        ang=(j+.37)*pi/6
        B.stamp(0,cx+radius*cos(ang),cy+radius*.37*sin(ang)+4,101,37+17*e,
                a*.67,-cos(ang)*.24,(.51,.87),eat=t*1.77,bend=.43*t)
    P=Grit(B)
    for j in range(258):
        ang=u(0,2*pi)
        px,py=cos(ang),sin(ang)
        peak=u(9,143)
        tm=t+.093
        duration=sqrt(peak/202)
        rad=u(65,137)+u(45,143)*tm
        x=cx+px*rad;y=cy+.37*py*rad-peak*bounce(tm,duration)
        r0=u(.65,3.5) if j>29 else u(4.2,12.1)
        angle=u(-2,2)+tm*u(-8,8)
        opa=dissolve(tm/duration,.77,1.36)*a
        if j>29:P.chip(x,y,r0,u(.37,.73),angle,.035 if j%4 else .94,opa)
        else:pebble(B,x,y,r0*1.87,r0*1.47,opa,angle,j)
    P.flush()

def curve(points):
    pts=np.array(points,dtype=float)
    for i in range(len(pts)):
        a,b,c,d=pts[[(i-1)%len(pts),i,(i+1)%len(pts),(i+2)%len(pts)]]
        for t in np.linspace(0,1,8,endpoint=False):
            yield tuple(b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*b-a-3*c+d))))
@lru_cache(None)
def handfield():
    # Broad, blunt fingertips and a short, callused heel, taken from the hand study.
    shape=[(217,405),(189,391),(161,356),(137,319),(113,299),(79,270),(70,251),
           (76,241),(92,238),(113,243),(143,263),(160,264),(159,232),(148,202),
           (137,161),(123,117),(124,100),(137,90),(153,92),(166,112),(177,148),
           (191,176),(204,203),(213,205),(211,162),(206,126),(204,91),(206,63),
           (216,53),(236,54),(246,64),(250,94),(254,120),(258,159),(264,191),
           (271,200),(280,168),(286,134),(292,99),(301,81),(319,78),(333,89),
           (333,110),(328,140),(324,171),(319,195),(319,221),(331,210),
           (354,179),(374,150),(387,142),(403,149),(406,165),(389,196),
           (375,222),(361,254),(353,302),(341,345),(330,386),(303,407),(262,418)]
    im=Image.new('L',(512,512))
    ImageDraw.Draw(im).polygon(list(curve(shape)),255)
    m=np.asarray(im)>0
    rim=m^(np.asarray(im.filter(ImageFilter.MinFilter(3)))>0)
    # Squared distance transform to the outside knuckles and the finger webs.
    x=np.arange(512)
    dx=np.minimum(x-np.maximum.accumulate(np.where(rim,x,-999),axis=1),
                  np.minimum.accumulate(np.where(rim,x,999)[:,::-1],axis=1)[:,::-1]-x)**2
    dist=np.full_like(dx,138**2)
    for k in range(-138,139):
        i=slice(max(k,0),min(512,512+k))
        j=slice(max(-k,0),min(512,512-k))
        np.minimum(dist[i],dx[j]+k*k,out=dist[i])
    d=(np.sqrt(dist)*np.where(m,-1,1)).astype('f')
    return d,rim
def palm(B,t):
    d,rim=handfield()
    e=1-(1-t)**3.6
    center=5+52*e
    ink=N*.97+F*.83+.29*G
    q=d+.94*F+.27*N
    gate=step(-1.55,1.2,q)
    a=dissolve(t,.05,.96)
    # Rim stains stay. The displaced water moves away from the same contour.
    w=24+7*N+5*F
    B.lay(gauss((q-center+4*ink)/21)*a*sat(.91+.25*ink),sat(.37-.37*ink))
    B.lay(step(8,1,abs(q-center-6+3*ink))*a*sat(.54+.32*F),.91)
    B.lay(step(7,2,abs(q-center+7+3.1*ink))*a*sat(.57+.39*F),.023)
    B.lay(gauss((q-w*.57)/(16+4*e))*sat(.64+.28*ink)*(.55+.34*a),sat(.78-.47*ink))
    B.lay(step(w+7,w-11,q)*sat(.78+.27*ink)*(.76+.18*a),sat(.26-.21*ink))
    B.lay(step(14+4*ink,3,q)*(.97+.11*F),sat(.055+.085*G))
    B.lay(step(3.1,.42,abs(q-2))*.94,.008)
    B.lay(step(2.1,.44,abs(q-12-N*3))*sat(.48+.51*F),.92)
    u=rng(45).uniform
    for j,(x,y,angle,wid,h) in enumerate([(137,122,-.26,70,123),(230,84,1.0,64,87),(344,136,.27,55,101),
                   (392,212,1.55,87,111),(337,351,2.34,123,122),(215,388,2.7,162,110),
                   (129,349,2.92,84,136),(107,266,-.6,90,88),(258,406,3.3,86,93)]):
        B.stamp(3,x,y,wid*(.89+.16*e),h*(.83+.21*e),.66+.28*a,angle,eat=.59*t,bend=.21)
    yy,xx=np.where(rim)
    P=Grit(B)
    for k in range(340):
        i=int(u(0,len(xx)))
        x=xx[i];y=yy[i]
        angle=atan2(y-290,x-245)+u(-.89,.89)
        dx,dy=cos(angle),sin(angle)
        l=u(12,109)*(.24+.76*e)
        r=u(.62,3.96)
        alpha=u(.48,1)*(.56+.44*a)
        if k<34:
            P.poly([(x+3*dy,y-3*dx),(x+dx*l,y+dy*l),(x-4*dy,y+4*dx)],.035,alpha)
        P.chip(x+l*dx,y+l*dy,r*(1.35-.38*e),u(.42,1),angle,.034 if k%6 else .87,alpha)
    P.flush()
    # Keep every part of the hand transparent, including the palm.
    B.thin(gate*(1-.048*smooth(.1,.43,t)))

def quake(B,t):
    # The circulating material is confined to one narrow, advancing contact band.
    r=42+187*(1.21*t-.21*t*t)
    a=1-.205*t-.66*smooth(.734,1.065,t)
    dx=X-256;dy=Y-256
    angle=np.arctan2(dy,dx)
    rho=np.hypot(dx,dy)
    drum=2.1*np.sin(7*angle+.7)+1.32*np.cos(13*angle)+np.sin(22*angle+2.7)
    wav=3.2*N+2*F+drum
    d=rho-r-wav
    B.lay(a*gauss((d+4)/17)*sat(.62+.29*N+.22*F),sat(.45-.46*F))
    B.lay(a*step(14,2,abs(d+4))*sat(.88+.32*F),.036)
    B.lay(a*step(6,1,abs(d-6))*sat(.84+.2*N),.94)
    u=rng(2607).uniform
    # A streakier leading edge on the sheared side of the fault.
    B.lay(gauss((d-12)/5)*sat(.48+N*.33+.37*np.cos(3*angle-1))*a,.855)
    for j in range(34):
        theta=j*2*pi/34+u(-.04,.04)
        rr=r+u(-11,9)
        width=u(38,91)*(.32+.68*t); h=u(30,60)*(.57+.5*t)
        B.stamp(4,256+cos(theta)*rr,256+sin(theta)*rr,width,h,a*u(.52,.94),
                theta+u(.8,1.9),eat=.42+.3*t,bend=.28)
    P=Grit(B)
    # Slanted fracture joints. A few secondary chips appear as cracks open.
    for j in range(62):
        th=2*pi*(j+u(-.2,.2))/62
        ang=th+pi*.5
        rr=r+u(-6,4)
        opacity=a*u(.62,1)*smooth(6+31*(j%3),39+42*(j%3),r)
        x=256+rr*cos(th);y=256+rr*sin(th)
        w=.048*r*u(.51,1.3)+1.57
        h=u(4,11)*(.99+.18*sin(th*4+.73))
        slope=u(-.63,.63)
        lift=u(1.7,5)
        def point(px,py):
            return (x-(px*w+slope*py*h)*sin(th)+py*h*cos(th),y+(px*w+slope*py*h)*cos(th)+py*h*sin(th))
        coords=[(-1,-.66),(-.51,-1),(.87,-.87),(1,.35),(.62,.85),(-.68,1),(-.92,.63)]
        P.poly([point(i,k-lift/h) for i,k in coords],.012,opacity)
        P.poly([point(i,k) for i,k in coords],u(.17,.68),opacity)
        P.poly([point(-.96,.56),point(-.68,.79),point(.79,.74),point(-.68,1)],.94,opacity)
        if j%4==0:
            P.poly([point(.07,-1),point(-.22,.29),point(.24,.86),point(-.01,.29)],.041,opacity)
    P.flush()
    B.p*=sat(.91+F*.155+G*.103)
    B.thin(sat(1.04+.15*N+.15*np.sin(angle*5)+.125*np.sin(angle*13+.6))*(1-.105*smooth(.07,.52,t)))
    P=Grit(B)
    for j in range(239):
        ang=u(0,2*pi)
        offset=u(-39,24)
        rr=r+offset*(.44+.39*t)
        x=256+cos(ang)*rr;y=256+sin(ang)*rr
        w=u(.61,2.09)*(1+.61*t)
        opa=u(.38,1)*a
        if j<31:pebble(B,x,y,w*3.9,w*3,opa,ang+t*u(-3,3),j)
        else:P.chip(x,y,w,u(.26,.81),ang+u(-.86,.86),.048 if j%4 else .93,opa)
    P.flush()

EFFECTS=[line,strike,sweep,thrust,rush,sway,knee,palm,quake]
def render():
    for (name,attr),draw in zip(DATA.items(),EFFECTS):
        h,n=attr['height'],attr['frames']
        sheet=Image.new('RGBA',(2048,attr['rows']*h),(36,35,33,0))
        for i in range(n):
            B=Paint(h)
            draw(B,i/(n-1))
            cell=B.finish()
            sheet.paste(cell,(i%4*512,i//4*h))
        sheet.save(OUT/attr['file'],compress_level=5)
        print(name,flush=True)
    (OUT/'effects.json').write_text(json.dumps(DATA,indent=2)+'\n')
def cells(name):
    info=DATA[name]
    atlas=Image.open(OUT/info['file']).convert('RGBA')
    h=info['height']
    return [atlas.crop((j%4*512,j//4*h,j%4*512+512,(j//4+1)*h)) for j in range(info['frames'])]

@lru_cache(None)
def stone(dark=0):
    g=noise(768,768,1,278)
    n=fbm(768,768,861,.85,1.6)
    cloud=fbm(768,768,222,5.7,1.48)
    x,y=np.meshgrid(np.arange(768),np.arange(768))
    stria=fbm(768,768,231,.45,14)
    grains=1.9*stria+2.9*cloud+2.24*g+2.1*n
    scratch=gauss((x-y*1.55+27*cloud+35*n-285)/2)
    shade=grains-8*scratch-11*sat(-n*1.5-2.1)
    if dark: return Image.fromarray(np.clip(np.array([59,57,54])+shade[...,None]*.77,0,255).astype('uint8'))
    return Image.fromarray(np.clip(np.array([205,200,189])+shade[...,None],0,255).astype('uint8'))
def fit(img,w):
    return img.resize((w,round(w*img.height/img.width)),Image.Resampling.LANCZOS)
def proofs(tag):
    w=272
    proofs=[Image.new('RGB',(w*4,w*6)) for _ in range(2)]
    scenes=Image.new('RGB',(3*468,3*263))
    diffs=Image.new('RGB',(148*14,148*6),(22,21,20))
    y=0
    for j,name in enumerate(DATA):
        frames=cells(name)
        n=len(frames)
        h=w*frames[0].height//512
        for i,k in enumerate([0,round(n*.2),round(n*.44),round(n*.68)]):
            cell=fit(frames[k],w)
            for m,proof in enumerate(proofs):
                bg=stone(m).crop((0,0,w,h))
                bg.paste(cell,(0,0),cell)
                proof.paste(bg,(w*i,y))
        y+=h
        im=Image.open('refs/'+['2','3','4','5','1','ink-a','3','2','1'][j]+'.jpg').convert('RGB')
        scene=fit(im,468)
        ww,hh,left,top=[(379,96,38,149),(366,183,55,53),(333,166,64,44),(327,164,69,27),
           (306,153,25,77),(321,161,105,39),(355,355,63,-23),(204,109,135,128),(407,155,34,89)][j]
        k=[11,2,3,2,2,4,3,4,11][j]
        cell=frames[k].resize((ww,hh),Image.Resampling.LANCZOS)
        scene.paste(cell,(left,top),cell)
        scenes.paste(scene,(468*(j%3),263*(j//3)))
        alphas=[];deltas=[];light=[]
        for i,cell in enumerate(frames):
            arr=np.asarray(cell).astype('f')/255
            alpha=arr[:,:,3]
            alphas.append(alpha.sum()/1000)
            light.append((alpha*arr[:,:,0]).sum()/1000)
            img=Image.new('RGB',cell.size,(149,145,135))
            img.paste(cell,(0,0),cell)
            if i:
                delta=ImageChops.difference(img,last)
                deltas.append(np.asarray(delta)[:,:,0].sum()/255/1000)
                diffs.paste(fit(delta,148).point(lambda q:min(q*2,255)),(148*i,148*(y-h)//w))
            last=img
        print(name+'    '+ ' '.join('%.1f'%x for x in alphas)+'   Δ '+' '.join('%.1f'%x for x in deltas))
    for fn,img in zip(('light','dark','scene','delta'),proofs+[scenes,diffs]):
        img.save(PROOF/(tag+'-'+fn+'.jpg'),quality=94)

def html():
    text=Path('source/view.html').read_text().replace('@DATA@',json.dumps(DATA))
    for i,mark in enumerate(['@LIGHT@','@DARK@']):
        buf=io.BytesIO()
        stone(i).crop((0,0,512,512)).save(buf,'JPEG',quality=92)
        text=text.replace(mark,base64.b64encode(buf.getvalue()).decode())
    (OUT/'preview.html').write_text(text,encoding='utf-8')

# A still plate and a timed viewing print use the same art as the player.
PAPER=(235,232,222)
INK=(27,26,24)
GREY=(99,96,89)
@lru_cache(None)
def font(px,serif=False,bold=False):
    choices=['Baskerville.ttc','Times.ttc','DejaVuSerif.ttf'] if serif else ['HelveticaNeue.ttc','Arial.ttf','DejaVuSans.ttf']
    for f in choices:
        try:return ImageFont.truetype(f,px,index=1 if bold and f=='Baskerville.ttc' else 0)
        except OSError: pass
    return ImageFont.load_default(px)
def words(im,xy,string,px,color=INK,serif=False,anchor='lm'):
    ImageDraw.Draw(im).text(xy,string,fill=color,font=font(px,serif),anchor=anchor)
def scales(im,x,y,w):
    dr=ImageDraw.Draw(im)
    def project(ls):return [(round(x+u*w/64),round(y+v*w/64)) for u,v in ls]
    for pts in ([(7,19),(59,5),(57,9),(5,22)],[(1,40),(20,40),(14,45),(6,45)],
                [(45,26),(63,26),(59,30),(49,30)],[(29,12),(33,12),(32,40),(30,40)]):
        dr.polygon(project(pts),INK)
    for pts in ([(31,14),(31,2)],[(2,40),(9,21),(17,40)],[(47,26),(54,9),(62,26)]):
        dr.line(project(pts),INK,width=max(1,round(w/45)))
def title(im,y,scale):
    w=im.width
    scales(im,int(28*scale),int(y-18*scale),int(55*scale))
    words(im,(94*scale,y),'Lighter Than the Dead',int(32*scale),serif=True)
    words(im,(w-28*scale,y),'Boss attacks',int(22*scale),serif=True,anchor='rm')
def nameplate(im,x,y,key,s,owner=False):
    d=DATA[key]
    if owner:words(im,(x,y-41*s),'The Straightener' if key.startswith('ruler') else 'The Allbearer',round(14*s),GREY)
    words(im,(x,y-9*s),key,round(23*s),serif=True)
    words(im,(x,y+21*s),f'{d["seconds"]:.2f} s    /    {d["frames"]} frames',round(14*s),GREY)
def proof_tile(frame,w,h,dark):
    bg=stone(dark).crop((0,0,w,h))
    s=min(w/512,h/frame.height)
    c=fit(frame,round(s*512))
    bg.paste(c,((w-c.width)//2,(h-c.height)//2),c)
    return bg

PICKS=((0,3,7,11),(0,2,4,7),(0,2,4,6),(0,1,3,5),(0,2,5,7),
       (0,3,5,7),(0,2,5,7),(0,2,4,9),(0,4,8,12))
def plate():
    w=434;left=310
    im=Image.new('RGB',(left+4*w+46,3040),PAPER)
    title(im,76,1.64)
    y=127
    for j,key in enumerate(DATA):
        if j in (0,4):
            ImageDraw.Draw(im).rectangle((0,y,im.width,y+72),INK)
            words(im,(46,y+36),'The Straightener' if j==0 else 'The Allbearer',36,PAPER,True)
            words(im,(im.width-46,y+36),'4.4 m' if j==0 else '3.6 m',22,PAPER,False,'rm')
            y+=86
        frames=cells(key)
        h=round(w*frames[0].height/512)
        if key in ('ruler-line','ruler-thrust'):h=148
        if key=='knee-drop':h=320
        if key=='ruler-strike':h=177
        nameplate(im,46,y+h*.5,key,1.48)
        for k,i in enumerate(PICKS[j]):
            x=left+k*w
            frame=frames[i]
            bg=stone(k%2).crop((0,0,w,h))
            tile=fit(frame,w)
            top=(h-tile.height)//2
            if key=='ruler-strike':top-=20
            if key=='knee-drop':top+=7
            bg.paste(tile,(0,top),tile)
            im.paste(bg,(x,y))
            words(im,(x+14,y+18),f'{i+1:02d}',16,PAPER if k%2 else GREY)
        y+=h+12
    im=im.crop((0,0,im.width,y+39))
    im.save(OUT/'sheet.jpg',quality=96,subsampling=0)
def film():
    width,height=1280,896
    fps=60
    args=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-video_size',f'{width}x{height}',
          '-framerate',str(fps),'-i','pipe:0','-an','-c:v','libx264','-crf','15','-preset','fast','-threads','4',
          '-pix_fmt','yuv420p','-movflags','+faststart','-colorspace','bt709','-color_primaries','bt709',
          '-color_trc','bt709','-vf','scale=out_color_matrix=bt709',str(OUT/'preview.mp4')]
    proc=subprocess.Popen(args,stdin=subprocess.PIPE)
    keys=list(DATA)
    try:
        for page,length in enumerate([7.2,6.4,7.2]):
            paper=Image.new('RGB',(width,height),PAPER)
            title(paper,39,1)
            rowkeys=keys[3*page:3*page+3]
            dr=ImageDraw.Draw(paper)
            dr.rectangle((0,76,width,113),INK)
            words(paper,(28,94),f'Attacks   {3*page+1} – {3*page+3}    /    9',15,PAPER)
            words(paper,(225,94),'Full speed    1×',15,PAPER)
            words(paper,(745,94),'Quarter speed    0.25×',15,PAPER)
            cache=[]
            for row,key in enumerate(rowkeys):
                y=126+row*252
                nameplate(paper,28,y+124,key,1.09,True)
                frames=cells(key)
                cache.append([[proof_tile(f,254,244,j) for j in range(2)] for f in frames])
            for i in range(round(length*fps)):
                frame=paper.copy()
                for row,key in enumerate(rowkeys):
                    sec=DATA[key]['seconds']
                    rowcache=cache[row]
                    for speed in (0,1):
                        duration=sec*(4 if speed else 1)
                        # Fit an integer number of complete takes, with an unhurried hold.
                        if speed:
                            cycle=length/max(2,int(length/(duration+.15)))
                        else:
                            cycle=length/round(length/(sec+.25))
                        time=(i/fps+1.e-8)%cycle
                        n=min(len(rowcache)-1,int(len(rowcache)*time/duration))
                        y=126+252*row
                        x=225+speed*520
                        for dark,tile in enumerate(rowcache[n]):
                            frame.paste(tile,(x+254*dark,y))
                        ImageDraw.Draw(frame).line((x,y+245,x+int(507*min(time/duration,1)),y+245),fill=GREY,width=2)
                proc.stdin.write(frame.tobytes())
    finally:
        proc.stdin.close()
        if proc.wait():raise RuntimeError('ffmpeg failed')

def notes():
    (OUT/'notes.md').write_text("""# Boss attacks

The smallest loose objects in mountain-sway merge into the dust at a distance. The pale edge of ruler-line also gets thin on dark stone at a low camera angle.

All nine play once. Hold the last frame of ruler-line until the strike and keep the last frame of palm-press for the stain. Anchors are measured from the upper left. The line and strike share 6.4 m of painted reach inside a 6.9 m sheet.

I estimated widths and contact points from the model sheets. I checked them over screenshots. The game's hitboxes and live camera were unavailable.
""",encoding='utf-8')

def validate():
    manifest=json.loads((OUT/'effects.json').read_text())
    assert list(manifest)==list(SPEC)
    for name,d in manifest.items():
        sheet=Image.open(OUT/d['file'])
        assert sheet.mode=='RGBA' and sheet.size==(4*d['width'],d['height']*d['rows'])
        h=d['height']
        assert d['columns']==4 and d['rows']==ceil(d['frames']/4)
        assert d['frames']==SPEC[name][0] and d['seconds']==SPEC[name][1]
        assert all(0<=v<=1 for v in d['anchor'])
        previous=None
        for i in range(d['rows']*4):
            left=i%4*512; top=i//4*h
            cell=sheet.crop((left,top,left+512,top+h))
            if i>=d['frames']:
                assert not cell.getbbox()
                continue
            x0,y0,x1,y1=cell.getchannel('A').getbbox()
            assert min(x0,y0,512-x1,h-y1)>=6,(name,i,'margin')
            arr=np.asarray(cell)
            assert arr[:,:,:3].min()>0,(name,i,'missing bleed')
            if previous is not None:
                assert not np.array_equal(arr[:,:,3],previous),(name,i,'repeated frame')
            previous=arr[:,:,3]
    print('Checked all',sum(d['frames'] for d in manifest.values()),'active cells and empty grid slots.',flush=True)

if __name__=='__main__':
    render()
    validate()
    proofs('final')
    plate()
    html()
    notes()
    film()
    print('Rebuilt',OUT.resolve())
