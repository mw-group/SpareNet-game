"""Pigment in paper space, before it is folded. Distances here are in atlas pixels.
Everything including light and occlusion goes into the one diffuse plate."""
import math
import numpy as np
import bpy
from math import pi,cos,sin
from pathlib import Path

def sat(a):return np.clip(a,0.,1.)
def smooth(a,b,x):
    v=sat((x-a)/(b-a))
    return v*v*(3-2*v)
def bell(x,sigma):return np.exp(-np.square(x/sigma))
def cut(d,w=.58):
    return smooth(w,-w,d)
def edge(x,l,h,w=.55):
    return cut(np.maximum(l-x,x-h),w)
def V(x):
    return np.asarray(x,dtype='f')
def C(rgb):
    if isinstance(rgb,str): return V([int(rgb[i:i+2],16) for i in [0,2,4]])
    return rgb
def mix(a,b,t):
    a=C(a)
    return a+(C(b)-a)*sat(np.asarray(t,dtype='f'))[...,None]
def tint(img,shift,amount):
    return img+C(shift)*np.asarray(amount,dtype='f')[...,None]
def ramp(v,stops):
    return np.stack([np.interp(v,[x[0] for x in stops],[C(x[1])[k] for x in stops]) for k in range(3)],axis=-1).astype('f')

# Cubic value noise in fibres, wash edges and scaled brush marks.
def noise(x,y,s=1,r=1,seed=0):
    x=x/s; y=y/r
    xi=np.floor(x).astype(np.int32)
    yi=np.floor(y).astype(np.int32)
    u=smooth(0,1,x-xi);v=smooth(0,1,y-yi)
    rng=np.random.default_rng(seed)
    p=rng.normal(size=(512,512)).astype('f')
    def h(i,j):return p[(yi+j)%512,(xi+i)%512]
    return (h(0,0)*(1-u)+h(1,0)*u)*(1-v)+(h(0,1)*(1-u)+h(1,1)*u)*v

def ink(green,val):
    if green:
        return ramp(val,[(0,'10423c'),(.25,'167051'),(.51,'26a65a'),(.78,'70ce4a'),(1.06,'e9f985')])
    return ramp(val,[(0,'9d4015'),(.26,'e5790b'),(.49,'ffb307'),(.75,'ffda28'),(1.06,'fff696')])

def tooth(img,x,y,seed=0,strength=1):
    tooth=(noise(x,y,1.0,.84,seed+25)*3.65+noise(x-.56*y,y+.35*x,3.6,1.3,seed+3)*2.65+
           noise(x,y,5.1,4.3,seed+4)*2.4+noise(x+y*.67,y,1.15,.3,seed+21)*1.65)
    return tint(img,V([.94,1,1.18]),strength*tooth)

def straw(img,x,y,seed,w,density=1):
    # Slivers of colour caught in the pressed paper
    rng=np.random.default_rng(seed+148)
    H,W=x.shape
    scale=int(round(1/(x[0,1]-x[0,0])))
    for i in range(int(W*H*.0040*density/(scale**2))):
        px=rng.integers(W);py=rng.integers(H)
        bx=6*scale
        win=(slice(max(0,py-bx),py+bx),slice(max(0,px-bx),px+bx))
        dx=x[win]-x[py,px];dy=y[win]-y[py,px]
        a=rng.random()*pi
        u=dx*cos(a)+dy*sin(a)
        v=dy*cos(a)-dx*sin(a)+rng.uniform(-.1,.1)*u*u
        L=rng.uniform(.53,2.32)
        d=(u/L)**2+(v/rng.uniform(.3,.68))**2
        hue=rng.choice(['bd6439','c87d3a','e79325','936073','fffbe6','fffdf4','fffdf8','b69987']) if w==0 else rng.choice(['b67151','80758c','4d697d','86929c','fffdeb','fffde9','fffde9'])
        img[win]=mix(img[win],hue,cut(d-1,1.07)*rng.uniform(.34,.74))
    return img

def fold(img,d,mask=1,power=1,fade=6):
    # d > 0 runs under the flap, the opposite lip catches light
    img=mix(img,'5b2e43',power*mask*(.42*bell(d-.73,1.0)+.36*bell(d-2,fade)*smooth(-.6,1,d)))
    img=mix(img,'fff7dc',power*mask*(.69*bell(d+1.10,1.02)+.14*bell(d+2.4,3.4)))
    return img

