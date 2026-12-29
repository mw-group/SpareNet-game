"""Build the shot atlas and its offline review board. Requires Python, Pillow and NumPy."""
from pathlib import Path
from math import pi, sin, cos, sqrt, exp, atan2, degrees, ceil, hypot
import base64, io, json, random
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
ART, OUT = ROOT / 'art', ROOT / 'out'
OUT.mkdir(exist_ok=True)
# name, exposures, duration, pivot in design pixels, full quad in metres, facing
specs = [
 ('fire-rifle', 8,.12,128,137,.205,'camera'),
 ('fire-pistol',8,.1,128,157,.142,'camera'),
 ('fire-shotgun',8,.16,128,180,.43,'camera'),
 ('fire-sniper',12,.5,128,151,1.12,'camera'),
 ('fire-mg',10,.2,128,211,.50,'camera'),
 ('fire-world',8,.12,33,128,.46,'camera'),
 ('gun-smoke',12,1.4,120,227,.46,'up'),
 ('tracer',4,.08,128,128,2.4,'camera'),
 ('air-crack',6,.2,128,128,1.7,'camera'),
 ('hit-concrete',12,.7,128,130,.89,'camera'),
 ('hit-rock',12,.7,128,134,1.0,'camera'),
 ('hit-metal',10,.4,112,131,.85,'camera'),
 ('hit-wood',10,.5,128,130,.92,'camera'),
 ('hit-glass',12,.7,126,105,1.15,'camera'),
 ('hit-sand',12,.7,125,205,.98,'up'),
 ('hit-tile',10,.6,128,123,.88,'camera'),
 ('hit-water',10,.6,125,190,1.14,'up'),
 ('hit-vest',8,.35,128,128,.42,'camera'),
 ('hit-cloth',8,.3,128,128,.34,'camera'),
 ('hit-helmet',8,.4,94,142,.56,'camera'),
 ('knife-wall',8,.3,128,128,.48,'camera'),
 ('holes',16,1.,128,128,.092,'camera'),
 ('glass-crack',8,.3,128,128,.81,'camera')
]
manifest = {}
for name,frames,seconds,x,y,metres,faces in specs:
    dim = 512 if name in ('fire-sniper','glass-crack') else 256
    manifest[name] = dict(file=name+'.png', columns=4, rows=ceil(frames/4), frames=frames,
        width=dim, height=dim, seconds=seconds, loop=False, anchor=[x/256,y/256],
        size=metres, faces=faces, blend='normal')

def clip(x):
    return np.clip(x,0.,1.)
def sat(x):
    return max(0., min(1., x))
def sstep(x):
    u=clip(x)
    return u*u*(3.-2.*u)
def ease(x):
    u=sat(x)
    return u*u*(3-2*u)
def v(x):
    return np.asarray(x,'f')
def color(c):
    return v(c)/255
def lerp(a,b,u):
    return a+(b-a)*u
def rng(key):
    return random.Random('canyon.vfx.'+str(key))
def noise(seed):
    # A seamless supply of stationary eddies, evaluated in the local flow of each plume.
    gen=np.random.default_rng(seed)
    out=np.zeros((512,512),'f')
    for size,k in ((7,.56),(15,.38),(29,.24),(62,.16),(123,.10),(240,.065),(512,.038)):
        coarse=Image.fromarray(gen.standard_normal((size,size),dtype=np.float32))
        out+=np.array(coarse.resize((512,512),Image.Resampling.BICUBIC))*k
    return out
NX,NY,NZ=(noise(i) for i in (121,202,97))
def field(arr,u,w):
    a=u*511
    b=w*511
    i=np.floor(a).astype('i')
    j=np.floor(b).astype('i')
    dx=a-i.astype('f')
    dy=b-j.astype('f')
    return lerp(lerp(arr[j&511,i&511],arr[j&511,(i+1)&511],dx),
                lerp(arr[(j+1)&511,i&511],arr[(j+1)&511,(i+1)&511],dx),dy)

def read_plates():
    a=np.array(Image.open(ART/'elements.png').convert('RGB'),'f')/255
    out=[]
    for j in range(3):
        for i in range(3):
            tile=a[j*418:(j+1)*418,i*418:(i+1)*418]
            if j==2:
                base=tile[:,:,0]*.35+tile[:,:,1]*.54+tile[:,:,2]*.11
            else:
                base=tile.mean(2)
            out.append(np.array(Image.fromarray(clip((base-.012)*1.015)).resize((512,512),3)))
    return out
TEX=read_plates()
def cut(im,box,feather=4):
    p=np.array(im.crop(box),'f')
    h,w=p.shape[:2]
    yy,xx=np.mgrid[:h,:w]
    ed=np.minimum(np.minimum(yy,h-1-yy),np.minimum(xx,w-1-xx))
    p[:,:,3]=clip((p[:,:,3]-6)/245)*255*sstep(ed/feather)
    return Image.fromarray(p.astype('uint8'))
