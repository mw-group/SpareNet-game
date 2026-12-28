"""Repaint the ten body effects from two ink sheets. Run with python3 make.py.
No downloads. Supply one or more effect names for partial proofs, or 'proof',
'preview', 'movie' to rebuild only that part of the presentation.
"""
from pathlib import Path
import math, os, sys, json, subprocess
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
OUT, WORK = Path('out'), Path('work')
for folder in (OUT,WORK): folder.mkdir(exist_ok=True)
F=np.float32
pi=math.pi
rng=np.random.default_rng
SQUARE=(256,256)
WIDE=(512,256)
LARGE=(512,512)
# pivot measured from the top left. Size describes the whole quad, including clear space.
effects={}
def spec(name, n, sec, dims, pivot, metres, facing='camera'):
    w,h=dims
    effects[name]=dict(file=name+'.png',columns=4,rows=(n+3)//4,frames=n,width=w,height=h,
                       seconds=sec,loop=False,anchor=list(pivot),size=metres,faces=facing,blend='normal')
spec('step-dust',8,.45,SQUARE,(.54,.75),1.16)
spec('roll-dust',10,.6,WIDE,(.15,.75),3.5)
spec('land',10,.6,WIDE,(.5,.70),3.35)
spec('slam',16,1.2,LARGE,(.5,.84),6.7)
spec('ground-crack',8,.4,SQUARE,(.488,.516),3.8,'ground')
spec('death',16,1.6,LARGE,(.5,.86),2.55)
spec('weight-taken',12,.8,WIDE,(.5,.5),5.2)
spec('drink',12,1,SQUARE,(.49,.82),.82)
spec('lamp-lit',12,1.4,SQUARE,(.5,.5),2.1)
spec('boss-rise',16,2,LARGE,(.5,.86),6.8)
MOMENTS=[[0,1,3,5],[0,2,4,7],[0,2,4,7],[1,4,7,11],[0,1,3,7],
         [0,4,8,11],[0,3,6,9],[1,4,6,8],[1,4,7,11],[1,4,7,11]]

def sat(x):
    if np.isscalar(x): return max(0.,min(1.,x))
    return np.clip(x,0,1)
def sm(x):
    x=sat(x)
    return x*x*(3-2*x)
def ramp(a,b,x): return sm((x-a)/(b-a))
def out(x,p=2): return 1-(1-sat(x))**p
def fgrid(h,w):
    return np.mgrid[:h,:w].astype(F)+.5
def noise(w,h,period,seed,aspect=1):
    r=rng(seed)
    z=r.normal(0,1,(max(2,round(h/period/aspect)),max(2,round(w/period)))).astype(F)
    return np.asarray(Image.fromarray(z).resize((w,h),Image.Resampling.BICUBIC))
def fbm(w,h,seed,p=32,aspect=1):
    return sum(amp*noise(w,h,max(1,p/(2**i)),seed+i*19,aspect)
               for i,amp in enumerate((.56,.40,.32,.25,.18,.13)))
def interp(a,x,y):
    """Bilinear read at float array indices, clamping to the last sample."""
    h,w=a.shape[:2]
    x=np.clip(x,0,w-1.001).astype(F)
    y=np.clip(y,0,h-1.001).astype(F)
    ix=x.astype(np.int32); iy=y.astype(np.int32)
    dx=x-ix.astype(F); dy=y-iy.astype(F)
    return ((1-dy)*((1-dx)*a[iy,ix]+dx*a[iy,ix+1])+
            dy*((1-dx)*a[iy+1,ix]+dx*a[iy+1,ix+1]))

# Dark pixels are pigment, white pixels are holes. Trim only the substrate noise.
@lru_cache(None)
def scans(i):
    return Image.open('paint/'+('marks.png','tall.png')[i]).convert('L')
boxes=dict(puff=(0,3,115,413,379), gust=(0,418,6,837,398),steam=(0,901,8,1205,411),
    dry=(0,7,395,352,855),curl=(0,448,411,806,857), spurt=(0,849,413,1244,856),
    drag=(0,4,989,416,1146),wash=(0,421,884,815,1247),rock=(0,991,931,1182,1090),
    chip=(0,854,1044,1011,1167),robe=(1,13,35,431,929),wave=(1,453,14,1016,1005),
    crag=(1,1020,14,1525,990))
@lru_cache(None)
def mark(key):
    i,*box=boxes[key]
    m=np.asarray(scans(i).crop(box),dtype=F)
    # Isolate two individual stones from the scatter in the scan.
    if key in ('rock','chip'):
        mask=Image.new('L',(m.shape[1],m.shape[0]))
        pts=[(0,139),(68,63),(178,0),(190,1),(164,118),(70,158),(6,147)] if key=='rock' else [(0,121),(0,88),(76,0),(112,0),(156,60),(150,85),(60,122)]
        ImageDraw.Draw(mask).polygon(pts,255)
        m=np.where(np.asarray(mask)>0,m,255)
    a=sat((247-m)/236)
    a[:2,:]=a[-2:,:]=a[:,:2]=a[:,-2:]=0
    return a
@lru_cache(120)
def mip(key,level):
    a=mark(key)
    if level<1:return a
    return np.asarray(Image.fromarray(a).resize(tuple(max(3,d>>level) for d in a.shape[::-1]),Image.Resampling.LANCZOS)).clip(0,1)
@lru_cache(60)
def paper(seed):
    return fbm(256,256,seed,34),fbm(256,256,seed+77,19)
# Palettes give the darkest stain and unpainted rim. Grey earth against both values of stone.
INK=((13,13,14),(177,171,155))
SOOT=((23,22,21),(232,226,207))
EARTH=((48,44,40),(240,233,217))
CHALK=((96,89,79),(249,244,227))
PALE=((177,169,150),(251,246,227))
SHALE=((15,15,16),(190,189,181))
def tint(pal,value):
    return np.array(pal[1],F)+(np.array(pal[0],F)-np.array(pal[1],F))*value[...,None]