def flower(img,x,y,petals=8,rot=0):
    # u,v in flower radii with positive v upwards. Petal overlaps share
    # an amber reflected glow near the disc. A soft offset ink shadow
    # keeps the pale petals legible on cream paper.
    phi=2*pi/petals
    def petalsdf(x,y):
        a=np.arctan2(y,x)-rot
        k=np.floor(a/phi+.5)
        theta=a-phi*k
        r=np.sqrt(x*x+y*y)
        U=r*np.cos(theta)*(1+.034*np.cos(3*k*phi+.5))
        W=r*np.sin(theta)+.052*np.sin(U*3+k*phi*2.0)*U
        D=(np.sqrt(((U-.592)/.385)**2+(W/((.198+.052*U)*8/petals))**2)-1)*.26
        return D,U,W
    d,u,v=petalsdf(x,y)
    shadow,_,_=petalsdf(x-.03,y+.062)
    img=mix(img,'742e15',.53*cut(shadow-.040,.104)+.24*cut(shadow-.07,.23))
    img=mix(img,'b24b14',.76*cut(d-.029,.038))
    petal=mix('ffda92','fffdec',.40+.32*y-.10*x+.37*u+.12*np.cos(19*v))
    petal=mix(petal,'fffefa',.94*bell(d+.029,.026)*sat(.58+y*.65))
    petal=mix(petal,'dd7516',.45*bell(u-.31,.2)+.16*bell(v,.018)*bell(u-.51,.21))
    img=mix(img,petal,cut(d,.032))
    r=np.sqrt(x*x+y*y)
    img=mix(img,'b9500e',.60*cut(np.sqrt((x-.02)**2+(y+.041)**2)-.345,.056))
    disc=ramp(.54+.87*y-.60*x-.34*r,[(0,'c33008'),(.30,'f04d00'),(.62,'ff8700'),(1,'ffd62c')])
    disc=mix(disc,'ffe458',bell(r-.288,.023)*sat(y*2.8+.35))
    for a,b,l in [(-.113,.145,.066),(-.004,.217,.027),(-.189,.052,.023)]:
        disc=mix(disc,'fff9b4',.88*bell((x-a)**2+(y-b)**2,l*l))
    return mix(img,disc,cut(r-.327,.031))

def leaves(img,x,y):
    x=abs(x)
    for x0,y0,x1,y1,w,k in [(13,-3,64,10,1.5,-2.1),(21,-2,37,11,4.45,1.4),(28,-1,50,-9,5.1,-.4),(36,2,63,11,6.1,1.55)]:
        L=np.hypot(x1-x0,y1-y0)
        dx,dy=(x1-x0)/L,(y1-y0)/L
        t=((x-x0)*dx+(y-y0)*dy)/L
        v=(y-y0)*dx-(x-x0)*dy-k*np.sin(pi*sat(t))
        d=abs(v)-w*np.sin(pi*sat(t))**.76+np.maximum(0,abs(t-.5)-.5)*L
        img=mix(img,'7b3917',.38*cut(d-1,1.8))
        leaf=ramp(.26+.42*t+.19*cut(-v,.52)+.09*np.sin(v*1.4+t*13),[(0,'283618'),(.28,'43621d'),(.58,'7e9d20'),(.85,'b7ca2d'),(1,'d3df3d')])
        leaf=mix(leaf,'e3e655',.67*bell(v,.51))
        img=mix(img,leaf,cut(d,.56))
    return img

def dew(img,x,y,r):
    x=x/r; y=y/r
    d=np.sqrt((x*(1+.12*y))**2+y*y)
    img=mix(img,'456080',.57*cut(np.hypot(x-.13,y+.32)-1,.29))
    glaze=mix(img,'24648c',.38+.22*y)
    glaze=mix(glaze,'a4f5ff',.76*bell(d-.78,.30)*sat(.34-y*.97+x*.33))
    glaze=mix(glaze,'ffffff',.80*bell(d-.92,.090)*sat(.36+y*.46-x*.6))
    img=mix(img,glaze,cut(d-1,.16))
    img=mix(img,'ffffff',cut(np.hypot(x+.31,y-.45)-.222,.154))
    img=mix(img,'ffffff',cut(np.hypot(x-.12,y-.58)-.10,.088))
    return img