def read_debris():
    pieces=[]
    im=Image.open(ART/'fragments.png').convert('RGBA')
    for i in range(12):
        x1,x2=[0,314,627,932,1254][i%4:i%4+2]
        y1,y2=[0,409,779,1254][i//4:i//4+2]
        p=cut(im,(x1,y1,x2,y2), 5 if i<8 else 30)
        if i>=8:
            # Remove bleed between the sand plume, the crown and adjacent dust.
            a=np.array(p)
            h,w=a.shape[:2]
            yy,xx=np.mgrid[:h,:w]
            q=a[:,:,3].astype('f')
            if i==8: q*=sstep((xx-23)/36)*sstep((w-xx-24)/35)
            if i==9: q*=sstep((yy-60)/25)*sstep((373-yy)/37)
            if i==10: q*=sstep((431-yy)/24)*sstep((xx-6)/28)*sstep((w-xx-29)/19)
            if i==11: q*=sstep((xx-11)/28)*sstep((w-xx-7)/29)
            a[:,:,3]=q.astype('uint8')
            p=Image.fromarray(a)
        p=p.crop(p.getchannel('A').point(lambda x:255 if x>18 else 0).getbbox())
        if 4<=i<8:
            a=np.array(p,'f')
            lum=a[:,:,:3].mean(2)
            a[:,:,:3]=clip(lum[:,:,None]*v([.92,1.10,1.15])/236)*255
            a[:,:,3]*=.37+.62*clip(abs(lum-121)/76)
            p=Image.fromarray(a.astype('uint8'))
        p.thumbnail((256,256),Image.Resampling.LANCZOS)
        pieces.append(p.convert('RGBa'))
    return pieces
DEBRIS=read_debris()
# Set the pivot at the puncture rather than at the bounds of the fractured material.
centres=[(160,169),(474,175),(784,176),(1091,168),(150,476),(463,470),(775,476),(1089,472),
         (151,796),(458,796),(777,793),(1070,794),(158,1100),(468,1100),(789,1100),(1092,1111)]
def decals():
    im=Image.open(ART/'decals.png').convert('RGBA')
    out=[]
    for i,(x,y) in enumerate(centres):
        bounds=[0,310,629,934,1254]
        x1,x2=bounds[i%4:i%4+2]
        y1,y2=[0,323,632,942,1254][i//4:i//4+2]
        d=cut(im,(x1,y1,x2,y2),9)
        canv=Image.new('RGBA',(370,370))
        canv.paste(d,(185+x1-x,185+y1-y))
        out.append(canv.convert('RGBa'))
    return out
DECALS=decals()

class Frame:
    """Floating point premultiplied compositing in a 256-unit design space."""
    def __init__(self,dim):
        self.dim=dim
        self.s=2*dim//256
        side=256*self.s
        self.a=np.zeros((side,side,4),'f')
        self.axis=(np.arange(side,dtype='f')+.5)/self.s
    def region(self,x,y,w,h):
        s=self.s
        il=max(0,int((x-w)*s))
        it=max(0,int((y-h)*s))
        ir=max(il,ceil((x+w)*s))
        ib=max(it,ceil((y+h)*s))
        return self.a[it:ib,il:ir],self.axis[None,il:ir]-x,self.axis[it:ib,None]-y
    def put(self,dst,rgb,alpha):
        if dst.size==0: return
        k=clip(alpha)[:,:,None]
        dst*=1-k
        dst[:,:,:3]+=rgb*k
        dst[:,:,3:]+=k
    def image(self,im,x,y,w,h,angle=0,alpha=1,tint=1,flip=False):
        if min(w,h)<.2 or alpha<=0: return
        size=(max(1,round(w*self.s)),max(1,round(h*self.s)))
        pic=im.resize(size,Image.Resampling.LANCZOS)
        if flip: pic=pic.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        if angle: pic=pic.rotate(-angle,resample=Image.Resampling.BILINEAR,expand=True)
        a=np.array(pic,'f')/255
        a[:,:,:3]=np.minimum(a[:,:,3:],a[:,:,:3]*tint)
        self.insert(a,x,y,alpha)
    def insert(self,a,x,y,alpha):
        h,w=a.shape[:2]
        left=round(x*self.s-w/2)
        top=round(y*self.s-h/2)
        x0,y0=max(0,-left),max(0,-top)
        x1,y1=min(w,len(self.a)-left),min(h,len(self.a)-top)
        if x1<=x0 or y1<=y0:return
        src=a[y0:y1,x0:x1]*alpha
        dst=self.a[top+y0:top+y1,left+x0:left+x1]
        dst*=1-src[:,:,3:]
        dst+=src
    def glow(self,x,y,rx,ry,c,a):
        dst,X,Y=self.region(x,y,rx*2.5,ry*2.5)
        self.put(dst,color(c),a*np.exp(-(X/rx)**2-(Y/ry)**2))
    def stroke(self,x0,y0,x1,y1,r,c,a,tail=.25,soft=1.,taper=.25):
        # Rounded head with a progressively more transparent, narrower shutter tail.
        if a<.002: return
        dx,dy=x1-x0,y1-y0
        dst,X,Y=self.region((x0+x1)/2,(y0+y1)/2,abs(dx)/2+r*2+1,abs(dy)/2+r*2+1)
        X=X+dx/2
        Y=Y+dy/2
        t=clip((dx*X+dy*Y)/max(.00001,dx*dx+dy*dy))
        d2=(X-t*dx)**2+(Y-t*dy)**2
        rad=r*(1-taper+taper*t)
        mask=np.exp(-d2/np.maximum(.012,rad**2)*soft)*lerp(tail,1.,t)
        self.put(dst,color(c),a*mask)
    def finish(self):
        # Reduce while premultiplied. Unassociate only once, then extrude RGB through zero alpha.
        dim=self.dim
        a=self.a
        # A two-by-two box has no negative lobes. Preserve the colour of translucent tips.
        a=(a[0::2,0::2]+a[1::2,0::2]+a[0::2,1::2]+a[1::2,1::2])*.25
        rgb=clip(a[:,:,:3]/np.maximum(a[:,:,3:],.00001))
        u=np.arange(dim,dtype='f')
        edge=sstep((np.minimum(u,dim-1-u)-6)/(dim/32))
        a[:,:,3]*=edge[:,None]*edge[None,:]
        pix=np.empty((dim,dim,4),'uint8')
        pix[:,:,:3]=np.rint(rgb*255)
        pix[:,:,3]=np.rint(255*clip(a[:,:,3]))
        extrude(pix)
        return Image.fromarray(pix)

def extrude(p):
    # Propagate nearest valid texel coordinates into the entire gutter of each frame.
    live=p[:,:,3]>=min(7,int(p[:,:,3].max()))
    if not live.any(): return
    n=len(p)
    y,x=np.indices((n,n),dtype='int32')
    labels=np.where(live,y*n+x,-1)
    # A forward and reverse jump flood keeps padding local even on fine branching lines.
    dist=np.where(live,0,10*n*n)
    for step in (1,2,4,8,16,32,64,128,256,128,64,32,16,8,4,2,1):
        if step>=n: continue
        for ax in range(2):
            for delta in [-step,step]:
                start,end=(slice(step,None),slice(None,-step)) if delta>0 else (slice(None,-step),slice(step,None))
                dst=(start,slice(None)) if ax==0 else (slice(None),start)
                src=(end,slice(None)) if ax==0 else (slice(None),end)
                lab=labels[src]
                d=(lab//n-y[dst])**2+(lab%n-x[dst])**2
                ok=(lab>=0)&(d<dist[dst])
                np.copyto(dist[dst],d,where=ok)
                np.copyto(labels[dst],lab,where=ok)
    inactive=p[:,:,3]==0
    p[inactive,:3]=p.reshape(-1,4)[labels[inactive],:3]

PAL={
 'concrete':((34,39,46),(150,151,147),(241,236,216)),
 'rock':((51,30,29),(186,95,54),(255,206,143)),
 'tile':((88,83,76),(212,207,189),(249,244,223)),
 'wood':((52,35,23),(163,113,66),(252,220,167)),
 'sand':((68,42,24),(190,134,73),(250,216,166)),
 'ash':((32,32,35),(131,127,119),(235,218,188)),
 'cloth':((27,30,28),(150,134,112),(239,228,207)),
 'smoke':((34,40,45),(131,137,139),(230,226,213)),
 'glass':((25,46,52),(132,162,157),(226,244,232))
}
def puff(f,idx,x,y,w,h,angle,opacity,pal='smoke',age=0,seed=0,flip=False,twist=0):
    if opacity<.003 or w<1 or h<1:return
    c,s=cos(angle),sin(angle)
    arr,X,Y=f.region(x,y,(abs(w*c)+abs(h*s))*.52,(abs(w*s)+abs(h*c))*.52)
    u=(X*c+Y*s)/(-w if flip else w)
    v1=(Y*c-X*s)/h
    # Sample an unsteady, spatially coherent velocity field. Fray the cloud from within.
    m,n=u+.48+seed*.271,v1+.52+seed*.073
    eddy=.009+.048*age
    i=field(NX,m+age*.09,n)
    j=field(NY,m,n+age*.11)
    fold=np.exp(-10*(u*u+v1*v1))*twist
    a=u+eddy*i+fold*v1
    b=v1+eddy*j-fold*u
    L=clip(field(TEX[idx],a+.5,b+.5))
    bounds=sstep((.5-np.maximum(abs(a),abs(b)))*16)*sstep((.513-np.maximum(abs(u),abs(v1)))*15)
    fine=field(NZ,2.3*m+age*.03,2.3*n+age*.12)
    if idx<3:
        dens=clip((L*3.7)**.78)
        shade=clip(L*1.16+.055-.15*(u+v1)+fine*.031)
    else:
        dens=clip((L*1.93)**.84)
        shade=clip(L*1.22+.155-.14*(u+v1))
    erosion=sstep((dens+.26*i+.18*fine+.49-1.53*age)/.47)
    dark,mid,light=map(color,PAL[pal])
    rgb=lerp(dark,mid,clip(2*shade)[:,:,None])
    rgb=lerp(rgb,light,clip(2*shade-1)[:,:,None])
    f.put(arr,rgb,bounds*dens*opacity*erosion)

def jet(f,x,y,dx,dy,width,power,phase,seed,kind=7,flip=False):
    # Local coordinates run from charge to tip. Keep the muzzle fixed as the gas rolls.
    length=hypot(dx,dy)
    ex,ey=dx/length,dy/length
    dst,X,Y=f.region(x+dx*.48,y+dy*.48,abs(dx)*.62+abs(ey)*width*.63,abs(dy)*.62+abs(ex)*width*.63)
    t=(X*ex+Y*ey)/length+.48
    cross=(Y*ex-X*ey)/width*(-1 if flip else 1)
    q=field(NX,t*.73+seed*.11-phase*.25,cross*.67+.7*seed)
    r=field(NZ,cross*.88+.61*seed,t*.91-phase*.29)
    a=cross+.055*q+.05*np.sin(8*t-3*phase+seed)*clip(t)
    b=t+.034*r
    if kind==7:
        u=.39+a*.47+.21*b
    else:
        u=.49+a*.94
    w=.945-.89*b
    tex=clip(field(TEX[kind],u,w))
    mask=sstep((.5-abs(a))*9)*sstep((1.-b)*8)*sstep((b+.055)*16)
    spine=np.exp(-((a/(.092+.12*clip(b)))**2))*clip(1.-b)**.82
    if kind==6:spine*=clip(1.-b*1.3)
    if kind==8:
        core=clip(1-((t-.42)/.48)**2-((a+.04*q)/.35)**2)
        tex=tex*.77+core*.44
    heat=clip((tex*1.02+.3*spine+.045*q)*mask)*power
    lum=clip(heat)
    alpha=clip(1.85*heat)**.83
    hot=lerp(color((163,47,13)),color((255,122,23)),clip(lum*2.15)[:,:,None])
    hot=lerp(hot,color((255,208,93)),(clip(lum*1.75-.66)**1.3)[:,:,None])
    f.put(dst,hot,alpha*.97)

def fire(f,name,k,n,x,y):
    t=k/(n-1)
    live=5 if name=='mg' else 3 if name=='sniper' else 4
    phase=k/(live-1)
    strength=([.95,1,.88,.69,.49] if live==5 else [1,.81,.39] if live==3 else [.95,1,.8,.5])[min(k,live-1)]
    haze=ease((k+.35)/live)*(1-.8*ease((t-.5)*2))
    age=.04+.845*t**1.55
    if name=='sniper':
        for side in [-1,1]:
            X=x+side*(30+29*(1-exp(-5*t)))+7*t
            Y=y-4-42*t**1.13+side*(4+10*t)
            puff(f,0 if side<0 else 2,X,Y,84+64*t,42+64*t,(.26+t*.38) if side>0 else -.14,.66*(1-t**1.5),'smoke',age,5+side,side==1,t*side)
            puff(f,3,X-side*11,Y-10,102+46*t,61+(85-side*15)*t,side*t*.6,.9*(1-.55*t),'smoke',age,2+side,side<0,-side*t)
            puff(f,5,X+side*7,Y-9,57+64*t,49+72*t,-side*(.7+t*.83),.59*(1-.65*t),'smoke',age,7,side>0)
        puff(f,3,x+t*11,y-6-45*t,75+83*t,65+82*t,.21,.66*haze,'ash',age,11)
    elif name=='world':
        puff(f,3,x+47+57*t,y-18*t,88+87*t,50+68*t,-.13,haze*.72,'smoke',age,4,False,t)
        puff(f,5,x+40+34*t,y-29*t,85+53*t,50+48*t,.25+t*.6,haze*.66,'ash',age,4)
    else:
        scale=dict(pistol=.72,rifle=1.,shotgun=1.22,mg=.92)[name]
        offset,roll,source,hand=dict(pistol=(-16,.46,3,True),rifle=(13,-.32,5,False),
                                     mg=(-4,.13,4,True),shotgun=(23,.08,3,False))[name]
        px=x+offset*t*t
        py=y-14-38*t*scale
        puff(f,source,px,py,(75+95*t)*scale,(65+66*t)*scale,roll+t*.28,.87*haze,'smoke',age,7,hand,.65*t)
        puff(f,3 if source!=3 else 5,px-7,py-6,(67+71*t)*scale,(56+53*t)*scale,-.3-t*.43,.66*haze,'ash',age,4,not hand,-.33*t)
        if name in ('shotgun','mg'):
            puff(f,4,x+9*t,y-52*t-20,70+17*t,59+93*t,.05,.78*haze,'smoke',age,6)
    if k<live:
        p=phase
        b=strength
        scale=.94+.078*sin(4.6*p+.2)-.13*p*p
        if name=='rifle':
            f.glow(x,y-4,55,51,(251,105,22),.23*b)
            for i,(ang,l,w) in enumerate([(-1.75,109,56),(.26,104,47),(2.57,87,48)]):
                a=ang+.105*sin(4.3*p+i*2.17)
                L=l*scale*(.93+.076*cos(p*5+i*4))
                jet(f,x,y,L*cos(a),L*sin(a),w*scale,b,p,i+21,7,i==2)
            jet(f,x-3,y+31,7,-74*scale,95*scale,b*.94,p,2,8)
            f.glow(x,y,16,16,(255,181,53),.61*b)
        elif name=='pistol':
            f.glow(x,y-20,41,45,(247,100,18),.22*b)
            jet(f,x,y+6,6*sin(4*p),-92*scale,103*scale,b,p,12,8)
            jet(f,x,y,4,-71*scale,78*scale,.78*b,p,7,8,True)
            f.glow(x,y-10,15,20,(255,163,39),.69*b)
        elif name=='shotgun':
            f.glow(x,y-39,64,51,(248,99,13),.28*b)
            jet(f,x,y+4,2,-142*scale,210*scale,b,p,1,6)
            jet(f,x,y+1,-11+7*sin(5*p),-113*scale,168*scale,.8*b,p,5,6,True)
            jet(f,x,y+3,3,-83*scale,64*scale,.8*b,p,5,7)
        elif name=='sniper':
            f.glow(x,y,64,19,(247,95,19),.23*b)
            for side in [-1,1]:
                jet(f,x+side*4,y,side*112*scale,-3+side*3,42*scale,b,p,12+side,7,side<0)
                jet(f,x+side*6,y,side*85*scale,side*3-1,31*scale,.74*b,p,2+side,6)
                f.glow(x+side*25,y,21,6,(255,173,54),.53*b)
        elif name=='mg':
            f.glow(x,y-54,23,64,(243,93,12),.27*b)
            jet(f,x,y,8*sin(p*4.4),-195*scale,58*scale,b,p,10)
            jet(f,x,y,-4,-133*scale,39*scale,b*.9,p,13,7,True)
            jet(f,x,y+3,4,-68*scale,66*scale,.74*b,p,5,6)
        else:
            f.glow(x+61,y,61,26,(244,98,14),.24*b)
            jet(f,x-3,y,193*scale,-3+3*sin(5*p),87*scale,b,p,1)
            jet(f,x,y,124*scale,7,81*scale,.92*b,p,12,6,True)
            jet(f,x,y,98*scale,-10,42*scale,.83*b,p,6,7,True)
    if name=='sniper':
        f.a*=1-.205*ease((t-.13)/.31)
    if name=='shotgun':
        r=rng(name)
        for j in range(15):
            a=r.uniform(-.85,.85)
            d=r.uniform(99,163)
            u=.28+.72*(1-exp(-4*t))
            X,Y=x+sin(a)*u*d,y-cos(a)*u*d+23*t*t
            w=r.uniform(.48,1.16)
            fuel=1-ease((t-r.uniform(.2,.53))/.38)
            spark(f,X,Y,sin(a)*10*(1-t),-cos(a)*10*(1-t)+3*t,w,fuel)

def smoke(f,k,n,x,y):
    t=k/(n-1)
    grow=1-exp(-11*(t+.03))
    h=76+101*grow+22*t
    w=61+34*grow+55*t
    # Hot core continues to feed the lower end before detaching.
    opacity=1.-.33*ease((t-.075)*3.55)-.25*ease((t-.5)*2)
    age=.03+.91*t**1.55
    puff(f,4,x+6+26*t*t,y-h*.45-18*t,w,h,.11+.09*t,opacity,'smoke',age,7,False,t*.8)
    puff(f,4,x-2-7*t,y-22-h*.26-37*t,w*.57,h*.77,-.06-t*.17,opacity*.63,'ash',age,11,True,-t*.9)
    puff(f,3,x+2+30*t,y-54-91*grow,53+84*t,31+77*t,-.11-t*.21,.46*opacity,'smoke',age,2,False,.4*t)
    puff(f,5,x+8+30*t,y-55-88*grow,51+65*t,38+59*t,-.6+1.8*t,.61*opacity,'smoke',age,4)
def spark(f,x,y,dx,dy,w,energy):
    if energy<=.015:return
    hot=lerp(v([242,82,12]),v([255,204,90]),sat(energy))
    f.stroke(x-dx,y-dy,x,y,w*3.73,(255,85,10),.37*energy,.09,1.1)
    f.stroke(x-dx,y-dy,x,y,w*1.52,(222,71,9),.98*energy,.14,1.,.48)
    f.stroke(x-.84*dx,y-.84*dy,x,y,w,hot,energy,.35,1.15,.51)
    f.glow(x,y,w*1.13,w*1.13,hot,energy)
def flight(f,kind,k,n,x,y):
    t=k/(n-1)
    if kind=='tracer':
        head=[119,168,209,236][k]
        length=[100,142,153,123][k]
        energy=[.91,1,.86,.55][k]
        f.stroke(head-length,y+1.23,head,y+1.23,2.18,(95,43,16),.59*energy,.03,1.02,.32)
        for width,c,a in [(6,(245,96,21),.16),(2.36,(255,105,20),.65),(1.13,(255,211,116),1.)]:
            f.stroke(head-length,y,head,y,width,c,energy*a,.015,.81,.37)
        f.glow(head-4,y,6.5,1.32,(255,215,124),.83*energy)
    else:
        dst,X,Y=f.region(x,y,120,52)
        u=(X+117)/234
        q=42*t-21
        d=Y+.158*X-9*np.exp(-((X-q)/36)**2)-4*np.sin(X*.029-1.3*t)+8-13*t
        fade=clip(np.sin(pi*clip(u)))**.76*(1-.86*t**1.8)
        fade*=np.exp(-((X-68*t+38)/108)**2)
        for off,rad,c,b in [(2,3.45,(54,51,42),.24),(-2,3.3,(232,232,206),.21),(1.1,1.14,(33,39,41),.63),(-.48,.94,(242,244,223),.68)]:
            f.put(dst,color(c),np.exp(-((d+off)/rad)**2)*b*fade)

# Drag acts along the wall. Gravity, impact time and restitution determine the vertical motion.
def arc(x,y,dx,vy,g,floor,t,drag,bounce=.31):
    h=floor-y
    root=sqrt(vy*vy+4*g*h)
    contact=(root-vy)/(2*g)
    elapsed=t
    if t<contact:
        py=y+vy*t+g*t*t
    else:
        dt=t-contact
        elapsed=contact+(t-contact)*.55
        vel=root*bounce
        for _ in range(3):
            if dt<vel/g:break
            dt-=vel/g
            vel*=bounce
        py=min(floor,floor-vel*dt+g*dt**2)
    px=x+dx*(1-exp(-drag*elapsed))/(1-exp(-drag))
    return px,py

def blast(f,mat,t,x,y):
    # The silhouette is made from the leading jet, a denser cap and independently shed eddies.
    rate=1-exp(-13*(t+.039))
    age=.035+.92*t**1.24
    u=(1-.43*ease((t-.067)/.34))*(1-.66*ease((t-.50)/.57))
    angle,scale,amount,lean,twist={
        'concrete':(-.08,1,1,-1.,.45),'rock':(.71,.98,.96,1.,-.64),'tile':(-.28,.86,.8,-.42,.7),
        'wood':(.68,.73,.54,.62,-.65),'glass':(-.14,.62,.33,-.56,.61),'vest':(.15,.79,.72,.37,.68),
        'cloth':(-.23,.63,.55,-.64,-.49),'metal':(.48,.59,.38,.68,.48)}[mat]
    P='smoke' if mat=='metal' else 'ash' if mat=='vest' else mat
    X=x+lean*(12*rate+12*t*t)*scale
    Y=y-(10*rate+24*t)*scale
    w=(102+88*rate+41*t)*scale
    issoft=mat in ('cloth','vest','metal')
    cap=3 if issoft else 0 if mat in ('concrete','tile') else 2
    puff(f,cap,X,Y,w*.78,w*.67,angle+twist*t,u*amount*.94,P,age,6,lean>0,twist*t)
    jetidx={'glass':1,'metal':3,'cloth':0,'vest':1,'wood':2,'rock':1,'concrete':1,'tile':0}[mat]
    length=.37 if mat=='glass' else .48
    puff(f,jetidx,x+lean*9*t,y+9*t,w*1.06,w*(.73 if mat=='vest' else .94),angle+.17*t,amount*(1-ease((t-.09)/length)),P,age*1.15,2,lean<0,twist*.4*t)
    if mat in ('glass','metal'):
        f.a*=(1-.91*ease((t-.05)/.43))
        return
    r=rng(mat+'wisps')
    for i in range(5 if not issoft else 3):
        a=i*2.38+angle
        d=r.uniform(23,59)*rate*scale
        px,py=X+d*cos(a),Y+d*sin(a)
        s=w*r.uniform(.25,.50)
        puff(f,r.choice([0,2,3]) if not issoft else 3,px,py,s,s*.83,a*.35+r.uniform(-.7,.7)*t,
             u*amount*r.uniform(.33,.62),P,age*r.uniform(.83,1.04),i+1,i%2==0,twist*t)
def grains(f,mat,t,x,y,count=90,scale=1.0):
    r=rng(mat+'grains')
    P=PAL['ash' if mat=='vest' else mat]
    for i in range(count):
        a=r.uniform(-pi,pi)
        m=r.uniform(39,112)*scale
        dx=m*cos(a)
        V=m*sin(a)*2.42-68*scale
        g=r.uniform(245,355)*scale
        # Entrain tiny pieces in air before they drop out.
        t0=t+.078
        tx=1-exp(-r.uniform(3.1,5.9)*t0)
        ty=(1-exp(-2.9*t0))/2.9
        px=x+dx*tx
        py=y+V*ty+g*t0*t0*.62
        w=r.uniform(.41,1.63)*scale**.38
        power=1-ease((t-r.uniform(.19,.67))/.32)
        power*=ease((234-py)/18)
        c=lerp(v(r.choice(P)),v(P[1]),r.random()*.36)
        if power>.01:
            f.stroke(px-dx*(1-tx)*.15,py-(V*(1-ty*2.9)+1.24*g*t0)*.027,px,py,w,c,.98*power,.27,1.28)
def rubble(f,mat,t,x,y):
    r=rng('ballistic'+mat)
    count={'concrete':19,'rock':17,'tile':20,'glass':25,'wood':22}[mat]
    for i in range(count):
        kind={'concrete':0,'rock':1,'tile':3,'glass':4+i%4,'wood':2}[mat]
        side=-1 if i%2 else 1
        dx=side*r.uniform(28,107)
        vy=r.uniform(-289 if mat!='glass' else -212,116)
        if i%5==0:vy=-r.uniform(199,260)
        G=r.uniform(280,363)
        floor=r.uniform(207,233)
        drag=r.uniform(1.46,3.29)
        tt=t+.119
        px,py=arc(x,y,dx,vy,G,floor,tt,drag,.21 if mat=='glass' else .36)
        bx,by=arc(x,y,dx,vy,G,floor,tt-.033,drag,.21 if mat=='glass' else .36)
        a=r.uniform(-pi,pi)+t*r.uniform(-6.,7.)
        spin=r.uniform(0,5)+t*r.uniform(3,8.5)
        flip=r.choice([True,False])
        size=r.uniform(5,17)*(1 if i<11 else .54)*(1+.31*sin(3*t))
        aspect=r.uniform(.7,1.26)
        if mat=='rock': size*=1.38
        if mat=='wood': size*=2.12; aspect*=.53
        if mat=='glass': size*=1.69 if i%4 else 1.31
        if mat=='tile': size*=1.26; aspect*=(.46 if i%3==0 else 1.19)
        w=size*(.24+.76*abs(cos(spin)))*aspect
        h=size*(.82+.18*abs(sin(spin)))
        reflect=.88+.24*cos(spin+.7)+.1*sin(a)
        alpha=1-ease((t-r.uniform(.48,.77))/.27)
        if alpha<.01:continue
        if mat=='glass':
            reflect=1.14+.39*sin(spin)
            # A bevel catches a line of light even as the face turns edge-on.
            ex,ey=cos(a+1.54)*h*.39,sin(a+1.54)*h*.39
            f.stroke(px-ex,py-ey,px+ex,py+ey,.84,(203,229,224),alpha*.84,.83)
        speed=hypot(px-bx,py-by)
        if speed>1.4:
            f.stroke(bx,by,px,py,min(w,h)*.31,PAL[mat][1],.34*alpha,.07)
        f.image(DEBRIS[kind],px,py,w,h,degrees(a),alpha,reflect,flip)

def threads(f,mat,t,x,y):
    r=rng('fibres'+mat)
    for i in range(20 if mat=='cloth' else 14):
        a=r.uniform(-pi,pi)
        dist=r.uniform(46,108)
        drift=dist*(1-exp(-4*(t+.097)))
        h=r.uniform(5,22) if mat=='cloth' else r.uniform(3,14)
        bend=r.uniform(-2,2)
        spin=a+r.uniform(-4.2,4.2)*t
        px=x+cos(a)*drift+9*t*t
        py=y+sin(a)*drift*.8+44*t*t
        prev=(px,py)
        c=r.choice([(207,186,146),(247,219,175),(75,68,58),(118,112,100)] if mat=='cloth' else [(71,72,68),(35,38,39),(192,167,117)])
        w=r.uniform(.42,.94)
        power=1-ease((t-r.uniform(.31,.78))/.27)
        for j in range(1,6):
            angle=spin+bend*sin(j*.86+t)
            curr=(prev[0]+h*.2*cos(angle),prev[1]+h*.2*sin(angle))
            f.stroke(*prev,*curr,w,c,power,.92)
            prev=curr

def sparks(f,mat,t,x,y):
    r=rng(mat+'spray')
    count={'metal':29,'helmet':19,'vest':2,'knife':3}[mat]
    for i in range(count):
        side=1 if mat=='helmet' or mat=='knife' or i%3 else -1
        if mat=='metal':
            dx=side*r.uniform(30,124 if side>0 else 101)
            vy=r.uniform(-291,137)
        if mat=='helmet':
            dx=r.uniform(72,153)
            vy=r.uniform(-285,-59)
        if mat=='knife':
            dx=[112,74,99][i]; vy=[-188,-267,-65][i]
        if mat=='vest':
            dx=[-73,88][i]; vy=[-202,-129][i]
        floor=r.uniform(190,233)
        drag=r.uniform(2.1,3.6)
        g=r.uniform(271,338)
        start=t+.099
        trail=r.uniform(.034,.145)
        restitution=r.uniform(.42,.67)
        px,py=arc(x,y,dx,vy,g,floor,start,drag,restitution)
        bx,by=arc(x,y,dx,vy,g,floor,max(0,start-trail),drag,restitution)
        w=r.uniform(.48,1.29) if mat!='vest' else 1.07
        energy=(1-.36*t)*(1-ease((t-r.uniform(.33,.81))/.34))
        if mat=='vest':energy*=1-ease((t-.17)/.43)
        spark(f,px,py,px-bx,py-by,w,energy)
    if mat in ('metal','helmet'):
        dust=rng('spatter'+mat)
        for j in range(43):
            angle=dust.uniform(-1.08,.27) if mat=='helmet' else dust.uniform(-pi,pi)
            length=dust.uniform(19,102)*(1-exp(-4.8*(t+.101)))
            power=1-ease((t-dust.uniform(.0,.32))/.29)
            px=x+length*cos(angle)
            py=y+length*sin(angle)+86*t*t
            spark(f,px,py,3.6*cos(angle),3.6*sin(angle)+6*t,dust.uniform(.36,.75),power*.89)
    if mat!='vest':
        f.glow(x,y,24,17,(250,118,32),.35*(1-ease(t*3)))
def helmet(f,t,x,y):
    r=rng(381)
    k=1-exp(-7.3*(t+.058))
    for i in range(22):
        a=i*.285+r.uniform(-.11,.11)
        d=r.uniform(61,81)*k
        w=(28+34*k)*r.uniform(.58,1.31)
        px=x+d*cos(a)+13*t
        py=y+d*sin(a)*.68-18*t+9*cos(2*a)
        puff(f,r.choice([0,2,3]),px,py,w,w*.68,a+1.44,(.55+.31*cos(3*a))*(1-.68*t),'ash',.02+.9*t,2+i,i%2==1)
    puff(f,1,x,y,93*k,86*k,.07,.87*(1-ease(t*2)),'smoke',t,3)
    sparks(f,'helmet',t,x,y)
def scratch(f,t,x,y):
    end=.69+.31*ease(t*4)
    r=rng(743)
    for i in range(18):
        u=i/17
        X=x+(u-.5)*113+r.uniform(-2,2)
        Y=y-(u-.5)*56+r.uniform(-1,1)
        size=r.uniform(15,30)+37*t
        amt=ease((end+.1-u)*8)*(1-.78*ease(t))
        puff(f,r.choice([0,1,2]),X+7*t,Y-19*t+sin(i)*10*t,size,size*.84,-.52,.74*amt,'concrete',.065+.86*t+.07*(1-u),i,i%2==0)
    f.stroke(x-55,y+27,x+(end-.5)*113,y-(end-.5)*56,1.17,(245,226,185),.9*(1-ease(t*1.5)),.61)
    f.a*=1-.38*ease((t-.08)/.38)
    sparks(f,'knife',t,x+3,y-6)

def ring(f,x,y,radius,alpha,seed):
    if radius<=0:return
    d,X,Y=f.region(x,y,radius+10,(radius+10)*.31+4)
    z=Y/.298
    a=np.arctan2(z,X)
    off=np.hypot(X,z)-radius
    off+=.71*np.sin(5*a+seed)+.43*np.cos(15*a+.3)+.34*np.sin(24*a+seed)+.28*np.sin(X*.82+z*.45)
    # Broken reflections at grazing angles, cool lower rim, bright upper lip.
    v1=.53+.21*np.cos(2.4*a)+.18*np.sin(11*a+.8)+.12*np.sin(a*37)
    f.put(d,color((31,48,51)),np.exp(-((off+1.4)/2.85)**2)*.81*alpha)
    f.put(d,color((217,239,235)),np.exp(-((off-1.2)/1.64)**2)*alpha*v1*1.52)
    f.put(d,color((151,192,198)),np.exp(-((off+4.3)/2.11)**2)*alpha*.59*v1)
def fountain(f,t,x,y,water):
    age=.03+.93*t
    up=1-exp(-9*(t+.064))
    if water:
        radius=99*(1-exp(-2.45*(t+.079)))+12*t
        ring(f,x,y,radius,1-.69*t*t,1)
        ring(f,x+1,y,radius*.73,.76*(1-.87*t),3)
        ring(f,x-2,y,radius*.43,.6*(1-.85*t),6)
        f.glow(x,y,34*up,6,(195,227,226),.63*(1-ease(t*1.4)))
        h=155*up*(1-ease((t-.18)/.47))
        crown=66*(1-ease((t-.11)/.47))
        f.image(DEBRIS[9],x,y-crown*.39,80+70*t,crown,0,.93*(1-ease(t*1.82)),v([.88,.97,1.]))
        f.image(DEBRIS[8],x-4*t,y-h*.5,61+47*t,h,-2,.97*(1-ease(t*1.79)),v([.91,1,1.03]))
        puff(f,1,x-1,y-12,69+56*t,42+54*t,-.11,.34*(1-ease(t*2.2)),'glass',age,5)
    else:
        f.glow(x,y,43*up,9,(78,51,31),.58*(1-ease((t-.18)/.74)))
        h=160*up*(1-ease((t-.14)/.58))
        w=79+27*t
        f.image(DEBRIS[10],x+5,y-h*.49,w,h,-4,.94*(1-ease((t-.18)/.66)))
        puff(f,2,x+8+11*t,y-25-h*.44,43+45*t,54+h*.76,-.22,.78*(1-ease((t-.16)/.64)),'sand',age,5)
        puff(f,0,x+3,y-15-14*t,91+94*t,54+37*t,.05,.69*(1-.65*t),'sand',age,2)
        puff(f,3,x+13*t,y-11-41*t,109+92*t,65+85*t,.08,.52*(1-.52*t),'sand',age,7)
        f.a*=1-.18*ease((t-.088)/.12)
    r=rng('spring'+str(water))
    for i in range(69 if water else 315):
        tiny=i>31 if water else i>57
        lag=r.uniform(-.029,.163) if i%3 else 0
        u=t+.119-lag
        dx=r.uniform(-89,90)
        if not water:dx=dx*.76+10
        vy=r.uniform(-670,-171)
        if abs(dx)>54:vy*=.69
        g=r.uniform(680,806)
        skew=r.uniform(-.75,.75)
        w=r.uniform(1.13,2.89) if water else r.uniform(.76,1.86)
        if tiny:w*=.53
        c=r.choice([(86,59,37),(232,193,138),(191,139,75),(255,222,179)])
        if u<=0:continue
        floor=y+skew*24
        px=x+dx*(1-exp(-2.6*u))
        py=y+vy*u+g*u*u+skew*15
        vel=vy+2*g*u
        if py>=floor and vel>0: continue
        a=(1-ease((u-.76)/.29))*min(1,u*22)
        if water:
            sx,sy=dx*.047*exp(-2.6*u),vel*.014
            f.stroke(px-sx,py-sy,px,py,w*1.08,(32,47,55),.86*a,.42)
            f.stroke(px-sx-.47*w,py-sy-.4*w,px-.25*w,py-.63*w,w*.7,(206,233,233),.98*a,.33)
            if not tiny:f.glow(px+w*.48,py+w*.38,w*.52,w*.6,(223,237,239),.88*a)
        else:
            f.stroke(px-dx*.036*exp(-2.6*u),py-vel*.009,px,py,w,c,.99*a,.23)
    if not water:
        for i in range(52):
            dx=r.uniform(-92,100)
            dy=r.uniform(-24,25)
            u=1-exp(-4*(t+.057))
            w=r.uniform(.44,1.74)
            c=r.choice(PAL['sand'])
            f.glow(x+dx*u,y+dy*u,w,w*.58,c,.95*(1-ease((t-.52)/.52)))

def effect(f,name,k,n,x,y):
    t=k/(n-1)
    mat=name.split('-')[-1]
    if name.startswith('fire-'):fire(f,mat,k,n,x,y)
    elif name=='gun-smoke':smoke(f,k,n,x,y)
    elif name in ('tracer','air-crack'):flight(f,name,k,n,x,y)
    elif name=='knife-wall':scratch(f,t,x,y)
    elif name=='holes':hole(f,k)
    elif name=='glass-crack':fracture(f,k)
    elif mat=='helmet':helmet(f,t,x,y)
    elif mat in ('water','sand'):fountain(f,t,x,y,mat=='water')
    else:
        if mat in ('wood','glass','rock'):
            # A low, cool shadow at the mouth survives the first mip on sunlit masonry.
            shadow=1-ease((t-.065)/.4)
            hue={'wood':(54,32,16),'glass':(32,50,53),'rock':(75,34,25)}[mat]
            f.glow(x,y+4,19+18*t,16+17*t,hue,.5*shadow)
        blast(f,mat,t,x,y)
        if mat in ('concrete','rock','tile','wood'):
            f.a*=1-.20*ease((t-.093)/.115)
        if mat in ('vest','cloth'):
            grains(f,mat,t,x,y,43,.76)
            threads(f,mat,t,x,y)
        if mat in ('vest','metal'):sparks(f,mat,t,x,y)
        if mat in ('wood','tile','glass','rock','concrete'):
            grains(f,mat,t,x,y,146 if mat!='glass' else 79)
            rubble(f,mat,t,x,y)

def crackpath(r,p,q,width,roughness=.07):
    # Recursive fracture, with the largest changes of direction at the largest scale.
    x,y=p
    u,vv=q
    d=hypot(x-u,y-vv)
    if d<width: return [p,q]
    a=r.uniform(-roughness,roughness)
    b=r.uniform(.33,.67)
    mid=(x+(u-x)*b-(vv-y)*a,y+(vv-y)*b+(u-x)*a)
    return crackpath(r,p,mid,width,roughness)[:-1]+crackpath(r,mid,q,width,roughness)

def glass_lines(f,step,seed=1,wire=True):
    r=rng('fracture'+str(seed))
    # Aged wire inside the glass. Only expose the mesh in disturbed glass.
    if wire:
        dst,X,Y=f.region(128,128,122,122)
        dist=np.hypot(X,Y)
        spot=field(NX,X/190+.5,Y/190+.6)
        mask=sstep((116-dist+spot*8)/37)*sstep((step*1.23-dist+spot*4)/23)
        for sign in [1,-1]:
            z=X+.81*sign*Y+9+1.1*np.sin(.14*Y)+spot*.39
            a=z-30*np.rint(z/30)
            f.put(dst,color((30,36,35)),np.exp(-(a/.74)**2)*mask*.61)
            f.put(dst,color((182,183,165)),np.exp(-((a-.84)/.54)**2)*mask*.43)
    s=5 if wire else 3
    size=s*256
    dark=Image.new('L',(size,size))
    bright=Image.new('L',(size,size))
    faces=Image.new('L',(size,size))
    ink=ImageDraw.Draw(dark)
    gleam=ImageDraw.Draw(bright)
    facet=ImageDraw.Draw(faces)
    def stroke(path,width,alpha,start=0,stop=1):
        # Reveal existing edges along the distance travelled by this particular stress front.
        side=r.choice([-1,1])
        for j,(p,q) in enumerate(zip(path,path[1:])):
            t=(j+.5)/(len(path)-1)
            shade=alpha*r.uniform(.53,1.)
            w=width*(1-.52*t)*r.uniform(.72,1.33)
            x0,y0,x1,y1=[round(z*s) for z in (*p,*q)]
            d=hypot(x1-x0,y1-y0)+.01
            dx=round(side*w*s*(y1-y0)/d*.88)
            dy=round(side*w*s*(x0-x1)/d*.88)
            cutoff=lerp(start,stop,(j+1)/(len(path)-1))
            if cutoff<=step:
                ink.line((x0+dx,y0+dy,x1+dx,y1+dy),round(218*shade),max(1,round(w*s*1.36)))
                gleam.line((x0,y0,x1,y1),round(252*shade),max(1,round(w*s)))
    nr=19 if wire else 11
    def at(theta,d):
        return (128+cos(theta)*d,128+sin(theta)*d)
    arms=[]
    for i in range(nr):
        a=(i+r.uniform(-.35,.35))*2*pi/nr
        end=r.uniform(73,118) if i%3 else r.uniform(47,86)
        speed=r.uniform(.85,1.19)
        points=[]
        for m,d in enumerate([9,18,29,44,64,87,119]):
            rr=min(d*r.uniform(.86,1.13),end)
            if m==6:rr=end
            points.append(at(a+r.uniform(-.069,.069),rr))
            if rr==end: break
        arms.append((points,speed))
        width=r.uniform(.58,1.36)
        for j,(p,q) in enumerate(zip(points,points[1:])):
            rp,rq=[hypot(xx-128,yy-128)*speed for xx,yy in [p,q]]
            curve=crackpath(r,p,q,3.4,.069)
            stroke(curve,width*(1-j*.092),1,rp,rq)
            if r.random()<.67:
                e=curve[len(curve)//2]
                angle=a+r.choice([-1,1])*r.uniform(.23,.86)
                L=r.uniform(7,29)
                branch=(e[0]+L*cos(angle),e[1]+L*sin(angle))
                if hypot(branch[0]-128,branch[1]-128)<117:
                    stroke(crackpath(r,e,branch,2.35),width*.61,.91,(rp+rq)*.5,(rp+rq)*.5+L*1.17)
            if j<4:
                U=r.choice([-1,1])*r.uniform(.2,2.3)
                middle=(p[0]+(q[0]-p[0])*.66+U,p[1]+(q[1]-p[1])*.66-U)
                shade=r.randint(32,117)
                if rq<=step: facet.polygon([(int(xx*s),int(yy*s)) for xx,yy in curve+[middle]],shade)
    if wire:
        for i,(ar,sp) in enumerate(arms):
            ar2,sp2=arms[i-1]
            for j in range(1,min(len(ar),len(ar2),6)):
                if r.random()>[0,.89,.84,.68,.43,.25][j]: continue
                p,q=ar[j],ar2[j]
                time=max(hypot(p[0]-128,p[1]-128)*sp,hypot(q[0]-128,q[1]-128)*sp2)
                stroke(crackpath(r,p,q,2.7,.116),.65,.98,time,time+9)
        for i in range(235):
            a=r.uniform(0,2*pi)
            d=min(53,11+r.expovariate(.117))
            p,q=at(a,d),at(a+r.uniform(-.28,.29),d+r.uniform(1,8))
            stroke(crackpath(r,p,q,2.4,.15),.53,.91,d,d+5)
    for im,c in [(dark,(20,40,43)),(faces,(173,211,210)),(bright,(221,239,232))]:
        mask=np.asarray(im.resize((f.s*256,f.s*256),Image.Resampling.LANCZOS),'f')/255
        f.put(f.a,color(c),mask)
def fracture(f,k):
    glass_lines(f,[19,36,51,65,78,91,105,148][k])
    f.image(DECALS[12],128,128,93,93)
def hole(f,k):
    widths=[234,209,215,200,223,193,221,218,197,213,218,190,164,167,209,202]
    w=widths[k]
    r=rng('mark'+str(k))
    if k in (12,13):
        glass_lines(f,150,k,False)
    elif k<4 or k in (10,11,14,15):
        for i in range(10 if k in (14,15) else 6):
            a=r.uniform(-pi,pi)
            d=r.uniform(72,118)
            p=(128+31*cos(a),128+31*sin(a))
            q=(128+d*cos(a),128+d*sin(a))
            curve=crackpath(r,p,q,6,.13)
            for j,((x0,y0),(x1,y1)) in enumerate(zip(curve,curve[1:])):
                width=1.29-1.1*j/len(curve)
                f.stroke(x0,y0+1,x1,y1+1,width*.67,(223,198,158),.61,.93)
                f.stroke(x0,y0,x1,y1,width,(42,31,26),.87,.91)
    f.image(DECALS[k],128,128,w,w)

def render(name):
    d=manifest[name]
    dim=d['width']
    sheet=Image.new('RGBA',(dim*4,dim*d['rows']))
    x,y=[j*256 for j in d['anchor']]
    for k in range(d['frames']):
        f=Frame(dim)
        effect(f,name,k,d['frames'],x,y)
        sprite=f.finish()
        assert sprite.getbbox(), (name,k,'empty')
        sheet.paste(sprite,(k%4*dim,k//4*dim))
    if d['frames']%4:
        # Empty tail cells have zero coverage but continue the colours of adjacent tiles.
        data=np.array(sheet)
        end=(d['frames']%4)*dim
        pad=data[-dim:,end:,:3]
        rows,cols=np.ogrid[:dim,:pad.shape[1]]
        pad[:]=np.where((rows<cols)[:,:,None],data[-dim-1,end:,:3][None,:,:],data[-dim:,end-1,:3][:,None,:])
        sheet=Image.fromarray(data)
    sheet.save(OUT/d['file'],compress_level=6)
    print(name,flush=True)

# Four exposures in reading order for each contact strip. Use a double-width strip for wired glass.
MOMENTS=[
 (0,1,3,4),(0,2,3,4),(0,1,3,4),(0,2,5,8),(0,2,4,5),(0,2,3,4),
 (0,2,5,8),(0,1,2,3),(0,1,2,4),
 (0,1,4,7),(0,2,4,7),(0,1,3,5),(0,2,4,6),(0,2,4,7),(0,1,4,7),
 (0,2,4,6),(0,1,3,6),(0,1,3,5),(0,1,3,5),(0,1,3,5),(0,1,3,5),
 (0,5,7,12),(0,2,4,7)]
POSTERS=dict(zip(manifest,[1,0,1,1,1,1,4,2,1,2,2,1,2,3,2,3,1,1,1,1,1,0,7]))
def data_uri(data,mime):
    return 'data:image/'+mime+';base64,'+base64.b64encode(data).decode('ascii')
def deliver():
    (OUT/'effects.json').write_text(json.dumps(manifest,indent=2)+'\n')
    size=210
    gap=4
    strip=4*size+gap*3
    margin=16
    width=2*strip+margin
    height=11*(size+margin)+2*size+gap
    board=Image.new('RGB',(width+2*margin,height+2*margin),(21,22,21))
    embedded={}
    for i,(name,d) in enumerate(manifest.items()):
        data=(OUT/d['file']).read_bytes()
        embedded[name]=data_uri(data,'png')
        sheet=Image.open(io.BytesIO(data))
        dim=d['width']
        assert sheet.mode=='RGBA' and sheet.size==(dim*4,dim*d['rows'])
        for k in range(4*d['rows']):
            u,w=k%4*dim,k//4*dim
            fr=sheet.crop((u,w,u+dim,w+dim))
            bb=fr.getchannel('A').getbbox()
            if k>=d['frames']:
                assert bb is None
                continue
            assert bb and min(bb[0],bb[1],dim-bb[2],dim-bb[3])>=6,(name,k,bb)
            if k not in MOMENTS[i]:continue
            col=MOMENTS[i].index(k)
            n=size if i<22 else size*2+gap
            pitch=n+gap if i<22 else n+(width-4*n)//3
            pos=margin+(i%2)*(strip+margin)+col*pitch,margin+(i//2)*(size+margin)
            bg=Image.new('RGB',(n,n),(47,49,48) if col%2==0 else (51,53,52))
            shot=fr.resize((n,n),Image.Resampling.LANCZOS)
            bg.paste(shot,(0,0),shot)
            board.paste(bg,pos)
    board.save(OUT/'sheet.jpg',quality=95,subsampling=0)
    backdrop=io.BytesIO()
    Image.open(ART/'range.png').convert('RGB').save(backdrop,'JPEG',quality=90,subsampling=0)
    template=(ART/'preview.html').read_text()
    for k,content in [('MANIFEST',manifest),('POSTERS',POSTERS),('BACKGROUND',data_uri(backdrop.getvalue(),'jpeg')),('SHEETS',embedded)]:
        template=template.replace('__'+k+'__',json.dumps(content,separators=(',',':')))
    (OUT/'preview.html').write_text(template)
    (OUT/'notes.md').write_text((ART/'notes.md').read_text())
    print('Checked',len(manifest),'sheets and',sum(d['frames'] for d in manifest.values()),'live frames.')
if __name__=='__main__':
    for name in manifest:
        render(name)
    deliver()