class Paint:
    def __init__(self,w,h):
        self.w=w;self.h=h
        self.a=np.zeros((h,w,4),F)
    def put(self,x,y,alpha,rgb):
        if alpha.size==0: return
        h,w=alpha.shape
        dst=self.a[y:y+h,x:x+w]
        a=sat(alpha)[...,None]
        dst*=1-a
        dst[:,:,:3]+=rgb*a
        dst[:,:,3:]+=a
    def box(self,x0,y0,x1,y1):
        x0,y0=max(0,math.floor(x0)),max(0,math.floor(y0))
        x1,y1=min(self.w,math.ceil(x1)),min(self.h,math.ceil(y1))
        y,x=fgrid(max(0,y1-y0),max(0,x1-x0))
        return x0,y0,x+x0,y+y0
    def dab(self,key,x,y,w,h,opacity=1,pal=EARTH,*,pivot=(.5,.5),angle=0,mirror=False,
            seed=3,warp=0,bend=0,erode=0,holes=0,reverse=False):
        if opacity<.003 or w<1 or h<1 or erode>=1:return
        cs=math.cos(angle); sn=math.sin(angle)
        xx=(np.array([0,1,0,1])-pivot[0])*w
        yy=(np.array([0,0,1,1])-pivot[1])*h
        rx=x+xx*cs-yy*sn; ry=y+xx*sn+yy*cs
        pad=abs(bend)+min(w,h)*warp*3+1
        x0,y0,X,Y=self.box(min(rx)-pad,min(ry)-pad,max(rx)+pad,max(ry)+pad)
        if not X.size:return
        u=((X-x)*cs+(Y-y)*sn)/w+pivot[0]
        v=((Y-y)*cs-(X-x)*sn)/h+pivot[1]
        if bend:u=u-bend/w*np.sin(v*pi)
        if mirror:u=1-u
        if reverse:v=1-v
        if warp or erode or holes:
            a,b=paper(seed)
            n=interp(a,u*255,v*255)
            k=interp(b,u*255,v*255)
            u=u+warp*min(h/w,1)*n
            v=v+warp*min(w/h,1)*k
        mh,mw=mark(key).shape
        level=max(0,int(math.log2(max(1,min(mw/w,mh/h))))-1)
        m=mip(key,level)
        d=interp(m,u*(m.shape[1]-1),v*(m.shape[0]-1))
        d=np.where((u>0)&(u<1)&(v>0)&(v<1),d,0)
        if key=='steam': d=sat(d*2.4)
        # Pale fibres and broken tide lines around the denser pigment.
        if key=='drag':
            d=d*ramp(.008,.225,u+.032*np.sin(v*18))
        mass=sat(d*4.7)
        alpha=(mass*.43+np.sqrt(d)*.57)*opacity
        if erode or holes:
            strength=.31+.32*d+.16*n+.10*k
            alpha*=ramp(-.17,.16,strength-holes-erode*.91)*(1-ramp(.62,1,erode))
        col=tint(pal,sat(d*1.24)**.82)
        self.put(x0,y0,alpha,col)
    def spot(self,x,y,rx,ry,color,op=1,angle=0,soft=.25):
        if op<.005 or min(rx,ry)<.08: return
        cs,sn=math.cos(angle),math.sin(angle)
        sx=abs(rx*cs)+abs(ry*sn)+1; sy=abs(ry*cs)+abs(rx*sn)+1
        x0,y0,X,Y=self.box(x-sx,y-sy,x+sx,y+sy)
        u=((X-x)*cs+(Y-y)*sn)/rx
        v=((Y-y)*cs-(X-x)*sn)/ry
        edge=max(.55/min(rx,ry),soft)
        self.put(x0,y0,ramp(1+min(.4,edge*.3),1-edge,np.sqrt(u*u+v*v))*op,np.array(color,F))
    def rgba(self):
        h,w=self.h,self.w
        img=self.a
        y,x=fgrid(h,w)
        safe=ramp(6,13,np.minimum(np.minimum(x,w-x),np.minimum(y,h-y)))
        a=np.rint(255*sat(img[:,:,3])*safe).astype('uint8')
        rgb=np.clip(img[:,:,:3]/np.maximum(.000001,img[:,:,3:])+.5,0,255).astype('uint8')
        return Image.fromarray(np.dstack((bleed(rgb,a),a)))

def bleed(rgb,a):
    """Propagate unassociated RGB per cell. Jump flood, then refine the first texels."""
    h,w=a.shape
    if not a.any():return rgb
    yy,xx=np.indices(a.shape,dtype=np.int32)
    Y=np.where(a,yy,-5000); X=np.where(a,xx,-5000)
    best=(yy-Y)**2+(xx-X)**2
    s=max(h,w)//2
    while s:
        for dy,dx in ((s,0),(-s,0),(0,s),(0,-s),(s,s),(s,-s),(-s,s),(-s,-s)):
            sl=np.s_[max(0,dy):h+min(0,dy),max(0,dx):w+min(0,dx)]
            src=np.s_[max(0,-dy):h-max(0,dy),max(0,-dx):w-max(0,dx)]
            d=(yy[sl]-Y[src])**2+(xx[sl]-X[src])**2
            closer=d<best[sl]
            np.copyto(X[sl],X[src],where=closer)
            np.copyto(Y[sl],Y[src],where=closer)
            np.minimum(best[sl],d,out=best[sl])
        s//=2
    return rgb[Y,X]

def gravel(c,seed,num,t,origin,reach,height,base,scale=1,direction=0,stones=0):
    """Each fragment keeps its own weight, spin and landing time. Low, damped rebound."""
    r=rng(seed)
    for i in range(num):
        sign=direction or r.choice([-1,1])
        rad=r.uniform(.45,2.1)*scale
        isrock=i<stones
        if isrock: rad=r.uniform(3.3,9.1)*scale
        dx=r.uniform(.16,.99)*sign*reach
        dz=r.uniform(-1.,1.)
        peak=height*r.uniform(.15,.94)**1.30*(1-.25*abs(dz))
        life=.26+.53*math.sqrt(peak/height)+r.uniform(-.045,.095)
        u=(t+(.085 if isrock else .045))/life
        floor=base+dz*reach*.102
        vx=sat(u)
        x=origin+dx*(vx*.86+sat((u-1)*4)*.09)+r.uniform(-.06,.06)*reach
        y=floor-peak*(4*vx*(1-vx)+.052*max(0,1-((u-1.135)/.135)**2))
        op=r.uniform(.57,1)*(1-ramp(.86,1.40,u))*(1-ramp(.72,.98,t))
        spin=r.uniform(-2,2)+min(u,1.2)*r.uniform(-4,4)
        if isrock and rad>1.5:
            c.spot(x,floor+rad*.4,rad*1.37,rad*.28,(41,36,32),op*.35,.0,.85)
            c.dab('rock' if i%3 else 'chip',x,y,rad*2.9,rad*r.uniform(1.42,2.28),op,SHALE,angle=spin)
        else:
            shade=r.choice([24,43,76,211])
            c.spot(x,y,rad,rad*r.uniform(.42,1),[shade,shade-2,shade-4],op,spin)

def step_dust(c,t):
    u=out(t,2.3); f=1-ramp(.12,.99,t)
    s=.82+.23*out(t*4.7)
    c.dab('drag',126-20*u,193,89+38*u,12+3*u,.72*f,INK,mirror=True,erode=.21+t,warp=.08,seed=10)
    c.dab('puff',116-30*u,194,148*s,(69+12*u)*s,1,SOOT,pivot=(.5,.91),mirror=True,seed=11,
          warp=.018+.047*u,bend=-12*u,erode=t**1.13)
    c.dab('gust',132-31*u,190,97*s,(41+17*u)*s,.89,PALE,pivot=(.5,.94),seed=12,
          warp=.04,bend=9*u,erode=t**1.2)
    c.dab('puff',157+22*u,193,76*s,28*s,.89,EARTH,pivot=(.5,.87),seed=13,warp=.05,erode=t)
    gravel(c,82,31,t,132,95,39,191,.9)
    gravel(c,7,13,t,115,90,54,192,.78,-1)