def tide(img,x,y,w,base,seed,amount=1):
    if not w:return img
    wav=y-base+noise(x,y,16,19,seed+13)*3.5+noise(x,y,4,4,seed+7)*1.5+noise(x,y,1.3,1.1)*.8
    stain=smooth(3,-3,wav)+.26*bell(wav-2,5)
    col=img*V([.60,.83,.93])+V([2,9,12])
    img=mix(img,col,amount*stain)
    img=mix(img,'416486',amount*(.36*bell(wav,1.0)+.13*bell(wav-5,1.4)))
    return mix(img,'d5ffff',amount*.37*bell(wav-1.8,1.14))

def hull(x,y,h,w):
    a=x-256; k=abs(a)
    seed=24*w+3
    mott=noise(x,y,2.7,2.7,seed)
    wash=noise(x,y,27,16,seed+2)
    # Indirect colour is coolest on the keel and warms in the sun
    key=y-5*np.cos(.019*a)+wash*2.2+5*np.sin(a*.035)
    palettes=[
        [(4,'543957'),(16,'926576'),(29,'cca68d'),(51,'f5d8b7'),(78,'ffeccf'),(100,'fff4cf')],
        [(4,'514c6f'),(16,'847c8b'),(29,'afa8b0'),(51,'dbd6cd'),(78,'fff1d7'),(100,'fff6dd')],
        [(4,'413961'),(16,'61647e'),(30,'93a4b5'),(53,'c0d0d3'),(79,'deeadf'),(100,'f8eacd')]]
    img=ramp(key,palettes[w])
    facet=(.95*bell(k-71,12)-.85*bell(k-94,20)+.80*bell(k-172,59)-1.6*bell(k-239,16))
    img=tint(img,V([10,13,16]),facet)
    img=mix(img,'ab776c',.16*smooth(78,86,k))
    img=mix(img,('fff3c2' if w==0 else 'd9f9fd'),.17*bell(y-21,9))
    # Pair of screened diagonal folds across the upturned ends
    d=(k-91-(y-13)*1.48)*.6+.23*mott
    img=mix(img,('87516c' if w==0 else '464266'),smooth(-1,4,d)*.15)
    img=fold(img,d,edge(y,10,84,6),1.25,10)
    img=fold(img,(k-73-.115*y)*.96,edge(y,14,104,9),.34)
    # Light raking along a diagonal tucked corner
    lap=(k-60.-(y-15)*.59-.57*np.maximum(y-45,0))*.68+.11*mott
    img=fold(img,lap,smooth(13,20,y)*smooth(88,74,y),1.04,8.4)
    img=mix(img,'77435b',.082*smooth(-1,2,lap)*smooth(4,0,d))
    img=mix(img,'fff7df',.30*bell(lap+1,1.5))
    img=fold(img,(k-137-.96*y)*.80,edge(y,16,92,7),.44)
    img=fold(img,(16+.59*(77-k)-y)*.88,smooth(42,74,k)*smooth(84,72,k),.35)
    img=mix(img,'995665',.25*bell(k-246,3.9))
    img=mix(img,'fffada',bell(k-249,1.8)*.95)
    img=straw(img,x,y,seed,w,1.65)
    img=tide(img,x,y,w,12+20*w+4*np.cos(a*.071),seed,.9)
    # Rolled lip, printed ribbon, warm trapped light under the narrow rule
    jitter=mott*.23+wash*.42
    paint_y=y-jitter+1.5*np.cos(a*.038)+.013*k
    val=.47+.089*np.cos(a*.030)+.079*facet+.12*bell(paint_y-104,5)+.05*wash
    val+=.17*bell(a+125,18)*bell(paint_y-95,6)+.18*bell(a-175,26)*bell(paint_y-101,7)+.16*bell(k-248,5)
    band=ink(h==3,val)
    band=mix(band,'ffface',.62*bell(paint_y-98+.075*(a+126),.85)*bell(a+126,7.5))
    band=mix(band,'fff283',.23*bell(d+.7,1.1)+.22*bell(k-79,2))
    band=mix(band,'963e17' if h==2 else '173f33',.28*bell(d-.85,1))
    rule=edge(paint_y,75,79,.54)*smooth(16,19,k)
    img=mix(img,'702630',.24*(bell(paint_y-83,1.1)+rule*.6))
    img=mix(img,band,np.maximum(cut(84-paint_y),rule))
    img=mix(img,'fff7bc',.45*bell(paint_y-85,.67)+.30*bell(paint_y-79.4,.7))
    img=mix(img,'ffa83c' if h==2 else '50e584',.38*bell(y-106,4))
    img=mix(img,'fff5c7',.97*smooth(106,109,y+jitter*.63))
    img=mix(img,'fffff9',.95*bell(y-109,1.46))
    # Reflective lettering-free daisy mark
    img=leaves(img,a,(y-52)*.63)
    img=flower(img,a/17.6,(y-52)/28.3,9,.115)
    if w:img=mix(img,V([63,104,134]),w*.105*smooth(72,23,y))
    inside=ramp(y+.9*wash+3.4*np.cos(a*.065),[
        [(113,'fff7d6'),(121,'fbd6ae'),(133,'deb09a'),(147,'ba8280'),(160,'895966'),(178,'523352')],
        [(113,'fff6e7'),(121,'f6d6be'),(133,'c6adab'),(147,'897c93'),(161,'6f5e7a'),(178,'433150')],
        [(113,'f6ffdd'),(121,'d8e3d5'),(133,'8dabb1'),(147,'687e99'),(161,'45526f'),(178,'242642')]][w])
    inside=tint(inside,V([10,10,8]),.55*facet-.76*bell(k-218,20))
    inside=fold(inside,k-78+.19*(y-112),smooth(117,128,y),.69,7)
    inside=fold(inside,(k-113-(y-117)*1.27)*.69,smooth(115,129,y),.96,11)
    inside=fold(inside,(k-228+(y-115)*.44),smooth(114,127,y),.67,8)
    inside=mix(inside,'33284a',.69*smooth(219,251,k)*smooth(113,127,y))
    inside=tide(inside,x,180-y,w,10*w,seed,.7)
    inside=straw(inside,x,y,seed+1,w)
    img=mix(img,inside,smooth(113,116,y))
    # The printed edge folds back over on itself
    innerBand=ink(h==3,.53+.12*facet+.08*wash-.2*bell(y-120,3))
    img=mix(img,innerBand,.94*edge(y+.34*jitter,110,121,1))
    img=mix(img,'fff7d4',.66*bell(y-112,1.3)+.54*bell(y-122,1.05))
    img=mix(img,'714056',.35*bell(y-121,1.24))
    img=mix(img,'f8e8d7' if not w else 'dfeefa',.175*smooth(122,136,y)*smooth(181,157,y))
    if w:
        # Ragged pulp, deformed whorls and sharp glints on the wetted fibres
        for cx,amt in [(407,1),(224,w-1)]:
            if not amt: continue
            p=abs(y-111)
            loc=x-cx
            tear=loc+.15*p+.045*p*np.sin(p*.2)+.55*mott
            fray=(bell(tear,3.8)+.7*bell(tear-.24*p,1.6)+.5*bell(tear+.35*p,2.3))*smooth(30+5*w,4,p)
            img=mix(img,'893f36',.65*bell(tear+4,2)*smooth(41,3,p))
            img=mix(img,'fff2c5',fray)
            img=mix(img,'ffffef',.84*bell(tear,.98)*smooth(38,10,p))
        for cx,cy,l in [(374,59,3.7),(100,63,4.7),(109,71,2.3),(275,92,3.2)]+([(54,28,3),(344,80,4.5),(350,71,1.7),(177,61,2.7),(415,46,5.4),(428,51,2.4),(219,37,3)] if w==2 else []):
            img=dew(img,x-cx,(y-cy)*.83,l)
        for cx,cy,l in [(108,140,3.2),(102,136,1.55),(375,137,3.55),(370,143,1.9),(443,149,2.8)]+([(194,133,4),(218,141,1.95),(221,144,1.45),(444,135,3.8)] if w==2 else []):
            img=dew(img,x-cx,(cy-y)*1.45,l)
        scratch=bell(105-y+mott*.6,1.03)*smooth(-.25,1.67,noise(x,y,4,1.1,seed))
        img=mix(img,'fff7e1',scratch*.65)
    return tooth(img,x,y,seed,.92)

