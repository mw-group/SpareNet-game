#!/usr/bin/env python3
"""Rebuild the Snowball Meadow flipbooks. Run with python3 make.py next to paint/."""
from pathlib import Path
from math import sin, cos, pi, tau, sqrt, exp, floor, ceil, radians
import json
from base64 import b64encode
from io import BytesIO
import random
import sys
import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out"
OUT.mkdir(exist_ok=True)
ART = {}
FX = {}
RENDER = {}


def effect(name, count, seconds, loop, anchor, size, faces='camera', dim=256):
    FX[name] = dict(file=name+'.png', columns=4, rows=ceil(count/4), frames=count,
                    width=dim, height=dim, seconds=seconds, loop=loop,
                    anchor=anchor, size=size, faces=faces, blend='normal')
    def register(func):
        RENDER[name] = func
        return func
    return register


def sat(x):
    return min(1., max(0., x))


def ease(a,b,x):
    u = sat((x-a)/(b-a))
    return u*u*(3-2*u)


def bell(x,center,sigma):
    return exp(-.5*((x-center)/sigma)**2)


def ramp(lum, colors):
    keys, vals = zip(*colors)
    return np.stack([np.interp(lum, keys, band) for band in zip(*vals)], -1).astype('f')


def shrink(a):
    return (a[::2,::2]+a[1::2,::2]+a[::2,1::2]+a[1::2,1::2])*.25


def add_art(key, rgb, alpha):
    # Build a small premultiplied pyramid so a flake can diminish to a crumb.
    h,w = alpha.shape
    a = np.dstack((rgb*alpha[...,None], alpha)).astype('f')
    levels = []
    while True:
        levels.append(np.pad(a,((1,1),(1,1),(0,0))))
        if min(a.shape[:2]) < 8:
            break
        a = shrink(np.pad(a,((0,a.shape[0]%2),(0,a.shape[1]%2),(0,0))))
    ART[key] = (w,h,levels)