def roll_dust(c,t):
    # The foot of each cloud moves with the roll, then is overtaken by the next.
    u=out(t,1.65); head=133+324*u
    c.dab('drag',(head+26)/2+13,195,head-22,24,.86,INK,mirror=True,seed=3,warp=.028,erode=t**2)
    c.dab('drag',head-53,188,126,22,.74,CHALK,mirror=True,seed=9,erode=t**3)
    for j,(start,w,h,drift,key) in enumerate([(-.22,149,86,32,'puff'),(-.09,123,59,4,'gust'),
            (.04,155,94,25,'puff'),(.18,175,66,24,'gust'),(.32,145,75,29,'puff'),(.48,133,48,13,'gust')]):
        age=t-start
        if age<=0:continue
        p=out(age/.41)
        x=72+331*out((start+.18)/1.17,1.45)+p*drift
        c.dab(key,x,194-j%3*4+3*math.sin(3*j),w*(.65+.35*p),h*(.51+.49*p)*(.84+.27*np.cos(j*2.5)),
              .94*ramp(0,.16,age),EARTH if j%2==0 else CHALK,pivot=(.5,.9),mirror=True,
              seed=26+j,warp=.028+.046*p,bend=-17*p,erode=sat((age/(1-start))**1.4))
    c.dab('spurt',head-44,193,129,54,.83,SOOT,pivot=(.5,.94),mirror=True,seed=18,warp=.038,erode=t**1.8)
    c.dab('puff',head-53,196,143,56,.87,EARTH,pivot=(.5,.9),mirror=True,seed=14,warp=.018+.053*t,erode=t**2)
    for j in range(4):
        v=(t-j*.147)/(1-j*.147)
        if v>=0:gravel(c,501+j,24,v,79+j*78,84,40-j*2,191,.82,1)

def ellipse(c,x,y,rx,ry,thick,opacity,erode,seed,front):
    """A brush wrapped round an eccentric ellipse, split for back-to-front depth."""
    x0,y0,X,Y=c.box(x-rx*1.42-22,y-ry*2-20,x+rx*1.42+22,y+ry*2+20)
    xx=(X-x)/rx
    yy=(Y-y+xx*3)/ry
    r=np.hypot(xx,yy)
    ang=np.arctan2(yy,xx)
    a,b=paper(seed)
    def polar(z,offset):
        return interp(z,127+np.cos(ang)*(89+offset),127+np.sin(ang)*(89+offset))
    n=polar(a,0)
    d=(r-1+.025*n+.027*np.cos(ang*3+.73))*ry
    m=polar(b,np.clip(d*1.2,-32,32))
    bristle=polar(a,np.clip(d*3,-35,35))
    w=thick*np.maximum(.22,1+n*.39+.18*bristle)*(.47+.53*np.abs(np.sin(ang)))
    body=np.exp(-((d+.54*m+.35*bristle)/w)**2)
    edge=np.exp(-((d-.52*w+.37*m)/(.38*w+.29))**2)
    mask=ramp(-.15,.15,yy)
    if not front:mask=1-mask
    alpha=mask*sat(.62*body+.48*edge)*ramp(-.18,.14,.34+.20*m+.2*n+.17*bristle-erode*.83)
    col=tint(SOOT,sat(.24+.72*edge+.28*m+.13*bristle))
    c.put(x0,y0,alpha*opacity,col)

def land(c,t):
    u=out(t,2.42); rx=82+129*u; ry=18+25*u
    f=1-ramp(.55,1,t)
    for front in [False,True]:
        ellipse(c,255,179,rx,ry,6.4-3.75*u,.98*f,t**1.17,35,front)
        ellipse(c,255,179,rx*.79,ry*.76,2.7,.79*f,t**1.14,36,front)
        r=rng(426)
        for j in range(21):
            a=r.uniform(-pi,pi); k=r.uniform(.61,.99)
            width=r.uniform(43,106)
            h=r.uniform(.21,.50)*width*(.61+math.cos(a)**2)
            if (math.sin(a)>0)!=front:continue
            dx=math.cos(a); dy=math.sin(a)
            w=width*(.79+.24*u)
            cx=255+(rx-w*.28)*dx*k
            cy=179+ry*dy*k-dx*3
            c.dab('gust' if j%3 else 'puff',cx,cy,w,h*(1.09-.34*u),.95*f,
                  [EARTH,CHALK,SOOT][j%3],pivot=(.5,.89),mirror=dx<0,seed=j+100,
                  warp=.05,bend=dx*u*10,erode=t**1.32,holes=.04)
    # A detached lip skims forward across the near edge.
    s=np.linspace(-.91,.72,150)
    yy=179+(ry+2.5)*np.sqrt(1-s*s)-s*3.6
    rr=(1.18+.81*np.cos(s*12))*np.sin(np.linspace(0,pi,len(s)))**.53
    stroke(c,255+rx*s,yy,rr,(237,232,218),.85*f,51,.51,t**1.7)
    stroke(c,255+rx*s,yy+2.3,rr*.65,(52,45,40),.99*f,7,.43,t**1.59)
    gravel(c,388,73,t,256,221,57,181,.87)

def slam(c,t):
    u=out(t,2.76)
    floor=430
    strength=(1-ramp(.68,1,t))*(1-.13*ramp(.09,.34,t))
    rx=94+124*u
    for front in (False,True):
        ellipse(c,252,floor,rx,21+21*u,9-3*u,.81*strength,t**1.12,67,front)
        if not front:
            # Each plume vents at a different angle. Keep the centre open above the impact.
            jets=[
              # mark, start x, travel, height, width, peak, fall, mirror, bend, palette, opacity
              ('gust',241,-46,281,170,.19,.76,True, 33,CHALK,.89),
              ('crag',220,-57,391,167,.15,.87,True,-22,SOOT,.91),
              ('spurt',276, 49,283,124,.115,.63,False,-8,EARTH,.69),
              ('gust',312, 56,322,203,.24,.89,False, 19,EARTH,.95),
              ('gust',179,-68,245,177,.17,.88,True,-30,EARTH,.96),
              ('spurt',171,-77,182,165,.12,.64,True,-22,SOOT,.95),
              ('crag',335, 69,219,147,.22,.84,False,24,EARTH,.88),
              ('puff',217,-69,161,173,.23,.82,True,17,CHALK,.76),
              ('spurt',293, 42,172,162,.12,.71,False,19,SOOT,.9)]
            for j,(key,x,dx,h,w,peak,end,mirror,bend,pal,op) in enumerate(jets):
                a=out((t+.047)/peak)
                sink=ramp(peak,end,t)
                H=h*(.69+.31*a)*(1-.81*sink)
                W=w*(.88+.13*out(t/.44))
                c.dab(key,x+dx*u,floor-7+(j%3)*6,W,H,op*strength,pal,pivot=(.5,.94),mirror=mirror,
                      seed=41+j,bend=bend*(.3+u),warp=.017+.054*t,
                      holes=.10+.05*(j%3),erode=ramp(.05,end+.24,t)*.94)
            Y,X=fgrid(512,512)
            path=np.abs(X-259+11*fbm(512,512,121,84))
            clear=(1-ramp(4,42+u*47,path))*ramp(444,321,Y)
            c.a*=1-.61*clear[...,None]
            gravel(c,234,95,t,252,214,393,floor,1.67,stones=24)
            gravel(c,318,91,t,243,216,233,floor,1.13,stones=8)
            c.dab('drag',194,440,215+109*u,36,.73,INK,seed=81,erode=.22+.8*t,warp=.084)
        if front:
            c.dab('drag',323,438,155+126*u,26,.68,SOOT,mirror=True,seed=91,erode=.19+.88*t,warp=.072)
        r=rng(226+front)
        for j in range(7):
            dx=(j-3)/3.3+r.uniform(-.075,.075)
            cx=252+dx*(99+89*u); cy=floor+(23 if front else -18)*math.sqrt(1-dx*dx)+r.uniform(-5,6)
            w=r.uniform(108,176)*(.78+.29*u)
            h=r.uniform(57,139)*(.76+.29*math.sin(t*pi))*(1-.61*ramp(.43,1,t))
            c.dab(('puff','gust')[j%2],cx,cy,w,h,(.79 if j!=3 else .48)*strength,
                  [CHALK,EARTH,SOOT,CHALK][(j+front)%4],pivot=(.5,.89),mirror=dx<0,seed=61+j+front*9,
                  warp=.035+.055*t,bend=dx*9,holes=.12,erode=t**2.38)
    gravel(c,25,63,t,262,219,142,floor+12,1.39,stones=11)
    # The longest lived part is fine ash in the lee of the stones.
    for j,(x,drift,w) in enumerate([(174,-46,197),(327,48,205),(237,12,163)]):
        c.dab('puff',x+drift*u,452-9*j,w,27+28*(1-t),
              .66*ramp(.19,.47,t)*(1-ramp(.76,1,t)),CHALK if j!=2 else EARTH,
              pivot=(.5,.87),mirror=j==0,seed=61+j,warp=.045,erode=t**3.2)