def peak(x,y,h,w):
    u=x-167;k=abs(u)
    seed=91+w
    mott=noise(x,y,3,1.9,seed+1)
    wash=noise(x,y,15,12,seed)
    edgepos=(y-194)*151/(140-110*(.48*(1-.076*w)-.14))+7
    d=(edgepos-k)*.61
    # shade two planes independently. Hard lit arris, softened well
    ridge=np.tanh((u-.7)/2.1)
    z=334-y-k*.215
    img=ramp(z+wash*2.2,[
        [(0,'533354'),(13,'774763'),(25,'b88176'),(48,'f5d2b1'),(70,'ffebcb'),(112,'fff1d4'),(142,'ffdeb9')],
        [(0,'433652'),(13,'6b536f'),(25,'aa8e91'),(48,'d3c6bf'),(76,'f5e7d6'),(112,'fff6dc'),(142,'f3ccb1')],
        [(0,'282543'),(13,'424661'),(25,'6e8195'),(48,'abbdc8'),(72,'cadae1'),(108,'f1f7ea'),(142,'cab2ae')]][w])
    img=mix(img,'735277',.14*(1-ridge)*.8+.09*bell(u+12,18))
    img=tint(img,V([9,7,6]),np.cos(u*.083+.32*wash)*.65+bell(u-12,11))
    img=fold(img,(z-15-.084*k),.45,.72)
    img=mix(img,'563151',.52*bell(y-194,7.4)*bell(u,10.1))
    img=straw(img,x,y,seed,w,1.72)
    img=tide(img,x,z,w,7+w*17,seed,.69)
    # two nested chevrons
    v=y+.348*k+.28*mott+.31*wash
    val=.54+.068*ridge+.12*np.sin(.11*u+.3)+.04*wash+.08*bell(u-2,4)-.09*bell(u+3,7)
    paint=ink(h==3,val)
    alpha=edge(v,248,258)+edge(v,266,276)
    img=mix(img,'833641',.28*(bell(v-258.4,1)+bell(v-276.5,1)))
    img=mix(img,paint,alpha)
    img=mix(img,'ffffce',.56*(bell(v-248.5,.88)+bell(v-266.5,.88)))
    img=mix(img,'fffdeb',.57*bell(u-.5,1.)+.15*bell(u-2.6,2.7))
    img=mix(img,'955455',.18*bell(u+1.7,1.0))
    img=mix(img,'944042',.31*bell(d-3,1.7)*smooth(12,45,z))
    img=mix(img,'fff6d9',smooth(5,40,z)*(.98*bell(d-.2,1.65)+.31*bell(d-2.35,.76)))
    if w:
        for cx,cy,l in [(-36,271,4.25),(-30,277,1.86),(28,251,2.9)]+([(16,275,4.7),(9,268,1.93),(-4,232,3),(-19,254,1.74),(80,269,3.1)] if w==2 else []):
            img=dew(img,u-cx,cy-y,l)
    return tooth(img,x,y,seed,1.12)