def cut(file, key, box, kind):
    im = Image.open(ROOT/'paint'/file).crop(box)
    raw = np.asarray(im,dtype='f')
    # Remove only the nearly transparent dust in the gutters.
    a = np.clip((raw[...,3]-10)/240,0,1)
    y,x = np.where(a>.04)
    region = np.s_[max(0,y.min()-2):y.max()+3, max(0,x.min()-2):x.max()+3]
    a, rgb = a[region], raw[region][:,:,:3]
    val = rgb @ np.array([.29,.56,.15],dtype='f')
    if kind in ['snow','crystal','cloud']:
        # Lift the snow whites while keeping the periwinkle reflected light.
        base = ramp(val,[(40,(57,49,108)),(100,(94,94,174)),(150,(143,151,220)),
                         (182,(183,188,238)),(209,(248,214,222)),(233,(255,237,212)),(255,(255,255,249))])
        mix = dict(snow=.48,crystal=.65,cloud=.44)[kind]
        rgb = (1-mix)*rgb + mix*base
        if kind=='snow':
            # Flecks in the packed surface travel with each lump, never the camera.
            bright=np.clip((val-96)*.008,0,1)
            rgb+=bright[...,None]*np.array([16,13,9],'f')
            rng=random.Random(key)
            speck=Image.new('L',(a.shape[1],a.shape[0]))
            pen=ImageDraw.Draw(speck)
            for _ in range(a.size//980):
                x,y=rng.randrange(a.shape[1]),rng.randrange(a.shape[0])
                if a[y,x]>.96:
                    r=rng.choice([.35,.5,.8,1,1.5,2.2])
                    pen.ellipse((x-r,y-r*.77,x+r,y+r*.77),rng.randint(60,221))
            light=np.asarray(speck.filter(ImageFilter.GaussianBlur(.5)),dtype='f')[...,None]/255.
            rgb+=light*(np.array([255,252,231],'f')-rgb)
        if kind=='crystal':
            rgb += np.clip((201-val)/3,0,13)[...,None]*np.array([-1.4,-1.,.8],'f')
        if kind=='cloud':
            rgb = .85*rgb+np.array([36,36,38],'f')
    if kind in ['thread','dot']:
        cols = {
            'red':[(74,29,62),(178,42,37),(238,70,36),(255,178,117)],
            'teal':[(38,38,88),(15,108,121),(29,176,170),(144,239,208)],
            'gold':[(127,47,55),(219,112,25),(255,186,38),(255,237,144)],
            'rose':[(125,46,88),(200,72,98),(255,133,133),(255,214,162)]}
        for shade, c in cols.items():
            keys = [25,65,100,145] if kind=='dot' else [24,81,136,202]
            add_art(key+shade, ramp(val,list(zip(keys,c))), a)
    if key=='wind':
        # Break up the hard upper edge of the wind brush with feathered pigment.
        rgb[a<.07]=[188,180,233]
        mask=Image.fromarray(np.uint8(a*255)).filter(ImageFilter.GaussianBlur(8))
        a=.22*a+.78*np.asarray(mask,dtype='f')/255
        x=np.linspace(0,1,a.shape[1],dtype='f')
        a*=np.minimum(1,4*(1-x))**1.4
    if key=='curl':
        add_art('coolcurl',np.array([98,94,182],'f'),a)
    if key=='glint':
        rgb = .25*rgb + .75*ramp(val,[(90,(79,78,157)),(175,(139,129,207)),
                       (211,(255,177,91)),(241,(255,241,170)),(255,(255,255,246))])
    add_art(key,np.clip(rgb,0,255),a)


def prepare():
    for row,(y0,y1,c1,c2,names) in enumerate([
            (0,430,452,864,'heap chunks ball'),(430,810,451,900,'hole slab nugget'),
            (810,1254,440,811,'puff roll wind')]):
        for k,l,r in zip(names.split(), [0,c1,c2],[c1,c2,1254]):
            cut('snow.png',k,(l,y0,r,y1),'cloud' if row==2 else 'snow')
    for row,(y0,y1,c1) in enumerate([(0,426,420),(426,850,420),(850,1254,366)]):
        for j,(l,r) in enumerate([(0,c1),(c1,843),(843,1254)]):
            k='ice'+str(row*3+j) if row<2 else ['dot','thread','star'][j]
            cut('wool.png',k,(l,y0,r,y1),'crystal' if row<2 else k)
    for i,k in enumerate(['flame','lick','gold','curl','scroll','glint']):
        x=[0,440,895,1254] if i<3 else [0,360,810,1254]
        y=[0,570,1254]
        cut('heat.png',k,(x[i%3],y[i//3],x[i%3+1],y[i//3+1]),'cloud' if i in (3,4) else k)
    y,x = np.mgrid[-1:1:128j,-1:1:128j].astype('f')
    for k,c in dict(shade=(89,83,168),warm=(255,179,98),
                    blue=(150,160,225),light=(255,246,182)).items():
        add_art(k,np.array(c,'f'),np.maximum(0,1-x*x-y*y)**3)


class Frame:
    """World positions in frame pixels, angles clockwise in degrees."""
    def __init__(self, dim, ss):
        self.ss = ss
        self.dim = dim
        self.buf = np.zeros((dim*ss,dim*ss,4),'f')

    def put(self,k,x,y,w,h=None,rot=0,op=1,flip=False,warp=None,pad=0,soft=1):
        if w<.35 or op<.004:
            return
        iw,ih,levels = ART[k]
        h = w*ih/iw if h is None else h
        if h<.35:
            return
        s = self.ss
        lod = min(len(levels)-1, max(0, np.log2(soft*min(iw/w,ih/h)/s)))
        level = floor(lod)
        tw,th = iw/2**level,ih/2**level
        c,d = cos(radians(rot)), sin(radians(rot))
        rx = .5*w + pad + 1.6*w/tw
        ry = .5*h + pad + 1.6*h/th
        dx = abs(c)*rx+abs(d)*ry
        dy = abs(c)*ry+abs(d)*rx
        l,r = max(0,floor((x-dx)*s)), min(self.dim*s,ceil((x+dx)*s))
        t,b = max(0,floor((y-dy)*s)), min(self.dim*s,ceil((y+dy)*s))
        if l>=r or t>=b:
            return
        X=(np.arange(l,r,dtype='f')[None,:]+.5)/s-x
        Y=(np.arange(t,b,dtype='f')[:,None]+.5)/s-y
        u=(X*c+Y*d)/w
        v=(Y*c-X*d)/h
        if warp is not None:
            u,v=warp(u,v)
        # Continuous mip selection prevents a tilting flake from popping
        # between sharp and soft versions as its projected width changes.
        U=(.5-u if flip else .5+u)*tw
        V=(.5+v)*th
        def sample(tex,scale):
            tx=np.clip(U*scale+.5,0,tex.shape[1]-1.0001)
            ty=np.clip(V*scale+.5,0,tex.shape[0]-1.0001)
            i,j=tx.astype('i'),ty.astype('i')
            fx=(tx-i.astype('f'))[...,None]
            fy=(ty-j.astype('f'))[...,None]
            return ((tex[j,i]*(1-fx)+tex[j,i+1]*fx)*(1-fy) +
                    (tex[j+1,i]*(1-fx)+tex[j+1,i+1]*fx)*fy)
        src=sample(levels[level],1)
        if lod>level:
            src+=(sample(levels[level+1],.5)-src)*np.float32(lod-level)
        src*=sat(op)
        dst = self.buf[t:b,l:r]
        dst *= 1-src[...,3:]
        dst += src

    def finish(self):
        a = self.buf if self.ss==1 else shrink(self.buf)
        rgb = a[:,:,:3]/np.maximum(a[:,:,3:],1.e-7)
        alpha = np.clip(a[:,:,3]*255+.5,0,255).astype('uint8')
        return Image.fromarray(np.dstack((np.clip(rgb+.5,0,255).astype('uint8'),alpha)))


def bleed(frame):
    # Push-pull fill across ALL zero-alpha pixels, separately per cell.
    a = np.array(frame)
    live = a[:,:,3]>0
    if not live.any():
        a[:,:,:3] = (211,192,221)
    else:
        c = a[:,:,:3].astype('f')
        masks = [live]
        levels = [c]
        while not masks[-1].all():
            m = masks[-1].astype('f')
            den = shrink(m)
            levels.append(shrink(levels[-1]*m[...,None])/np.maximum(den[...,None],1e-6))
            masks.append(den>0)
        fill = levels.pop()
        masks.pop()
        while masks:
            keep = masks.pop()
            lo = levels.pop()
            fill = np.where(keep[...,None],lo,fill.repeat(2,0).repeat(2,1))
        # The two texels nearest the silhouette inherit actual boundary colours.
        for _ in range(3):
            cpad = np.pad(c*live[...,None],((1,1),(1,1),(0,0)))
            mpad = np.pad(live.astype('f'),1)
            def cross(z):
                return z[1:-1,2:]+z[2:,1:-1]+z[:-2,1:-1]+z[1:-1,:-2]
            weight = cross(mpad)
            c = np.where(live[...,None],c,cross(cpad)/np.maximum(1,weight[...,None]))
            live = live | (weight>0)
        a[:,:,:3] = np.where(live[...,None],c,fill)+.5
    return Image.fromarray(a)


@effect('snowfall',16,6,True,[.5,.5],7.2,dim=512)
def snowfall(f,t):
    # Each current carries n flakes. Advancing a cycle permutes the n samples.
    rng = random.Random(137)
    for i in range(17):
        n = rng.choice((3,4,4,5))
        p,q,off = rng.random()*tau,rng.random()*tau,rng.random()
        scale = rng.uniform(10,23)
        key = rng.choice(('ball','ball','puff','ice0','ice1','ice3','ice5','nugget'))
        for j in range(n):
            z = tau*((j+off+t)/n%1)
            x = (16+i*30+13*sin(p+z*2)+10*cos(q+z)+7*cos(z*3+p)+7*sin(t*tau+p))%512
            y = (512*z/tau+8*sin(z*2+q)+6*cos(z+p))%512
            w = scale*(.95+.22*sin(q+z*2)+.08*cos(p+z*3))
            edge = min(x,y,512-x,512-y)
            grow = ease(6,14+w*.64,edge)
            w *= grow
            if w<=.5:
                continue
            angle = sin(p+z*3)*29
            a = (.78+.12*cos(3*z+q))*grow
            f.put('shade',x+.04*w,y+.07*w,w*1.57,w*1.46,op=.5*a)
            f.put(key,x,y,w,w*(.89+.1*cos(z*3+p)),angle,a,soft=2.65)


def crystal_poses(t):
    # A sixth of a cycle for each handover. Phases balance the projected
    # area of the six different cuts and keep drifting neighbours apart.
    lanes=[(102,0,94,2.131),(272,2,78,1.448),(403,4,97,-1.779),
           (123,3,85,1.076),(371,1,82,-.31),(214,5,77,-1.255)]
    for i,(lane,idx,base,swing) in enumerate(lanes):
        u = (t+(i+.44)/6)%1
        phase = u*tau+swing
        a = ease(0,1/6,u)*ease(1,5/6,u)
        x = lane+29*sin(phase)+10*sin(2*phase+.5)
        y = 65+382*u+8*sin(phase*2)
        w = base*(.90+.1*a)*(.955+.067*sin(phase+.4))
        h = w*(.83+.17*sin(phase*2+.3))
        tilt = 28*sin(phase+.6)+10*sin(2*phase)+i*7
        yield x,y,w,h,tilt,a,idx


@effect('snowfall-near',16,6,True,[.5,.5],3.6,dim=512)
def near(f,t):
    for pose in crystal_poses(t):
        paint_crystal(f,*pose)


def paint_crystal(f,x,y,w,h,tilt,a,idx):
    f.put('shade',x+1,y+w*.06,w*1.39,h*1.4,tilt,.48*a)
    f.put('ice'+str(idx),x,y,w,h,tilt,.96*a,soft=1.82)


def crystal_crops(t):
    tracks=[]
    for pose in crystal_poses(t):
        f=Frame(512,1)
        paint_crystal(f,*pose)
        box=Image.fromarray(f.buf[...,3]>.012).getbbox()
        tracks.append([round(v,3) for v in pose[:5]]+[box])
    return tracks


@effect('glitter',16,4,True,[.5,.5],1.35,'ground')
def glitter(f,t):
    for i,(x,y,w,p) in enumerate([(70,88,23,.01),(172,154,30,.13),(105,202,18,.24),
             (202,66,25,.39),(51,164,28,.52),(129,44,19,.62),(122,133,23,.76),(202,198,22,.91)]):
        for j in range(2 if i in [0,1,4,6] else 1):
            u = (t-p-.056*j+.5)%1-.5
            a = ease(.273-.057*j,0,abs(u))
            d = w*(.4+.6*a)*(.43 if j else 1)
            X,Y = x+j*(14 if i%2 else -16),y+j*13
            if a<.005:
                continue
            f.put('shade',X+1,Y+1,d*2.22,d*1.9,op=.245*a)
            f.put('warm',X,Y,d*1.21,d*1.4,op=.43*a)
            twist=9*sin(i*5+u*4)
            f.put('glint',X,Y,d*1.22,d*1.6,twist,a)
            f.put('light',X-.45,Y,d*.46,d*.55,op=.76*a)


@effect('breath',10,1,False,[.09,.64],.72)
def breath(f,t):
    s = 1-(1-t)**2.5
    x,y = 42+124*s, 163-23*s-61*t*t
    fade = ease(1,.49,t)
    turn = -12-58*t*t
    w = (53+55*ease(-.04,.32,t)-14*ease(.36,.7,t))*sqrt(fade)
    h = w*(.65+.28*ease(.04,.42,t))
    f.put('blue',x+3,y+6,w*1.55,h*1.56,op=.42*fade)
    f.put('puff',x,y,w,h,turn,.78*fade,soft=2.3)
    curl = ease(.04,.55,t)
    f.put('scroll',x+w*.16,y-h*.16,w*.68,h*.91,47-106*curl,.76*curl*fade,flip=True)
    # A little chain rolls around the leading edge, then comes apart.
    for i in range(12):
        a = i*2.4-t*3
        b = ease(.04,.48,t)*ease(1-.09*(i%3),.52,t)
        r = (16+59*t)*(.78+.2*cos(i*4))
        d = (11+28*(i%4==1)+11*sin(i*2)**2)*sqrt(b)
        f.put('puff' if i%2 else 'ball',x+r*cos(a)-20*t,y+.81*r*sin(a),d,
              rot=turn*.5,op=b*.65,soft=2.2)
    for i in range(3):
        k = ease(.62-.08*i,.1,t)
        f.put('puff',x-(24+i*14)*s-14,y+8+i*4,29*k,rot=-16,op=.57*k,soft=2.2)


@effect('drift',16,4,True,[.5,.63],2.35)
def drift(f,t):
    rng = random.Random(243)
    p=t*tau
    for j in [0,1,2]:
        def stream(u,v):
            return u, v+.24*np.cos(4.6*u-p+1.8*j)+.64*u
        a=.44+.11*sin(p-2*j)
        x=127+6*sin(p+2*j)
        y=142-9*j+4*sin(p-1.1*j)
        f.put('wind',x,y,198-16*j,23+6*j,3-3*j,a,warp=stream,pad=34,soft=3.1)
    for i in range(14):
        z = (t+rng.random())%1
        a = sin(pi*z)**1.4
        p = rng.random()*tau
        w = (69+rng.random()*74)*(.16+.84*a)
        x = 30+176*z
        y = 163-(22+13*sin(p))*sin(pi*z)-28*z+9*sin(2*pi*z+p)
        f.put('blue',x,y+6,w*1.20,w*.5,-9,.32*a)
        f.put('puff',x,y,w*.85,w*(.13+.12*sin(p)**2),-14+16*z,.33*a,soft=3)
    for i in range(111):
        z = (t+rng.random())%1
        a = sin(pi*z)**1.3
        x = 16+221*z
        y = 151+22*rng.random()-40*z-sin(z*pi)*rng.uniform(-12,67)
        w = rng.uniform(1.3,8)*(.38+.62*a)
        f.put('ball' if i%3 else 'puff',x,y,w*1.24,w*.91,-16,.85*a,soft=2.3)


def crumbs(f,x,y,width,seed,t,amount,reach,height,duration=1):
    rng = random.Random(seed)
    for i in range(amount):
        d = rng.uniform(.3,1)*width
        dx = rng.uniform(-reach,reach)
        dy = rng.uniform(.16,1.)*height
        u = (t-rng.uniform(-.03,.11))/rng.uniform(.64*duration,duration)
        if 0<=u<1:
            live = ease(1,.4,u)
            f.put(['nugget','ball','ball','chunks'][i%4],x+dx*(.17+.83*u),
                  y-4*dy*u*(1-u)+7*sin(i),d*sqrt(live),rot=dx*.9*u,op=sqrt(live))


@effect('branch',14,1.4,False,[.5,.13],1.95,dim=512)
def branch(f,t):
    frame = t*13
    floor_y = 411
    # Each piece has its own release and impact. Lumps are stacked back to front.
    load = [('nugget',320,64,106,1.7,8.7,72),('chunks',173,77,141,1,7,-70),
            ('ball',255,68,135,.5,7.5,3),('slab',308,88,156,.2,6.9,37),
            ('heap',212,69,177,.8,7.7,-28),('ball',260,86,72,2.4,9.6,28),
            ('ball',131,83,48,1.3,8.1,-67),('nugget',370,78,59,2.9,10.6,45)]
    for i,(k,x0,y0,w,release,impact,dx) in enumerate(load):
        u = sat((frame-release)/(impact-release))
        post = max(frame-impact,0)
        squash = bell(frame,impact+.05,.4)
        end = ease(2.38,.15,post)
        h = w*ART[k][1]/ART[k][0]*(.76+.15*u)
        fall = u**2
        x = x0+dx*(u+.18*post)
        y = y0+(floor_y-y0)*fall -22*sin(pi*sat(post/2.3))
        y -= h*end*(.34-.18*squash)*fall
        d = w*sqrt(end)
        f.put('shade',x,floor_y,d*1.5,d*.34,op=.29*fall*end)
        spin=(16 if k=='slab' else 4*sin(i*2))+dx*u*.72
        spin=spin*ease(1,.8,u)+(12 if k=='slab' else 2)*(1-ease(1,.8,u))
        f.put(k,x,y,d*(1+.13*squash),h*end*(1-.48*squash),spin,op=sqrt(end))
    # One small passenger comes unstuck later than the main load.
    u=sat((frame-4.8)/6.35)
    late=max(0,frame-11.15)
    f.put('ball',223-45*u-12*late,86+316*u*u-32*sin(pi*sat(late/1.85)),
          32*ease(1.85,.7,late),rot=-57*u)
    rng = random.Random(420)
    for i in range(32):
        u = (frame-rng.uniform(-.5,3.6))/rng.uniform(5.4,7.7)
        x= rng.uniform(128,384)
        d=rng.uniform(5,21)
        if 0<u<1:
            f.put('ball' if i%3 else 'nugget',x+(x-257)*u*.43,
                   84+314*u*u,d*(.83-.25*u),rot=u*i*12,op=ease(0,.13,u)*ease(1,.86,u))
    for i,(x,land) in enumerate([(186,6.55),(326,6.45),(126,7.3),(372,8.3),(244,8),(417,10.4)]):
        u=(frame-land)/(4.65 if i<5 else 2.45)
        if 0<=u<1:
            a=ease(1,.32,u)
            w=(73+89*u)*sqrt(a)*(.55 if i==5 else 1)
            f.put('puff',x+(x-256)*.29*u,402-47*u,w,w*(.38+.48*u),-5,.78*a,soft=2.2)
            crumbs(f,x,408,19 if i<5 else 11,100+i,u,15,107 if i<5 else 57,88 if i<5 else 49)


@effect('cocoa',12,3,True,[.5,.89],.52)
def cocoa(f,t):
    # Heat flows up both strands. Waves travel away from the two fixed roots.
    p=t*tau
    for j in [1,0]:
        def waft(u,v):
            q=.5-v
            dx=.14*q*np.sin(p-6*q+2.4*j)+.061*np.sin(2*p-9*q+j)*q
            return u-dx, v+.021*np.sin(6*q-p)*np.sin(q*pi)
        h=148-33*j+10*sin(p+2*j)
        x=112+38*j
        w=52-14*j+4*cos(p+.8+j)
        f.put('shade',x+2,226-h*.51,w*1.6,h*1.27,op=.18)
        f.put('coolcurl',x+(2*j-1)*3+1.6,227-h*.5,w,h,op=.44-j*.09,flip=bool(j),
              warp=waft,pad=16,soft=2.35)
        f.put('curl',x+(2*j-1)*3,226-h*.5,w,h,op=.79-j*.19,flip=bool(j),
              warp=waft,pad=16,soft=1.7)
        u=(t+.28+.58*j)%1
        a=sin(pi*u)**1.6
        f.put('curl',x-2+14*sin(2.4*u+j),122-85*u,25*a,78*a,
              -16+68*u,.56*a,flip=not j,soft=1.9)


@effect('fire',16,2.4,True,[.5,.88],.95,'up')
def fire(f,t):
    p=t*tau
    f.put('shade',129,218,189,44,op=.63)
    f.put('warm',126,164,226,178,op=.34)
    def tongue(k,x,y,w,h,phase,lean,flip=False,op=1):
        q=p+phase
        h=h*(1+.067*sin(q)+.028*sin(2*q+.4))
        w=w*(1-.045*sin(q)+.032*sin(2*q-1))
        def move(u,v):
            z=.5-v
            sway=.21*np.sin(p-2.2*z)+.155*np.sin(q-5.5*z)+.075*np.cos(2*q-8*z)
            return (u-(lean+sway)*z**2)/(1+.075*np.sin(7*z-q)*z),v+.022*np.sin(6*z-q)*np.sin(z*pi)
        f.put(k,x,y-h*.5,w,h,op=op,flip=flip,warp=move,pad=int(w*.49))
    tongue('lick',161,213,88,136,2.4,.08,True)
    tongue('lick',91,216,91,98,1.5,-.11)
    tongue('flame',124,225,144,183,.56,-.05)
    tongue('gold',121,217,62,94,3.8,.06,False,.86)
    for i in range(6):
        u=(t+i*.381)%1
        x=[62,194,89,172,53,191][i]+12*sin(4*u+i)
        y=155-123*u+10*sin(i)
        a=sin(pi*u)**1.3
        f.put('warm',x,y,20*a,24*a,op=.38*a)
        f.put('gold' if i%3 else 'lick',x,y,(5+3*(i%2))*a,(10+6*(i%2))*a,rot=23*sin(i+u*7),op=.97*a)


@effect('smoke',16,6,True,[.32,.9],1.85)
def smoke(f,t):
    p=t*tau
    # Successive billows wind around a shared rising column.
    for i in reversed(range(4)):
        u=(i+t)/4
        q=u*8.4-p
        x=81+86*u**1.77+17*sin(8*u-.2)*u+9*sin(q)
        y=224-183*u
        a=ease(0,.118,u)*ease(1,.704,u)
        w=(32+75*sin(u*1.92))*(1+.113*cos(q))*sqrt(a)
        # A trailing lobe rolls under a larger crest at each bend.
        f.put('blue',x+3,y+4,w*1.21,w,op=.44*a)
        f.put('puff',x-6*sin(q),y+6,w,w*.93,rot=24*sin(q),op=.82*a,soft=1.55)
        f.put('roll',x+w*.11*cos(6*u),y-6,w*.88,w*.9,rot=55-167*u+16*sin(q),
              op=.85*a,flip=True,soft=1.25)
    for i in range(3):
        u=(t+i/3)%1
        x=110+94*u
        y=139-105*u
        a=sin(pi*u)**2
        f.put('puff',x+12*sin(6*u),y,30*a,rot=-u*39,op=.46*a)
    f.put('puff',83+4*sin(p),202,35+3*sin(p),40,rot=29*sin(p),op=.65)
    f.put('puff',81,219,29+3*sin(p),28,op=.79)


@effect('confetti-flag',14,1.2,False,[.5,.86],1.28)
def confetti(f,t):
    rng=random.Random(550)
    for i in range(29):
        delay = rng.uniform(-.116,.12) if i!=28 else .25
        angle = (i*2.3999+.44)
        reach = sin(angle)*rng.uniform(48,111)
        up = rng.uniform(105,197)-abs(reach)*.22
        life = rng.uniform(.8,1) if i!=28 else 1
        u = (t-delay)/(life-delay)
        phase = rng.random()*tau
        shade=['red','teal','gold','teal','red','rose','gold'][i%7]
        size = rng.uniform(.72,1.22)
        if not 0<=u<1:
            continue
        x=128+reach*(1-(1-u)**2.7)+6*sin(phase+u*8)*u
        y=220-up*(4*u*(1-u))**.92
        a = ease(-.085,.09,u)*ease(1,.68 if i!=28 else .82,u)
        s = size*sqrt(a)
        angle = sin(phase)*61+(165+36*sin(3*i))*u*(-1 if i%2 else 1)
        tip = .33+.67*abs(cos(phase+u*4))
        if i%4==0:
            def bend(x,y):
                return x,y+.12*np.sin(6*x+u*8+phase)
            f.put('thread'+shade,x,y,38*s,18*s*(.45+.55*tip),angle,a,
                  flip=bool(i%3),warp=bend,pad=4)
        elif i%9==1:
            f.put('star',x,y,21*s,21*s*(.6+.4*tip),angle,a)
        else:
            f.put('dot'+shade,x,y,12*s,12*s*tip,angle,a)
    crumbs(f,128,218,11,273,t,15,67,61,.47)
    # A straggler sails back down after the spray.
    u=sat((t-.245)/.755)
    d=15*ease(0,.18,u)*ease(1,.82,u)
    f.put('dotred',130+61*u+9*sin(tau*u),216-118*4*u*(1-u),d,d*.83,rot=255*u)


@effect('spawn',14,1,False,[.5,.69],1.75,dim=512)
def spawn(f,t):
    fr = t*13
    s = ease(2.2,4.1,fr)
    close = ease(8.5,13,fr)
    lift = ease(-.2,2.2,fr)
    h = 139+88*lift
    y=350
    w=(274-25*lift+50*s)*(1-close**1.6)
    f.put('shade',268,381,w*1.36,w*.4,op=.54*(1-close))
    if s>0:
        def pinch(u,v):
            # First the bank slumps inwards, then the last dimple fills.
            r2=u*u*4+(v+.057)**2*4
            gain=1+1.95*close*np.maximum(0,1-r2)**2
            return u*gain,(v+.057)*gain-.057
        f.put('hole',256,345+14*close,w,w*(.46+.09*(1-close)),
              op=sqrt(s),warp=pinch)
    if s<1:
        f.put('heap',256,y-h*.27-54*s,w*(1-.29*s),h*(1-s*.71),op=1-s)
    # The two shoulders of the heap stretch and fly apart.
    for j in [-1,1]:
        u=sat((fr-1.8)/6.8)
        a=ease(1,.39,u)
        wj=(65+57*lift)*sqrt(a)
        f.put('chunks' if j==1 else 'slab',256+j*(85+89*u),353-51*lift-158*sin(pi*u)+36*u,
              wj,wj*(.62+.26*sin(u*pi)),(12 if j==-1 else -6)+j*117*u,op=a,flip=j==1)
    rng=random.Random(9123)
    for i in range(50):
        delay=rng.uniform(1.85,3.8)
        u=(fr-delay)/rng.uniform(5.2,9.4)
        theta=i*2.399
        r=rng.uniform(114,224)
        height=rng.uniform(30,215)
        d=rng.uniform(7,26)*(1.76 if i%6==2 else 1)
        if 0<u<1:
            radius=81+(r-81)*(1-(1-u)**1.6)
            x=256+radius*cos(theta)
            y=327+radius*.42*sin(theta)-4*height*u*(1-u)
            a=ease(1,.61,u)
            f.put(['ball','nugget','chunks','ball'][i%4],x,y,d*sqrt(a),rot=90*u*cos(theta),op=sqrt(a))
    for i in range(9):
        u=(fr-2.8-.45*sin(i*2))/5.2
        if 0<u<1:
            a=ease(1,.23,u)*ease(0,.16,u)
            r=102+u*110
            f.put('puff',256+r*cos(tau*i/9),335+.44*r*sin(tau*i/9)-50*u,
                  94*sqrt(a),62*sqrt(a),op=a*.65,soft=2.2)
    if close>0:
        crumbs(f,258,368,19,528,(fr-8.5)/4.5,13,87,62)
        u=(fr-9)/4
        f.put('nugget',231-63*u,366-156*u*(1-u),25*(1-u*u),rot=-74*u)


@effect('pick',8,.4,False,[.5,.5],.66,'ground')
def pick(f,t):
    rng = random.Random(1901)
    if t==1:
        return
    for j in range(21):
        angle=j*2.4
        r=29+56*(1-(1-t)**3)+9*sin(5*j)
        a=ease(.84,.27,t)
        f.put('ball',128+r*cos(angle),128+r*sin(angle),a*(4+3*sin(4*j)**2),op=a)
    for i in range(28):
        ang = tau*i/28+rng.uniform(-.07,.07)
        r = rng.uniform(78,110)
        d = rng.uniform(6,14)*(1.85 if i%3==1 else 1)
        end = rng.uniform(.58,.99)
        u=(t-rng.uniform(-.13,.04))/end
        if i==4:
            u=t
            d=24
        if 0<=u<1:
            a=ease(1,.4 if i!=4 else .74,u)
            z=sin(pi*u)
            radius=28+(r-28)*(1-(1-u)**2)
            x=128+radius*cos(ang)
            y=128+radius*sin(ang)
            w=d*(.84+.32*z)*sqrt(a)
            f.put('shade',x+2,y+3,w*1.8,w*1.4,op=.62*a)
            f.put(['nugget','chunks','ball'][i%3],x,y,w,rot=54*u*cos(ang),op=sqrt(a))


def build(name, draft=False):
    info=FX[name]
    n=info['frames']
    dim=info['width']
    sprite=Image.new('RGBA',(4*dim,info['rows']*dim),(211,192,221,0))
    for j in range(n):
        frame=Frame(dim,1 if draft or dim==512 else 2)
        RENDER[name](frame,j/(n if info['loop'] else n-1))
        img=frame.finish()
        box=img.getbbox()
        if box and min(box[0],box[1],dim-box[2],dim-box[3])<6:
            raise ValueError(f'{name} frame {j+1} has insufficient padding at {box}')
        if not draft:
            if j==0 and info['loop']:
                check=Frame(dim,frame.ss)
                RENDER[name](check,1)
                assert np.max(np.abs(frame.buf-check.buf))<.02, name
            if j==n-1 and not info['loop']:
                assert box is None, name
            img=bleed(img)
        sprite.paste(img,(j%4*dim,j//4*dim))
    sprite.save((ROOT/'study' if draft else OUT)/info['file'], compress_level=1 if draft else 6)
    print(name,flush=True)


# Four beats, in sheet order. The contact print is kept free of type.
BEATS = dict(zip(FX,[
    (0,4,8,12), (1,5,9,13), (1,5,8,13), (0,2,5,7),
    (0,4,8,12), (0,5,7,10), (1,4,7,10), (2,6,10,14),
    (0,4,8,12), (1,3,6,9), (1,4,8,11), (0,1,2,4)
]))


def backgrounds(size):
    # The boards use a little unoccupied patch of the supplied meadow.
    im = Image.open(ROOT/'refs/field.png').convert('RGB').crop((57,1521,230,1694))
    im = im.resize((size,size),Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(size/140))
    light = Image.blend(im,Image.new('RGB',im.size,'#fff1ec'),.57)
    dark = ImageOps.colorize(im.convert('L'),'#211c38','#46304b',blackpoint=130,whitepoint=250)
    return light,Image.blend(dark,Image.new('RGB',im.size,'#292034'),.53)


def contact():
    side=320
    gutter=6
    board=Image.new('RGB',(side*4+gutter*5,(side+gutter)*len(FX)+gutter),'#fff5e7')
    grounds=backgrounds(side)
    for i,(name,frames) in enumerate(BEATS.items()):
        sheet=Image.open(OUT/FX[name]['file'])
        d=sheet.width//4
        for j,idx in enumerate(frames):
            x,y=idx%4*d,idx//4*d
            cell=sheet.crop((x,y,x+d,y+d)).resize((side,side),Image.Resampling.LANCZOS)
            ground=grounds[j//2].copy()
            ground.paste(cell,(0,0),cell)
            board.paste(ground,(gutter+j*(side+gutter),gutter+i*(side+gutter)))
    board.save(OUT/'sheet.jpg',quality=94,subsampling=0,optimize=True)


def embedded(img,fmt):
    blob=BytesIO()
    img.save(blob,fmt,quality=94)
    return 'data:image/'+fmt.lower()+';base64,'+b64encode(blob.getvalue()).decode('ascii')


def publish():
    contact()
    (OUT/'effects.json').write_text(json.dumps(FX,indent=2)+'\n',encoding='utf8')
    light,dark=backgrounds(448)
    motif=Frame(128,2)
    motif.put('ice4',64,64,108,108,rot=13)
    html=(ROOT/'preview.template.html').read_text(encoding='utf8')
    html=html.replace('__EFFECTS__',json.dumps(FX)).replace('__LIGHT__',embedded(light,'JPEG'))
    # Align corresponding cutouts during optional in-between playback.
    poses=[crystal_crops(i/16) for i in range(16)]
    html=html.replace('__POSES__',json.dumps(poses,separators=(',',':')))
    html=html.replace('__NIGHT__',embedded(dark,'JPEG')).replace('__ICE__',embedded(motif.finish(),'PNG'))
    (OUT/'preview.html').write_text(html,encoding='utf8')
    (OUT/'notes.md').write_text(NOTES,encoding='utf8')


NOTES = """# Snowball Meadow

Open `preview.html` alongside the PNGs. Snow is on the left and dusk on the right. One-shots rest briefly between plays. Turn off **Blend loops** for exact frame playback. The preview aligns the falling flakes between frames when blending is on. The contact print follows the order in `effects.json`, with four successive moments per row.

Anchors use the top left as (0, 0). Widths in metres refer to the whole square and are starting values for a 5–7 m camera. Use straight alpha and normal blending to keep the cool shadows on bright snow. Fire stands upright. The hole is already foreshortened for a camera-facing plane. Only the far snowfall tiles.

The six-second snow loops have 16 samples. Individual steps show most on the near crystals when frame blending is off. Very bright snow can still swallow the tip of a steam curl or the smallest glint. The branch impact assumes a fixed drop of about 1.3 m. Scale and placement still need a check in the game.

Rebuild offline with `python3 make.py` from the parent folder. Keep `paint/`, `refs/field.png` and `preview.template.html` with the script.
"""


if __name__=='__main__':
    prepare()
    draft = '--draft' in sys.argv
    selected=[name for name in FX if name in sys.argv]
    if draft:
        (ROOT/'study').mkdir(exist_ok=True)
    if '--boards' not in sys.argv:
        for name in selected or FX:
            build(name,draft)
    if not draft:
        publish()