def frameset(name):
    e=effects[name]
    w,h,n=e['width'],e['height'],e['frames']
    im=Image.new('RGBA',(w*4,h*e['rows']))
    render=globals()[name.replace('-','_')]
    print(name,flush=True)
    for i in range(n):
        c=Paint(w,h)
        # Sample each transient at the start of its exposure. Only the two
        # persistent effects have an actual frame at the endpoint of the curve.
        held=name in ('lamp-lit','ground-crack')
        render(c,i/(n-1) if held else i/n)
        # Spend the greatest contrast on the strike. Thin the pigment as the
        # moving front grows, so its larger footprint doesn't cause a late pulse.
        if name in ('step-dust','land','slam'):
            c.a*=1-.19*out((i-1)/2.55)
        if not held:
            c.a*=1-.68*ramp(n-2.3,n-1,i)
        im.paste(c.rgba(),(i%4*w,i//4*h))
    if n%4:
        # Continue the edge colours into the unused, fully clear part of row three.
        left=(n%4)*w
        rgb=np.asarray(im)[:,:,:3]
        y,x=np.indices((h,4*w-left))
        near_edge=np.where((x<y)[...,None],rgb[-h:,left-1:left],rgb[-h-1,left:])
        clear=Image.fromarray(near_edge)
        clear.putalpha(0)
        im.paste(clear,(left,im.height-h))
    im.save(OUT/e['file'],compress_level=4)

def cells(name):
    e=effects[name]
    w,h=e['width'],e['height']
    im=Image.open(OUT/e['file'])
    return [im.crop((i%4*w,i//4*h,(i%4+1)*w,(i//4+1)*h)) for i in range(e['frames'])]

def stroke(c,x,y,radius,col,op,seed=9,tooth=0,erode=0,blur=0):
    """Pressure ribbon with a torn surface. Supersample fine lines before compositing."""
    if op<.002:return
    x=np.array(x,F); y=np.array(y,F); radius=np.asarray(radius,F)+np.zeros_like(x)
    dx,dy=np.gradient(x),np.gradient(y)
    length=np.maximum(.001,np.hypot(dx,dy))
    nx=-dy/length; ny=dx/length
    r=rng(seed)
    def rough():
        return np.interp(np.arange(len(x)),np.arange(0,len(x),3),r.normal(size=(len(x)+2)//3))
    l=radius*np.maximum(.12,1+rough()*tooth); s=radius*np.maximum(.12,1+rough()*tooth)
    px=np.r_[x+l*nx,(x-s*nx)[::-1]]; py=np.r_[y+l*ny,(y-s*ny)[::-1]]
    pad=3+blur*3
    i,j,X,Y=c.box(px.min()-pad,py.min()-pad,px.max()+pad,py.max()+pad)
    if not X.size:return
    h,w=X.shape
    img=Image.new('L',(w*3,h*3))
    ImageDraw.Draw(img).polygon(list(zip((px-i)*3,(py-j)*3)),255)
    if blur:img=img.filter(ImageFilter.GaussianBlur(blur*3))
    mask=np.array(img.resize((w,h),Image.Resampling.LANCZOS),F)/255
    if erode or tooth:
        # Material space, including for very narrow paths.
        a,b=paper(seed%31)
        z=interp(a,255*(X-i)/w,255*(Y-j)/h)
        mask*=sat(1-tooth*(.46+.53*z))
        if erode:mask*=ramp(-.23,.16,.45+.18*z-erode*.86)
    c.put(i,j,mask*op,np.array(col,F))

@lru_cache(None)
def fault():
    c=Paint(256,256); r=rng(836)
    # Deliberately uneven fault lengths and elbows. Side cracks die in the old seams.
    paths=[
    (3.4,[(125,132),(108,120),(89,118),(75,103),(71,81),(52,71),(41,40),(31,34)]),
    (1.6,[(89,118),(72,122),(60,114),(32,111),(15,98)]),
    (3.8,[(125,132),(135,111),(136,92),(150,81),(158,60),(153,45),(175,14)]),
    (1.6,[(150,81),(170,79),(189,53),(210,49)]),
    (2.7,[(125,132),(151,137),(178,126),(187,114),(211,116),(233,104),(243,89)]),
    (1.2,[(178,126),(196,140),(218,140),(230,156)]),
    (3.15,[(125,132),(119,146),(101,157),(92,183),(76,194),(75,210),(59,225)]),
    (1.8,[(101,157),(73,161),(58,174),(30,174),(16,180)]),
    (2.9,[(125,132),(142,149),(151,175),(165,176),(179,195),(205,210),(210,225)]),
    (1.5,[(151,175),(145,192),(153,212),(149,242)]),
    (1.25,[(108,120),(113,100),(99,86),(99,61)]),
    (1.4,[(125,132),(87,141),(72,137),(51,149)])]
    lines=[]
    for width,verts in paths:
        pts=[]
        for a,b in zip(verts,verts[1:]):
            a,b=np.array(a),np.array(b)
            n=max(3,int(np.linalg.norm(b-a)/2.65))
            v=np.linspace(a,b,n,endpoint=False)
            v[1:]+=r.normal(size=(n-1,2))*1.28
            pts.extend(v)
            if r.random()<.87:
                k=r.integers(1,n)
                dx,dy=r.uniform(-14,14,2)
                branch=np.linspace(v[k],v[k]+[dx,dy],7)
                branch[1:]+=r.normal(size=(6,2))*.82
                lines.append((*branch.T,np.linspace(width*.39,0,7)))
        pts=np.array(pts+[verts[-1]])
        s=np.linspace(0,1,len(pts))
        lines.append((*pts.T,width*(1-s)**.79*r.uniform(.43,1.2,len(pts))))
    for x,y,w in lines:
        stroke(c,x,y,w*2.4,(70,61,49),.28,tooth=.44,blur=.96)
        stroke(c,x-.9,y+1.0,w*1.12,(244,236,214),.89,tooth=.44)
    c.dab('wash',124,131,67,53,.5,SOOT,warp=.075,erode=.27)
    for x,y,w in lines:
        stroke(c,x,y,w,(18,17,16),.99,tooth=.24)
        stroke(c,x+.32,y,w*.48,(12,11,11),.92)
        for k in range(0,len(x),5):
            d=r.uniform(-1,1)*w[k]*4.7
            size=r.uniform(.3,1.4)*w[k]
            c.dab('chip',x[k]+d,y[k]-d,size*2.4,size*1.6,.93,SHALE,angle=d)
    c.dab('wash',123,132,33,28,.86,INK,warp=.08)
    for j in range(13):
        c.dab('rock',125+r.normal()*10,132+r.normal()*9,r.uniform(3,13),r.uniform(3,10),.94,SHALE,angle=r.uniform(-3,3))
    return c.a
def ground_crack(c,t):
    y,x=fgrid(256,256)
    d=np.hypot(x-125,y-132)+fbm(256,256,21,18)*3
    c.a=fault()*ramp(-4,3,23+114*(.43*out(t,2)+.57*t)-d)[...,None]

def death(c,t):
    # The robe is a hanging film. Columns drain at different rates, pinning the hem.
    y,x=fgrid(427,268)
    px=x+122
    bottom=440
    r=rng(111)
    z=fbm(268,427,131,20,8)
    sticky=noise(268,427,11,318,100)[0]+noise(268,427,3,214,200)[0]*.23
    start=np.clip(.088+.083*sticky,.018,.26)
    collapse=sat((t-start)/.76)**1.56
    u=(x-134)/(232+17*t)+.5
    v=(y+13-bottom+5*z*t**2)/np.maximum(2,403*(1-collapse)) + 1
    v+=.014*z*ramp(.09,.55,t)
    m=mark('robe')
    d=interp(m,u*(m.shape[1]-1),v*(m.shape[0]-1))
    a=(sat(d*4.1)*.39+d**.53*.61)*.97
    a*=ramp(-.19,.22,.45+.28*d+.17*z+.11*sticky-.87*ramp(.10,.91,t))
    a*=1-ramp(.74,.94,t)
    # A broken pale wash just outside the dark parts, most visible on black stone.
    lip=np.maximum(np.roll(a,-2,axis=1),np.roll(a,2,axis=0))
    c.put(122,13,lip*.57,np.array((202,196,180),F))
    # Small rivulets pull loose from the painted shoulders and sleeves.
    for i in range(42):
        sx=r.uniform(.05,.95)
        ys=np.flatnonzero(m[:,int(sx*m.shape[1])]>.51)
        if len(ys)<4:continue
        sy=ys[r.integers(0,max(1,len(ys)//2))]/m.shape[0]
        x1=256+(sx-.5)*228
        y1=37+403*sy
        delay=r.uniform(.01,.29)
        s=sat((t-delay)/r.uniform(.41,.64))
        length=(bottom-y1)
        tail=y1+length*s**2
        head=y1+length*sat(1.52*s)**1.45
        radius=r.uniform(.65,2.85)
        dx=r.uniform(-5,5)
        opacity=r.uniform(.55,.98)*ramp(0,.1,s)*(1-ramp(.67,1,s))
        if opacity>.01 and head-tail>2:
            p=np.linspace(0,1,55)
            xx=x1+dx*p*s+np.sin(p*7+i)*.52
            stroke(c,xx,tail+(head-tail)*p,radius*(.32+.6*(1-p)**2+.52*p**9),
                   (24,22,22),opacity,i,.27)
            c.spot(xx[-1],head,radius,radius*1.83,(23,22,22),opacity)
    c.put(122,13,a,tint(SOOT,sat(d*1.18)))
    # One spreading puddle, with broken tide marks; no upward kick on contact.
    p=out(t,1.65)
    for j in range(5):
        x0=256+r.uniform(-84,84); yy=bottom+r.uniform(-3,12)
        width=r.uniform(102,192)*(.55+.72*p)
        h=r.uniform(32,64)*(.3+.72*p)
        c.dab('wash',x0,yy,width,h,.93*(1-ramp(.72,1,t)),INK,angle=r.uniform(-.05,.05),
              warp=.042,seed=13+j,erode=sat((t-.51)/.49)**1.74)
    c.dab('drag',258,444,147+240*p,23,.88,INK,mirror=True,erode=sat((t-.56)/.44)**1.31)
    for i in range(16):
        xx=256+r.choice([-1,1])*r.uniform(60,133)
        yy=r.uniform(99,357)
        start=r.uniform(.01,.37)
        s=sat((t-start)/r.uniform(.37,.56))
        size=r.uniform(8,22)
        drift=r.uniform(-19,19)
        spin=r.uniform(-2,2)+r.uniform(-3,3)*s
        c.dab('chip' if i%3 else 'rock',xx+drift*s,yy+(bottom-yy)*s*s,size,size*.79,
              .96*ramp(0,.13,s)*(1-ramp(.85,1,s)),SHALE,angle=spin)

def bead(c,x,y,r,a,ang):
    c.dab('wash',x,y,3.6*r,2.56*r,a*.63,SOOT,angle=ang)
    c.spot(x,y-.57,r*1.31,r*1.10,(206,203,188),a*.86,ang)
    c.spot(x+.25,y+r*.09,r*1.18,r*.97,(21,21,22),a,ang)
    c.dab('wash',x,y,r*2.24,r*1.82,a*.86,((30,30,32),(154,152,144)),angle=ang)
    if r>3:
        c.dab('chip',x-r*.19,y-r*.25,r*1.69,r*.91,a*.83,((60,58,55),(211,205,191)),angle=ang)
def weight_taken(c,t):
    # Each stroke is a moving interval on a hanging curve. Tips are pulled in first.
    profiles=[(86,82,.0,.85,4.8),(135,104,.09,.99,3.6),(57,31,.045,.8,2.05),
              (118,62,-.14,.77,2.8),(183,41,.03,.91,1.9),(89,60,.20,1,1.55)]
    for i,(source,sag,delay,end,w) in enumerate(profiles):
        p=sat((t+.16-delay)/(end+.16-delay))
        if p<=0 or p>=1:continue
        b=sat(.06+(p*1.12)**1.43)
        a=sat(b-.39-.11*np.sin(pi*p)+.2*ramp(.74,1,p))
        a=max(a,ramp(.69,1,p))
        op=ramp(0,.12,p)*(1-ramp(.8,1,p))
        def path(v):
            return 20+i*3+(236-i*3)*v,source+(128-source)*v+(sag*(1-p*.46)+7*np.sin(v*6+i))*4*v*(1-v)
        s=np.linspace(0,1,90); v=a+(b-a)*s
        x,y=path(v)
        radius=1.26*w*(.16+.51*s+.64*s**8+.15*np.sin(9*s+i))*(1-.62*p)
        stroke(c,x-.3,y-1,radius*1.3,(223,216,195),op*.85,27+i,.29)
        stroke(c,x,y,radius,(22,22,21),op,27+i,.31)
        stroke(c,x,y+1.85*w*(1-s),radius*.32,(29,28,25),op*.94,9+i,.46,.14)
        slope=math.atan2(y[-1]-y[-4],x[-1]-x[-4])
        bead(c,x[-1],y[-1],w*2.78*(1-.28*p),op,slope)
        for j in range(6):
            u=b-(.11+.047*j)
            if u<0:continue
            xx,yy=path(u)
            yy+=w*(.4+math.sin(i+5*j))*(1-p)*j
            bead(c,xx,yy,w*(1.02 if j==2 else .61),op*ramp(0,.07,u)*ramp(.92,.71,p),slope)

def drink(c,t):
    # One fold in warm air. The base is cut off as the mouth closes.
    h=.2+.8*out(t/.91,1.69)
    bottom=ramp(.31,1,t)*.84
    p=np.linspace(0,1,148)
    s=bottom+p*(h-bottom)
    x=125+np.sin(s*8.85-.27)*s**.8*31+13*s*t
    y=211-158*s-16*t+7*np.sin(s*8.85+1.3)*s
    width=(.67+8*np.sin(p*pi)**.82)*(.54+.48*h)*(.86+.31*np.cos(s*12))
    f=(1-ramp(.54,1,t))*(.67+.33*ramp(0,.32,t))
    # Advect the watercolour texture along the same centreline.
    yy,xx=fgrid(256,256)
    v=np.interp(yy,y[::-1],p[::-1])
    cx=np.interp(v,p,x)
    src=mark('steam')
    line=np.interp(yy,y[::-1],width[::-1])
    sy=(1-v)*(src.shape[0]-1)
    sx=(xx-cx)*4.6+np.interp(v,[0,.15,.45,.65,.82,1],[108,83,208,230,140,200])
    m=interp(src,sx,sy)
    a=sat(m*4.35)*np.exp(-((xx-cx)/(1+2.23*line))**2)*np.sin(v*pi)**.55
    c.put(0,0,a*.82*f,tint(((204,176,138),(247,239,219)),sat(m*2.1)))
    stroke(c,x-1,y,width*1.71,(119,102,82),.41*f,43,.32,t*t,blur=3)
    stroke(c,x,y,width*1.64,(250,236,215),.38*f,243,.44,t*t,blur=1.7)
    stroke(c,x,y,width*.66,(254,249,232),.71*f,65,.3,t*t,blur=.75)
    stroke(c,x+width*.83,y-.3,.23*width,(240,205,146),.76*f,5,.28,t*t,blur=.53)

def lamp_lit(c,t):
    # The light stains a piece of fibrous paper. A fixed, uneven diffusion coefficient
    # per texel keeps the edge developing in one direction even in the last frames.
    y,x=fgrid(256,256)
    n,k=paper(103)
    grain=noise(256,256,1.2,27,2)
    q=fbm(256,256,124,21,1.9)
    z=interp(mark('wash'),x*1.51-2,y*1.45)
    d=np.hypot((x-128)*1.02,(y-128)*.93)
    dist=d*np.clip(1+.049*n+.024*k+.027*q-.12*z,.76,1.27)
    u=out(t,1.88)
    radius=20+79*u
    r=dist/radius
    # Two broad stains and a softly held yellow heart, in straight alpha.
    wash=np.exp(-3.3*r*r)*(.62+.12*z+.046*k+.027*grain)
    tide=np.exp(-1.76*r*r)*(.18+.18*z+.048*q)
    a=(wash+tide)*ramp(118,91,d)*(.29+.60*sm(t))
    c.put(0,0,a,tint(((152,84,34),(243,171,72)),sat(.14+.57*r-.33*z+.08*n)))
    core=np.exp(-13*r*r)*(.19+.41*u)*(.93+.048*grain+.053*n)
    c.put(0,0,core,tint(((242,174,78),(255,232,162)),sat(r*2+.077*q)))

def boss_rise(c,t):
    # Reverse the loaded brush at its crest. The flanks have unequal timing and girth.
    gate=ramp(-.09,.16,t)*(1-ramp(.72,1,t))
    base=442
    for j,(x,sign) in enumerate([(137,-1),(378,1)]):
        delay=.074*j
        up=ramp(-.06+delay,.44+delay,t)
        settle=ramp(.44+delay,.94+delay*.41,t)
        q=up*(1-settle)
        k=sign*(36*settle-12*up)
        height=42+(368-57*j)*q
        width=178+21*(1-q)-j*19
        c.dab('wash',x+sign*19,base,209,49,.92*gate,INK,seed=53+j,erode=ramp(.77,1,t),warp=.042)
        c.dab('drag',x-sign*9,base,225,42,.93*gate,INK,mirror=sign>0,seed=45+j,
              erode=ramp(.71,1,t),warp=.025)
        # Thin shadow wash behind the top hairline, then the heavy downstroke.
        c.dab('gust',x+sign*7,base,width,height*.93,.6*gate,CHALK,pivot=(.5,.93),mirror=j==0,
              seed=72+j,warp=.045,bend=sign*q*22,erode=.24+.52*settle)
        c.dab('dry',x+k*.24+sign*17,base,width*.8,height*(.66 if j==0 else 1.13),
              .95*gate,SOOT,pivot=(.5,.965),mirror=not j,seed=15+j,bend=-sign*35*q,
              warp=.023,holes=.06,erode=.65*settle)
        c.dab('wave' if j==0 else 'curl',x+k*.25,base,width*(.63+.37*q),height,gate,SOOT,
              pivot=(.5,.95),mirror=bool(j),bend=(33*q-54*settle)*sign,
              warp=.014+.031*settle,seed=43+j,erode=.68*settle)
        c.dab('spurt',x+sign*19,base,width*.85,height*(.83 if j==0 else .73),
              gate*.95,INK,pivot=(.5,.96),mirror=j==0,seed=37+j,warp=.03,
              bend=sign*(26*q-29*settle),erode=.77*settle)
        # Loose drops at the crest follow gravity, rather than following the return stroke.
        r=rng(341+j)
        for i in range(34):
            dx=r.uniform(-77,77)
            dy=r.uniform(.3,.94)*(340-j*40)
            s=sat((t-r.uniform(.16,.34)-delay)/r.uniform(.47,.68))
            y=base-dy*(4*s*(1-s))
            rad=r.uniform(.74,3.45)
            c.spot(x+dx*(.56+s*.65),y,rad,rad*r.uniform(1,2.66),
                   (29,27,25),gate*.94*ramp(0,.19,s)*(1-ramp(.79,1,s)),sign*(.65-s))
    c.dab('drag',255,450,287+112*math.sin(t*pi),29,gate*.7,INK,seed=21,warp=.04,erode=.1+.83*ramp(.62,1,t))

# Proofs and playbacks use the exported RGBA, including its quantisation.
@lru_cache(None)
def stone(w,h,dark):
    # Sample blank plaster in the gallery reference. Match scale, add granite tooth.
    wall=Image.open('refs/4.jpg').convert('L').crop((1522,262,1905,545))
    a=np.asarray(wall.resize((w,h)),F)
    grit=fbm(w,h,44,55)*3.6+noise(w,h,1.1,14)*2.4
    shade=np.array([50,48,45] if dark else [204,198,185],F)
    l=np.clip(a-a.mean(),-11,11)*.31+grit
    return Image.fromarray(np.clip(shade+l[:,:,None],0,255).astype('uint8'))

def overlay(bg,im,x,y,w):
    w=round(w); h=round(w*im.height/im.width)
    if (w,h)!=im.size:im=im.resize((w,h),Image.Resampling.LANCZOS)
    bg.paste(im,(round(x),round(y)),im)
def placed(bg,name,fr,x,y,w):
    px,py=effects[name]['anchor']
    overlay(bg,fr,x-w*px,y-w*py*fr.height/fr.width,w)
def scene(name,fr):
    # World-space proof at the view angles and foot placements in the game frames.
    file,x,y,w,L,T,sw=[
      ('1',434,412,116,295,320,291),('2',281,405,281,213,268,351),
      ('4',455,417,374,219,249,462),('3',451,323,488,158,4,587),
      ('1',583,417,256,421,322,296),('4',267,405,311,48,128,420),
      ('5',452,291,482,161,149,450),('4',464,259,107,345,159,234),
      ('1',377,200,260,219,64,337),('3',448,319,507,153,4,592)][list(effects).index(name)]
    im=Image.open('refs/'+file+'.jpg').convert('RGB')
    fac=im.width/896
    if name=='ground-crack':fr=fr.resize((256,96))
    placed(im,name,fr,x*fac,y*fac,w*fac)
    box=[round(a*fac) for a in (L,T,L+sw,T+sw*.60)]
    return im.crop(box).resize((390,234),Image.Resampling.LANCZOS)

def proofs():
    lw=314; lh=211
    boards=[Image.new('RGB',(4*lw,10*lh)) for _ in range(2)]
    play=Image.new('RGB',(390*4,234*10))
    diff=Image.new('RGB',(144*15,134*10),(30,28,26))
    for i,name in enumerate(effects):
        frames=cells(name)
        total=[];delta=[]
        for j,fr in enumerate(frames):
            a=np.asarray(fr,F)/255
            total.append(a[:,:,3].sum())
            p=(a[:,:,:3]-.5)*a[:,:,3:]+.5
            if j:
                d=(p-prev).mean(2)
                da=a[:,:,3]-prevA
                delta.append(np.abs(da).sum())
                color=np.stack((np.maximum(0,d)*2,np.abs(da)*.44,np.maximum(0,-d)*1.8),2)
                thumb=Image.fromarray(np.clip(color*300+23,0,255).astype('uint8'))
                thumb.thumbnail((142,132))
                diff.paste(thumb,(144*(j-1),134*i+(134-thumb.height)//2))
            prev=p;prevA=a[:,:,3]
        for j,k in enumerate(MOMENTS[i]):
            fr=frames[k]
            for dk,b in enumerate(boards):
                bg=stone(lw-2,lh-2,dk).copy()
                w=lw if fr.width>fr.height else lh
                overlay(bg,fr,(lw-w)/2,(lh-w*fr.height/fr.width)/2,w)
                b.paste(bg,(lw*j,lh*i))
            play.paste(scene(name,fr),(390*j,234*i))
        print(name,'coverage',*(round(n/max(total)*100) for n in total),
              '  | change',*(round(n/max(total)*100) for n in delta))
    for f,b in zip(['limestone','basalt','game','delta'],boards+[play,diff]):
        b.save(WORK/(f+'.jpg'),quality=95)
        b.thumbnail((1190,1540))
        b.save(WORK/(f+'-small.jpg'),quality=91)

BLACK=(15,14,13)
PAPER=(237,232,220)
META=(184,180,169)
TITLE='Lighter Than the Dead'
@lru_cache(None)
def face(size,serif=True):
    base=Path('/System/Library/Fonts/Supplemental')
    for file in (('Iowan Old Style.ttc','Georgia.ttf','DejaVuSerif.ttf') if serif else ('Arial.ttf','DejaVuSans.ttf')):
        try:return ImageFont.truetype(str(base/file) if (base/file).exists() else file,size)
        except OSError:continue
    return ImageFont.load_default(size)
def label(im,x,y,s,sz=17,serif=False,col=META,anchor='lm'):
    ImageDraw.Draw(im).text((x,y),s,font=face(sz,serif),fill=col,anchor=anchor)

# The print and the viewer crop empty padding only. All cels of a motion share a window.
@lru_cache(None)
def window(name):
    frames=cells(name)
    w,h=frames[0].size
    if name=='weight-taken':return 0,0,w,h
    alpha=np.maximum.reduce([np.asarray(f)[:,:,3] for f in frames])
    l,t,r,b=Image.fromarray(alpha).getbbox()
    gap=round(max(r-l,b-t)*.055)
    return max(0,l-gap),max(0,t-gap),min(w,r+gap),min(h,b+gap)
def panel(name,fr,w,h,dark):
    bg=stone(w,h,dark).copy()
    pic=fr.crop(window(name))
    z=min(w/pic.width,h/pic.height)*.96
    overlay(bg,pic,(w-pic.width*z)/2,(h-pic.height*z)/2,pic.width*z)
    return bg
def sheet():
    row_h=[174,170,180,340,282,340,214,260,272,340]
    margin,head,lab,col=30,121,263,359
    w=margin*2+lab+4*col
    page=Image.new('RGB',(w,head+sum(row_h)+margin),BLACK)
    label(page,margin,52,TITLE,46,True,PAPER)
    label(page,margin,92,'Bodies and ground',20)
    label(page,w-margin,51,'Motion studies',29,True,PAPER,'rm')
    label(page,w-margin,92,f'{len(effects)} effects   /   {sum(d["frames"] for d in effects.values())} frames',18,False,META,'rm')
    y=head
    for i,(name,e) in enumerate(effects.items()):
        h=row_h[i]-8
        frames=cells(name)
        label(page,margin,y+h//2-21,name,30,True,PAPER)
        label(page,margin,y+h//2+16,f'{e["frames"]} frames    {e["seconds"]:g} s',18)
        label(page,margin,y+h//2+43,f'{e["width"]} × {e["height"]} px',16)
        for j,idx in enumerate(MOMENTS[i]):
            dk=j in (1,3)
            bb=panel(name,frames[idx],col,h,dk)
            label(bb,13,18,f'{idx+1:02}',14,False,(195,192,183) if dk else (76,72,63))
            page.paste(bb,(margin+lab+j*col,y))
        y+=row_h[i]
    page.save(OUT/'sheet.jpg',quality=95,subsampling=0)
    page.thumbnail((1032,1536))
    page.save(WORK/'sheet-check.jpg',quality=92)

def movie():
    """The encoder receives one real-time sample every 1/60 s, without frame blending."""
    chapters=[
      ('Footwork',3.6,[('step-dust',1),('roll-dust',1),('land',1),('land',4)]),
      ('Impact',5.1,[('slam',1),('slam',4)]),
      ('Stone and ink',4.4,[('ground-crack',1),('ground-crack',4),('boss-rise',1)]),
      ('The weight of the dead',3.7,[('death',1),('weight-taken',1)]),
      ('Breath and light',3.6,[('drink',1),('lamp-lit',1)])]
    W,H,FPS=1280,800,60
    cmd=['ffmpeg','-nostdin','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24',
         '-s',f'{W}x{H}','-framerate',str(FPS),'-i','pipe:0','-an','-c:v','libx264','-preset','fast',
         '-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(OUT/'preview.mp4')]
    enc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for section,duration,tracks in chapters:
        print('Film /',section,flush=True)
        page=Image.new('RGB',(W,H),BLACK)
        label(page,27,38,TITLE,30,True,PAPER)
        label(page,1254,38,section,22,True,PAPER,'rm')
        heights=([153,172,173,173] if len(tracks)==4 else
                 [189,189,293] if len(tracks)==3 else [335,336])
        y=80
        layers=[]
        for i,((name,rate),height) in enumerate(zip(tracks,heights)):
            e=effects[name]; h=height-6
            label(page,27,y+h//2-28,name,25,True,PAPER)
            label(page,27,y+h//2+5,f'{e["frames"]} frames   /   {rate*e["seconds"]:g} s',16)
            label(page,27,y+h//2+32,'Quarter speed' if rate==4 else 'Real time',16,False,PAPER)
            stills=[]
            for fr in cells(name):
                pair=Image.new('RGB',(1032,h))
                for k in range(2):pair.paste(panel(name,fr,516,h,k),(516*k,0))
                stills.append(pair)
            play=e['seconds']*rate
            hold=name in ('lamp-lit','ground-crack')
            cycles=max(1,math.floor((duration+.01)/(play+(.39 if hold else .12))))
            layers.append((y,stills,play,duration/cycles,hold))
            y+=height
        label(page,480,773,'Light stone',16,False,META,'mm')
        label(page,996,773,'Dark stone',16,False,META,'mm')
        last={}
        for i in range(round(FPS*duration)):
            for y,stills,play,period,hold in layers:
                clock=(i/FPS+1e-8)%period
                idx=min(len(stills)-1,math.floor((clock/play)*len(stills)))
                # Persistent effects are held, then gently released only for preview replay.
                fade=sat((period-clock)/.29) if hold else float(clock<play)
                if last.get(y)!=(idx,fade):
                    im=stills[idx]
                    if fade<1:
                        im=im.copy()
                        for k in range(2):
                            tile=im.crop((516*k,0,516*(k+1),im.height))
                            im.paste(Image.blend(stone(516,im.height,k),tile,sm(fade)),(516*k,0))
                    page.paste(im,(223,y))
                    last[y]=(idx,fade)
            enc.stdin.write(page.tobytes())
    enc.stdin.close()
    if enc.wait(): raise RuntimeError('ffmpeg failed')

def validate():
    for name,e in effects.items():
        im=Image.open(OUT/e['file'])
        w,h=e['width'],e['height']
        assert im.mode=='RGBA' and im.size==(4*w,e['rows']*h)
        assert np.all(np.asarray(im)[:,:,:3].max(2)>0), (name,'unfilled RGB')
        imgs=cells(name)
        sums=[]
        for i,fr in enumerate(imgs):
            m=np.asarray(fr)
            a=m[:,:,3]
            assert not (a[:6].any() or a[-6:].any() or a[:,:6].any() or a[:,-6:].any()),(name,i)
            if i:
                previous=np.asarray(imgs[i-1])[:,:,3]
                assert np.any(a!=previous), (name,i,'duplicate frame')
                if name in ('lamp-lit','ground-crack'):
                    assert np.all(a>=previous), (name,i,'receding edge')
            sums.append(int(a.sum()))
        assert all(sums), (name,'empty frame')
        if name in ('step-dust','land','slam'):
            assert np.argmax(sums)==1, (name,'late impact')
        if name in ['ground-crack','lamp-lit']:
            assert all(l<r for l,r in zip(sums,sums[1:]))
        else:
            assert sums[-1]<max(sums)*.06, (name,'abrupt end')
        if len(imgs)%4:
            assert im.crop(((len(imgs)%4)*w,im.height-h,im.width,im.height)).getbbox() is None
    print('Validated',len(effects),'atlases and',sum(e['frames'] for e in effects.values()),'cells.')

def viewer():
    import base64,io
    def url(im,fmt='jpeg'):
        f=io.BytesIO()
        im.save(f,fmt,quality=88)
        return 'data:image/'+fmt+';base64,'+base64.b64encode(f.getvalue()).decode()
    stamp=Image.new('RGBA',mark('wave').shape[::-1],PAPER)
    stamp.putalpha(Image.fromarray((mark('wave')*255).astype('uint8')))
    stamp.thumbnail((90,152))
    template=Path('viewer.html.in').read_text()
    entries=dict(DATA=json.dumps(effects),CROPS=json.dumps({n:window(n) for n in effects}),
                 LIGHT=url(stone(540,420,False)),DARK=url(stone(540,420,True)),MARK=url(stamp,'png'))
    for k,v in entries.items():template=template.replace('@'+k+'@',v)
    (OUT/'preview.html').write_text(template)
    (OUT/'effects.json').write_text(json.dumps(effects,indent=2)+'\n')

def notes():
    (OUT/'notes.md').write_text("""# Bodies and ground

The death contour fits a robed, upright foe. On a wide monster the shoulders will pull inward too soon. The last threads of weight-taken and the far lip of land are the first details I lose on busy paving.

Sizes are estimates from the reference views. Anchors start at the upper left. Place roll-dust at the start of the roll and weight-taken at the receiving hero. Hold the last frame of lamp-lit and ground-crack. Their fades between repeats belong only to the previews.

Run `python3 make.py` one directory up with NumPy, Pillow and ffmpeg. The saved brush sheets are in `paint/`. The game composites and neighboring-frame comparisons rebuild in `work/`.
""")

if __name__=='__main__':
    jobs=sys.argv[1:]
    for name in jobs or effects:
        if name in effects:frameset(name)
        elif name not in ('proof','movie','preview'):raise SystemExit('Unknown effect or task: '+name)
    if not jobs or 'proof' in jobs:
        validate()
        proofs()
    if not jobs or 'preview' in jobs:
        viewer()
        sheet()
        notes()
    if not jobs or 'movie' in jobs:movie()