def flag(x,y,h,w):
    u=(x-341)/160; v=237-y
    hemi=42.5*(1-sat(u)**1.47)+3*u
    d=hemi-abs(v)
    seed=777+w
    wash=noise(x,y,11.2,6.2,seed)
    wrinkle=u+.0018*v+.009*wash
    val=.50+.16*np.sin(10*wrinkle-.54)-.1*np.cos(15*wrinkle)+.0038*v+.042*wash
    val-=.28*bell(x-341,6.1)+.093*bell(x-352,2.)
    img=ink(h==3,val)
    img=mix(img,'813219' if h==2 else '19473f',.35*bell(d-2.7,.97))
    img=mix(img,'ffef96' if h==2 else 'd6fd7c',.78*bell(d-.36,1.49)+.54*bell(d+2,1.9))
    img=mix(img,'fff3a9',.55*bell(x-348,1.1))
    img=straw(img,x,y,seed,w,.5)
    img=flower(img,(x-390)/28.,(v-1)/26.,8,.191)
    if w:
        p=(x-341)-.17*v
        tear=bell(p-94,4)+bell(p-137,3.5)
        img=mix(img,'fff4be',tear*cut(d-6,6))
        if w==2:
            img=dew(img,x-373,v-18,3.7)
            img=dew(img,x-376,v-10,1.9)
    return tooth(img,x,y,seed,1.15)

def timber(x,y,h,w):
    u=(x-337)/168
    r=(y-293)/41
    ring=r*2*pi
    kn=3.8*bell(u-.29,.09)+2.3*bell(u-.70,.13)
    t=ring+.16*np.sin(14*u)+.084*np.cos(23*u)+kn*.084
    ray=.48-.19*np.cos(ring*2+.97)+.08*np.sin(3*ring-.34)+.10*np.cos(t*9+u*7)+.04*np.cos(t*19+u*17)
    ray-=.34*(bell(x-504,11)+bell(x-337,10))
    ray+=.16*bell(x-355,2)+.15*bell(x-368,1.5)
    img=ramp(ray,[(0,'4d2131'),(.23,'743521'),(.45,'ac5728'),(.67,'ea9847'),(.9,'ffd378')])
    img=mix(img,'623021',.78*edge(x,381,386))
    for t in [391,395,489,493]:
        img=mix(img,'512129',.7*bell(x-t,3.2))
        img=mix(img,ramp(ray+.2,[(0,'b15219'),(.60,'ed9f34'),(1,'ffe390')]),edge(x,t-1.52,t+1.48))
    return tooth(img,x,y,54,.83)

def nut(x,y):
    a=(x-6)/64*2*pi
    t=(233-y)/40
    img=ramp(t,[(0,'512832'),(.22,'9c3e15'),(.41,'c05d1f'),(.465,'4e1d19'),(.484,'9a471a'),(.54,'e67c1a'),(.85,'ffa832'),(.875,'9b390e'),(1.1,'ffc857')])
    img=tint(img,V([24,28,23]),np.cos(a*2)+.23*np.sin(a*6)+.2*np.cos(a*14+t*6))
    # Small staggered scales carved into the cap
    for row in range(3):
        u=np.cos(a*10+row*pi)
        mp=t-.54-row*.114+u*.044
        img=mix(img,'853318',.42*bell(mp,.025))
        img=mix(img,'ffdf6c',.68*bell(mp-.032,.028)*sat(u+.54))
    img=mix(img,'ffdfa0',.62*bell(t-.5,.024)+.44*bell(t-.961,.023))
    img=mix(img,'fff9b6',.97*bell(t-.73,.067)*sat(np.cos(2*a-.95)*10-9))
    return tooth(img,x,y,74,.83)

def panel(h,w,scale):
    y,x=np.mgrid[0:340*scale,0:512*scale].astype('f')
    x=(x+.5)/scale;y=(y+.5)/scale
    top=y[:,0]<185
    a=hull(x[top],y[top],h,w)
    x,y=x[~top],y[~top]
    b=peak(x,y,h,w)
    rect=y[:,0]<239; cols=x[0]<78
    b[:rect.sum(),:cols.sum()]=nut(x[rect][:,cols],y[rect][:,cols])
    b[(x>=78)&(x<107)&(y<215)]=C('ef9f40')
    rect=y[:,0]<288;cols=x[0]>331
    b[:rect.sum(),-cols.sum():]=flag(x[rect][:,cols],y[rect][:,cols],h,w)
    b[rect.sum():,-cols.sum():]=timber(x[~rect][:,cols],y[~rect][:,cols],h,w)
    return np.clip(np.concatenate([a,b]),0,255).reshape(340,scale,512,scale,3).mean(axis=(1,3))

def atlas(scale=2):
    # Render both inks using the same registration and brush marks
    rgb=np.empty((1024,1024,3),'f')
    for h in [2,3]:
        for w in [0,1,2]:
            xoff=512*(h-2);yoff=2+340*w
            rgb[yoff:yoff+340,xoff:xoff+512]=panel(h,w,scale)
    rgb[:2]=rgb[2]; rgb[-2:]=rgb[-3]
    img=bpy.data.images.new('Hedgerow',width=1024,height=1024,alpha=False,float_buffer=True)
    srgb=np.clip(rgb[::-1]/255,0.,1.)
    linear=np.where(srgb>.04045,((srgb+.055)/1.055)**2.4,srgb/12.92)
    rgba=np.ones((1024,1024,4),'f');rgba[:,:,:3]=linear
    img.pixels.foreach_set(rgba.ravel())
    img.update()
    sc=bpy.context.scene
    sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='JPEG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.quality=98
    sc.render.dither_intensity=0
    img.save_render(str(Path('tmp/paper.jpg').resolve()),scene=sc)
