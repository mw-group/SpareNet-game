"""Rebuild the Snowball Meadow effects from the two local paintings.
Run python3 make.py in this folder. Only Pillow and NumPy are needed.
Coordinates in the choreography are on a 256-unit square, with y down.
"""
import base64
from dataclasses import dataclass
from functools import lru_cache
import io
import json
from math import cos, sin, pi, tau, radians, ceil, floor
from pathlib import Path
import random
import sys

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'out'
PAINT = ROOT / 'paint'
REVIEW = ROOT / 'review'
R = Image.Resampling
TW = 256


def sat(x):
    return max(0., min(1., x))


def smooth(a, b, x):
    u = sat((x-a)/(b-a))
    return u*u*(3-2*u)


def ease(u):
    return 1 - (1-sat(u))**2


def path(f, *values):
    i = min(len(values)-2, max(0, int(f)))
    return values[i] + (values[i+1]-values[i])*sat(f-i)


def rand(n):
    return random.Random(n)


def field(size, cells, seed):
    w, h = size
    gen = np.random.default_rng(seed)
    plane = gen.standard_normal((max(2,round(cells*h/w)),cells), dtype=np.float32)
    return np.asarray(Image.fromarray(plane).resize(size, R.BICUBIC))


def fleck(size, seed):
    return (field(size, 7, seed) * .36 + field(size, 19, seed+1) * .29 +
            field(size, 44, seed+2)*.21 + field(size, 100, seed+3)*.14)


def byte(values):
    return np.clip(values+.5, 0, 255).astype(np.uint8)


def powder(seed):
    # A lit bank of tiny soft particles in object coordinates. Its core and
    # wisps travel together. No noise is sampled in screen space or in time.
    w = 256
    size = (w,w)
    y,x = np.mgrid[-1:1:w*1j,-1:1:w*1j].astype(np.float32)
    rng = rand(seed)
    v = fleck(size, seed)
    grit = field(size,174,seed+10)
    d = np.hypot(x*1.04,y*1.08)
    mass = .67 - d
    for k in range(9):
        angle = k*tau/9 + rng.uniform(-.23,.23)
        r = rng.uniform(.3,.56)
        lobe = rng.uniform(.18,.37) - np.hypot(x-r*cos(angle),y-r*sin(angle))
        mass = np.maximum(mass, lobe) + np.maximum(.104-np.abs(mass-lobe),0)**2/.416
    rough = mass + .088*v + .027*grit
    fog = np.clip(.42 + rough*2.9,0,1)
    fog = fog*fog*(3.-2.*fog)*np.clip((.99-d)*6,0,1)
    height = np.sqrt(np.clip(mass+.08+.023*v,0,1))
    dy,dx = np.gradient(np.asarray(Image.fromarray(byte(height*250)).filter(
        ImageFilter.GaussianBlur(6)), dtype=np.float32))
    val = np.clip(.55-.54*y-.23*x+.057*(dx+1.3*dy)+.044*v+.028*grit,0,1)
    rgb = np.stack([np.interp(val,[0,.24,.52,.78,1],c) for c in
                    ([99,153,219,255,255],[88,142,192,222,249],[171,207,230,215,232])],axis=-1)
    im = Image.fromarray(byte(np.dstack((rgb, fog*255))))
    return im.crop(im.getbbox())


def split_cake(im):
    # One ragged fracture shared by both halves. Paint the exposed edge of
    # the cut with a narrow bevel and a cool recessed wall.
    a = np.asarray(im).astype(np.float32)
    h,w = a.shape[:2]
    y,x = np.mgrid[:h,:w]
    seam = w*(np.interp(y/h,[0,.16,.30,.37,.53,.65,.81,1],
                            [.53,.57,.46,.48,.41,.50,.48,.54])) + 2.3*np.sin(.13*y)
    for sign, key in [(-1,'port'),(1,'starboard')]:
        b = a.copy()
        d = sign * (x-seam)
        b[:,:,3] *= np.clip(d+.5,0,1)
        tone = (np.array([112,100,164]) if sign<0 else np.array([255,225,204]))
        mix = (np.clip((9-d)/8,0,1)*.86)[...,None]
        b[:,:,:3] = b[:,:,:3]*(1-mix) + tone*mix
        yield key, Image.fromarray(byte(b))


def load_art():
    art = {}
    for plate, names in [
        ('snow','ball shard clod burst cake flower mound breaker dash'),
        ('wool','gold red teal flake cloud dot twist loop crimp')]:
        src = Image.open(PAINT/(plate+'.png')).convert('RGBA')
        n = src.width//3
        for i,name in enumerate(names.split()):
            x,y = i%3*n, i//3*n
            # The cloud and orange wool extend a few fibres across the gutter.
            left = x-6 if name in ('cloud','crimp') else x
            right = x+n-6 if name in ('flake','loop') else x+n
            p = np.asarray(src.crop((left,y,right,y+n))).astype(np.float32)
            lo,hi = (48,242) if plate=='snow' else (116,236)
            p[...,3] = (p[...,3]-lo)*255/(hi-lo)
            if plate=='snow' or name=='flake':
                # Widen the paint's peach to periwinkle range for bright terrain.
                p[...,:3] = (p[...,:3]-[188,172,192])*[1.24,1.25,1.09]+[192,178,202]
            im = Image.fromarray(byte(p))
            art[name] = im.crop(im.getbbox())
    art.update(dict(split_cake(art['cake'])))
    for i in range(5):
        art['fog'+str(i)] = powder(703+i*21)
    for name,source in [('coral','red'),('pine','teal'),('honey','gold')]:
        # Dye the same little felt pompons in the team's wool colours.
        p = np.asarray(art['dot']).astype(np.float32)
        w = np.clip((p[...,1]+.45*p[...,0])/355,0,1)
        donor = np.asarray(art[source])
        colors = donor[donor[...,3]>225,:3]
        swatches = colors[np.argsort(colors.astype(float).mean(axis=1))]
        ramp_rgb = np.array([c.mean(axis=0) for c in np.array_split(swatches,30)])
        p[...,:3] = ramp_rgb[np.clip((w*35-10).astype(int),0,29)]
        art[name] = Image.fromarray(byte(p))
    # Cut the curved end from a wool snippet.
    im = art['twist']
    art['curl'] = im.crop((0,0,im.width,round(im.height*.55)))
    art['curl'] = art['curl'].crop(art['curl'].getbbox())
    # Snip off the arch of the teal loop, slightly rounding the cut ends.
    yarn=art['loop']
    dyed=np.array(yarn)
    y,x=np.mgrid[:yarn.height,:yarn.width]
    mask=.39+.054*np.cos((x/yarn.width-.26)*2*pi)
    mask+=.075*np.cos((x/yarn.width-.21)*tau*1.73)
    dyed[...,3]=byte(dyed[...,3]*np.clip((mask-y/yarn.height)*100,0,1))
    bend=Image.fromarray(dyed)
    art['bend']=bend.crop(bend.getbbox())
    n=128
    y,x = np.mgrid[-1:1:n*1j,-1:1:n*1j]
    shadow = np.zeros((n,n,4),np.uint8)
    shadow[:,:,:3] = [78,56,132]
    shadow[:,:,3] = byte(255*np.clip(1-x*x-y*y,0,1)**2)
    art['shade'] = Image.fromarray(shadow)
    return art


@lru_cache(None)
def surface(key):
    im = ART[key]
    h,w = im.height, im.width
    y,x = np.mgrid[-1:1:h*1j,-1:1:w*1j].astype(np.float32)
    return np.clip(.39 + .31*fleck(im.size, 920+len(key)) + .21*np.hypot(x,y),0,1)


@lru_cache(150)
def mip(key, level, crumble):
    im = ART[key]
    if crumble:
        # A patchy veil perforates, forming irregular islands and then grains.
        p = np.array(im)
        p[...,3] = byte(p[...,3]*np.clip((surface(key)-crumble/100.)*9+.5,0,1))
        im = Image.fromarray(p)
    if level:
        im = im.resize((max(1,im.width>>level), max(1,im.height>>level)), R.LANCZOS)
    return im.convert('RGBa')


class Stage:
    def __init__(self, size):
        self.size = size
        self.ss = size*2//TW
        self.screen = Image.new('RGBA',(size*2,)*2)

    def put(self,key,x,y,w,h=None,angle=0,a=1,chip=0):
        """Subpixel affine, mip-filtered in premultiplied space. Angle clockwise."""
        if w<.6 or a<.005 or chip>=1:
            return
        src = ART[key]
        if h is None:
            h = w*src.height/src.width
        if h<.5:
            return
        x,y,w,h = (v*self.ss for v in (x,y,w,h))
        level = max(0,int(np.log2(max(.01,min(src.width/w,src.height/h)))))
        src = mip(key,level,round(100*sat(chip)))
        phi = radians(angle)
        c,s = cos(phi),sin(phi)
        dx,dy = abs(c*w)+abs(s*h),abs(c*h)+abs(s*w)
        L,T = floor(x-dx*.5)-1, floor(y-dy*.5)-1
        W,H = ceil(x+dx*.5)-L+1,ceil(y+dy*.5)-T+1
        k,l = src.width/w,src.height/h
        coeff = (k*c,k*s,src.width*.5+k*((L-x)*c+(T-y)*s),
                 -l*s,l*c,src.height*.5+l*((T-y)*c-(L-x)*s))
        p = src.transform((W,H),Image.Transform.AFFINE,coeff,R.BILINEAR).convert('RGBA')
        if a<.999:
            p.putalpha(p.getchannel('A').point(lambda v: v*sat(a)))
        if L<0 or T<0 or L+W>self.screen.width or T+H>self.screen.height:
            bounds = p.getbbox()
            if bounds and (L+bounds[0]<0 or T+bounds[1]<0 or
                           L+bounds[2]>self.screen.width or T+bounds[3]>self.screen.height):
                raise ValueError(('off stage',key,round(x/self.ss),round(y/self.ss)))
        self.screen.alpha_composite(p,(L,T))

    def soft(self,i,x,y,w,h,a=.75,angle=0,chip=0):
        self.put('fog'+str(i%5),x,y,w,h,angle,a,chip)

    def floor(self,x,y,w,h,a=.32,angle=0):
        self.put('shade',x,y,w,h,angle,a)

    def crumb(self,i,x,y,w,theta=0,a=1,squash=1):
        key = ('ball','shard','ball','clod','shard','ball','mound')[i%7]
        self.put(key,x,y,w,w*(.98,.88,.92,.93,.79,.95,.72)[i%7]*squash,theta,a)

    def frame(self):
        return self.screen.resize((self.size,self.size), R.LANCZOS)


ART = load_art()


def arc(g, i, u, x, y, vx, vy, grav, w, spin=60, squash=1, dust=False):
    """A fragment and, optionally, two smaller grains peeling off its back."""
    if not 0<=u<1:
        return
    x += vx*(1.46*u-.46*u*u)
    y += vy*u+grav*u*u
    s = (1-.74*smooth(.51,1.045,u))*(.84+.16*smooth(0,.23,u))
    a = 1-smooth(.84,1,u)
    if dust:
        for j in range(2):
            k = (-1)**(j+i)
            g.crumb(j+i+2,x-(.07+j*.1)*vx*u+k*w*.43,y+k*(.28+.97*u)*w,
                    w*(.23-.06*j)*s,spin*u,.84*a)
    g.crumb(i,x,y,w*s,spin*u+(i%4-1)*9,a,squash)


def flecks(g,rng,count,f,origin,ray,life,diam,start=0):
    """Radial fine spray. Each crumb owns its departure time and ballistic path."""
    x,y = origin
    rx,ry = ray
    for i in range(count):
        v = rng.uniform(.55,1.)
        q = (tau*i/count)+rng.uniform(-.24,.24)
        u = (f-start+rng.uniform(-.35,1.15))/(life*rng.uniform(.65,1.08))
        w = rng.uniform(.3,1)*diam
        arc(g,i,u,x+cos(q)*rx*.28,y+sin(q)*ry*.25,
            v*rx*.78*cos(q),v*ry*sin(q)-.41*ry,ry*.73,w,125*sin(q))


def burst(g,f,big=False):
    y = 106 if big else 113
    rng = rand(77 if big else 1601)
    t = (f+.55)/(10 if big else 7.6)
    size = 1 if big else .76
    # The initial compression, then a ring of rolling powder behind the clods.
    for i in range(12 if big else 8):
        theta = i*tau/(12 if big else 8)
        u = (t+.03)*rng.uniform(.93,1.19)
        r = 18+ease(u*1.77)*rng.uniform(32,50)
        w = (rng.uniform(52,89) if big else rng.uniform(46,66))*(1-.5*smooth(.37,1,u))
        g.soft(i,128+r*cos(theta),y+r*sin(theta)*.65+u*u*55,
               w,w*.87,(.80 if big else .67)*(1-smooth(.23,.91,u)),theta*13,smooth(.36,1.05,u))
    if big:
        # The bottom bunches travel further and later than the fine top spray.
        for i in range(25):
            x = (i-12)/12
            fr = f+rng.uniform(-1.5,.45)
            u = (fr-1.1)/rng.uniform(8.2,11.3)
            w = rng.uniform(28,58)*(1-.56*smooth(.51,1,u))
            g.soft(i+2,128+x*(52+35*ease(2*u)),y+rng.uniform(-27,29)+102*u*u,
                   w,w*(.86+.66*sat(u)),.72*smooth(-.1,.28,u)*(1-smooth(.56,1,u)),
                   rng.uniform(-12,12),smooth(.49,1.02,u))
        for i in range(94):
            x = rng.uniform(-84,84)
            u = (f-rng.uniform(1.5,5))/rng.uniform(5,9)
            arc(g,i,u,128+x,y+rng.uniform(-36,30),.18*x,13,rng.uniform(46,86),
                rng.uniform(1.7,6.8),rng.uniform(-95,95))
    # Large star breaks along its six arms. The ordinary hit is an upward crown.
    angles = [-96,-38,17,80,138,199] if big else [-178,-137,-103,-73,-43,-12,28,143]
    for i,deg in enumerate(angles):
        q = radians(deg)
        dur = rng.uniform(9.9,12.8) if big else rng.uniform(7.2,9.8)
        u = (f+.62)/dur
        v = rng.uniform(.81,1.06)
        w = size*rng.uniform(28,44)
        rx,ry = cos(q),sin(q)
        sx=128+rx*(61 if big else 25)
        sy=y+ry*(52 if big else 17)
        vx=rx*(39 if big else 70)*v
        vy=ry*(65 if big else 99)*v-64
        grav=97 if ry>0 else 148+66*abs(ry)
        if ry>0: vy=ry*31-69
        if not big and i<6:
            # Creamy, stretched fingers of the crown break off at their tips.
            a = .9*(1-smooth(.19,.47,u))
            length = 30+28*sin(pi*min(1,3*u))
            g.put('clod',sx+vx*u*.8,sy+vy*u*.64+grav*u*u*.46,
                  w*.92,length,deg+90,a,smooth(.23,.5,u))
        arc(g,i+1,u,sx,sy,vx,vy,grav,w,(-1)**i*110,1,True)
        for j in range(4):
            speed = rng.uniform(.61,1.05)
            arc(g,i+j+2,u*speed**-.55,sx+ry*j*3,sy-rx*j*3,
                vx*speed+rng.uniform(-14,14),vy*speed-rng.uniform(-8,14),grav*speed,
                w*rng.uniform(.11,.41),(-1)**j*140)
    flecks(g,rng,76 if big else 40,f,(128,y),(106,91),8 if big else 6.6,6.7 if big else 5)
    if big:
        w = path(f,139,172,157,139,112,85,56,31,0)
        g.put('burst',128,y+1.2*f*f,w,w*path(f,.79,.90,.96,1,1.08),-9+2*f,1,smooth(1.4,6.5,f))
    else:
        w = path(f,80,104,92,63,33,16,0)
        g.put('clod',128,y+9+f*f*1.3,w,w*path(f,.67,.56,.49,.43),-2,1,smooth(.65,4.8,f))
    arc(g,1,(f-1.55)/(13 if big else 9),144,y+9,34,-135,243,19*size,182,1,True)


def face(g,f):
    # A slap, a long embarrassed hold, a slip, then a delayed second half.
    y = 86
    rng = rand(162)
    flecks(g,rng,48,f,(128,y),(110,86),5.5,6.6)
    for i,q in enumerate([-165,-121,-47,-21,17,62,121,154]):
        v = radians(q)
        arc(g,i,(f+.4)/rng.uniform(4,7),128+42*cos(v),y+28*sin(v),61*cos(v),
            sin(v)*59-53,136,rng.uniform(10,21),-105 if i%2 else 87,1,True)
    w = path(f,121,153,137,140,140,138,133,129,119,103,73,48)
    h = path(f,68,95,104,98,99,100,103,105,101,85,60,30)
    cy = y + path(f,0,0,1,1.5,2,6,15,29,49,71,99,112)
    lean = path(f,-9,-5,2,-2,-1,1,4,6)
    if f<7:
        g.floor(131,cy+12,w*1.14,h*1.03,.66,lean)
        g.put('cake',128,cy,w,h,lean)
    else:
        for sign,name in ((1,'starboard'),(-1,'port')):
            age = f-7
            lag = 0 if sign<0 else .87
            d = max(0,age-lag)
            # Rotate each piece about its own centre of gravity.
            angle = lean+sign*(4+13*d)
            cx = 128+sign*(w*.23+2+8*age)
            py = cy+sign*1.7+1.24*d*d-(.6+lag*6)*age
            g.put(name,cx-sign*w*.23*cos(radians(angle)),py-sign*w*.23*sin(radians(angle)),
                  w,h,angle,1,smooth(8.9,11.4,f-.3*lag))
        for i in range(20):
            u = (f-6.7-rng.uniform(0,2.6))/rng.uniform(2.4,4.9)
            arc(g,i,u,129+rng.uniform(-11,10),138+rng.uniform(-9,16),
                rng.uniform(-43,38),20,58,rng.uniform(3,9),80)
    # The long drip gives up before the rest does.
    arc(g,0,(f-3.3)/5,154,127,4,9,98,12,21,1.27,True)


def wall(g,f):
    rng = rand(97)
    flecks(g,rng,42,f,(128,107),(108,86),5.2,6)
    w = path(f,111,161,149,152,151)
    h = path(f,92,133,146,138,139)
    for i in range(15):
        q = tau*(i+.15)/15
        r = rng.uniform(.46,.59)
        d = rng.uniform(4,14)
        x,y = 128+cos(q)*w*r,106+sin(q)*h*r
        g.floor(x+1,y+2,d*1.6,d*1.35,.55)
        g.crumb(i,x,y,d,24*i)
    g.floor(131,116,w*1.26,h*1.19,.6)
    g.put('flower',128,106,w,h,13)
    for i in range(24):
        # Small beads slip from three low points at staggered times.
        u = (f-rng.uniform(-.4,6.1))/rng.uniform(2.8,5.3)
        x = (73,137,181)[i%3]+rng.uniform(-10,10)
        arc(g,i,u,x,155-(i%3!=1)*13,rng.uniform(-19,19),17,62,
            rng.uniform(3,10),-70 if i%2 else 110)
    for i in range(7):
        side = (-1)**i
        arc(g,i,(f+.2)/rng.uniform(5.4,8.3),128+side*52,103+i*4,side*rng.uniform(30,50),
            rng.uniform(-101,1),130,rng.uniform(8,18),100*side,1,True)


def ground_hit(g,f,is_step=False):
    rng = rand(862 if is_step else 344)
    t = f/(5.8 if is_step else 7.6)
    x,y = (190,161) if is_step else (128,151)
    if not is_step:
        g.floor(x,y+7,164,43,.36*(1-smooth(.1,.93,t)))
        w = path(f,68,80,62,48,27,13,5,0)
        g.put('clod',x,y-14,w,w*path(f,.63,.42,.44),-3,1,smooth(0,4.3,f))
    else:
        w = path(f,88,115,97,70,52,20)
        g.put('mound',x-31-104*ease(.87*t),y-23-83*t*(1-t),w*.85,w*.38,
              30-23*t,1,smooth(.10,.76,t))
    for i in range(10):
        side = -1 if is_step else (-1)**i
        u = t*rng.uniform(.86,1.26)
        v = ease(u*1.7)
        dx = (rng.uniform(12,128) if is_step else rng.uniform(18,76))*(.29+.71*v)
        up = rng.uniform(10,55) if is_step else rng.uniform(9,33)
        w = rng.uniform(38,74)*(1-.53*u)
        g.soft(i,x+side*dx,y-up*(.45+1.6*u-2*u*u),w,w*.76,
               .79*(1-smooth(.24,.96,u)),side*16,smooth(.34,.98,u))
    for i in range(23):
        side = -1 if is_step else (-1)**i
        u = (f+.35-rng.uniform(-.37,.63))/rng.uniform(4.8,6.9)
        v = rng.uniform(54,152) if is_step else rng.uniform(26,91)
        loft = rng.uniform(12,76) if is_step else rng.uniform(7,59)
        arc(g,i,u,x+side*16,y-8,side*v,-loft*3,loft*3+8,
            rng.uniform(3,10+6*(i%4==0)),side*175)
    if not is_step:
        for i in range(4):
            side = (-1)**i
            u = (f+.1)/(6+i*.65)
            lift = 16*(1-sat(u))**2*abs(sin(7*u))
            px = x+side*(23+(81-i*8)*ease(u))
            py = y+5+(i-1.5)*11
            w = (18-i)*(1-.94*smooth(.43,1,u))
            g.floor(px,py+3,w*1.55,w*.59,.46)
            g.crumb(i+3,px,py-lift-w*.27,w,side*(ease(u)*284),1-smooth(.80,1,u))


def trail(g,f):
    # The head of the wake sits just under the ball. Evenly staggered births
    # keep the density stable as individual puffs travel towards the left.
    rng=rand(551)
    for i in range(14):
        u = (f/8+i/14)%1
        env = smooth(0,.12,u)*(1-smooth(.19,.81,u))
        w = (45+31*u)*rng.uniform(.86,1.13)
        g.soft(i,219-182*u,128+rng.uniform(-12,12)*u+12*u*u+3*sin(2*tau*u),
               w,(43-24*u)*rng.uniform(.85,1.14),.83*env,
               rng.uniform(-13,13),smooth(.47,.97,u))
    for i in range(21):
        u = (f/8+i/21)%1
        w = rng.uniform(3.5,7.5) if i%4 else rng.uniform(14,19)
        x = 220-201*u
        y = 128+rng.uniform(-47,41)*(.28+.72*u)+16*u*u
        g.crumb(i,x,y,w*(1-.39*u),u*97,smooth(0,.11,u)*(1-smooth(.71,1,u)),.91)


def release(g,f):
    rng = rand(439)
    # Overlapping packets follow the same arc as the throw.
    for i in range(16):
        t = i/15
        u = (f+1.25-2.38*t)/4.7
        if not 0<u<1:
            continue
        x = 51+134*t+24*ease(u)
        y = 142+29*sin(t*pi*.94)-49*t-15*u*u
        w = (19+t*44)*(1-.63*smooth(.22,1,u))
        g.soft(i,x,y,w,w*.65,(.36+.5*t)*smooth(-.6,1.4,f+1.4*t)*smooth(0,.2,u)*(1-smooth(.42,1,u)),
               42-97*t,smooth(.44,1,u))
    g.put('dash',path(f,99,132,167,191,207,220),path(f,137,129,117,96,79,68),
          path(f,100,154,126,87,47,19),path(f,39,49,41,32,18,9),
          path(f,11,-12,-28,-37,-51),.93,smooth(.5,4.9,f))
    for i in range(30):
        u = (f+.5-rng.uniform(-.5,1.37))/rng.uniform(3.2,5.4)
        x = rng.uniform(48,138)
        y = rng.uniform(121,156)
        arc(g,i,u,x,y,(231-x)*rng.uniform(.38,.99),rng.uniform(-153,-22),65,
            rng.uniform(2,12),-124)


def knead(g,f):
    # The second pat kicks a single high, late crumb out beyond the mittens.
    for beat in range(2):
        dt = f-beat*5.65
        if dt<0:
            continue
        r=rand(951+beat)
        x=121+beat*14
        t=(dt+.6)/6
        g.floor(x,174,132,24,.26*(1-smooth(.1,1,t)))
        for i in range(6):
            side = (-1)**i
            g.soft(i,x+side*(11+r.random()*34*ease(t)),162-20*sin(pi*t),
                   53-34*sat(t),33-21*sat(t),.8*(1-smooth(.14,.78,t)),0,smooth(.3,.95,t))
        for i in range(23):
            side = (-1)**(i+beat)
            u=(dt+.83-r.uniform(-.24,.72))/r.uniform(3.45,5.75)
            d=r.uniform(18,74)
            h=r.uniform(18,90+19*beat)
            w=r.uniform(4,10) if i>5 else r.uniform(14,22)
            arc(g,i,u,x+side*r.uniform(2,18),166+r.uniform(-7,9),side*d,-4*h,4*h+7,
                w,side*179,1,i<4)
    arc(g,3,(f-.48)/6.3,118,168,38,-399,402,16,97,1,True)
    arc(g,0,(f-6)/6.7,127,168,-14,-505,511,17,-165,1,True)


def flop(g,f):
    # A flattened, expanding elliptical ring. It rolls out first, then sinks
    # into the field from the inside, leaving the centre clear for the body.
    rng = rand(102)
    t = (f+.4)/11.7
    push = ease(t*2.35)
    rx = 51+39*push
    ry = 13+27*push
    g.floor(128,153,224,105,.45*(1-smooth(.19,.88,t)))
    for band in [0,1]:
        for i in range(25):
            theta = tau*i/25 + .12*band
            if (sin(theta)>0)!=bool(band):
                continue
            v = t*rng.uniform(.96,1.21)
            rr = rng.uniform(.86,1.05)
            x,y = 128+rx*rr*cos(theta),149+ry*rr*sin(theta)
            w = rng.uniform(48,68)*(1-.45*smooth(.4,1,v))
            h = rng.uniform(39,69)*(1-.77*smooth(.18,.98,v))
            scale = 1-smooth(.43,1,v)
            g.soft(i,x,y-h*.21,w,h,.89*scale,theta*7,smooth(.48,1,v))
            if i%3:
                g.put('mound' if i%2 else 'clod',x,y-h*.18,w*.78,h*.54,
                      6*cos(theta),.9*scale,smooth(.15,.87,v))
    for i in range(40):
        q=rng.uniform(0,tau)
        u=(f+.44-rng.uniform(-.3,1.25))/rng.uniform(6.4,10.1)
        h=rng.uniform(20,75)
        arc(g,i,u,128+55*cos(q),143+20*sin(q),49*cos(q),-4*h,
            4*h+35*sin(q),rng.uniform(2.3,7.6 if i>7 else 21),(-1)**i*182,1,i<8)
    arc(g,3,(f-1.4)/10.8,98,161,-41,-358,375,21,-172,1,True)


def dizzy(g,f):
    phase=tau*f/16-.30
    # Depth-sorted glancing ellipse. Tiny following motes show the orbit
    # without drawing a solid halo through the ears.
    items = []
    for i,key in enumerate(['gold','flake','red','teal']):
        for j in (0,1,2,3):
            q = phase+pi*.5*i-.112*j-(.205 if j else 0)
            d = sin(q)
            x = 128+85*cos(q)
            y = 128+36*d-7*cos(q)
            w = (44+11*d)*(1.03 if i==1 else 1)
            angle = 15*sin(q*2+i*.55)+cos(q)*12
            if j:
                w *= (.165,.117,.078)[j-1]
            items.append((d,j,key,x,y,w,angle))
    for d,j,key,x,y,w,angle in sorted(items):
        if j:
            g.put('ball' if key=='flake' else 'dot',x,y,w,w*.96,0,.91-j*.09)
        else:
            g.put(key,x,y,w,None,angle)


def shake(g,f):
    for k,sign in enumerate((-1,1)):
        r = rand(3197+k*111)
        dt = f+.89-k*.60
        if dt<0: continue
        t=dt/9
        for i in range(10):
            u=t*r.uniform(.8,1.27)
            slope = i/9
            x=128+sign*(17+(27+46*sin(2.34*slope))*ease(1.94*u))
            y=136+r.uniform(-7,7)-(85-76*slope)*sin(pi*1.22*u)+u*u*36
            w=r.uniform(35,59)*(1-.34*u)
            g.soft(i,x,y,w*.8,w*1.25,.87*(1-smooth(.19,.81,u)),
                   sign*(24+56*slope),smooth(.29,.86,u))
        for i in range(41):
            u=(dt-r.uniform(-.2,1.6))/r.uniform(5.8,9.1)
            slope = i%7/6
            v = r.uniform(.69,1)
            w=r.uniform(12,25) if i<7 else r.uniform(2,9)
            arc(g,i+2,u,128+sign*(22+slope*4),128+slope*13,
                sign*(37+51*sin(slope*2.48))*v,(-317+slope*291)*v,
                (271-slope*151)*v,w,96*sign,1,i<7)


def dodge(g,f):
    r=rand(249)
    t=(f+.3)/10
    # Wave travels to the right, leaving a succession of little banks behind.
    push=1-(1-t)**1.61
    head=68+127*push
    g.floor(head-6-22*push,169,85+48*push,29,.51*(1-smooth(.52,1,t)))
    for i in range(22):
        x=42+i*6.8
        u=(f+.75-.29*i)/7.1
        dy=r.uniform(-7,11)
        w=r.uniform(21,43)*(1-.6*sat(u))
        a=smooth(-.12,.1,u)*(1-smooth(.33,1,u))
        g.soft(i,x,162+dy,w*1.45,w*.68,a,0,smooth(.31,1,u))
        g.crumb(i,x+2,158+dy,w*.41,17*i,a,.68)
    for i in range(9):
        x=head+r.uniform(-21,8)
        y=r.uniform(119,159)
        g.soft(i,x,y,58,39,.74*(1-smooth(.37,.92,t)),23,smooth(.58,.95,t))
    w=path(f,73,98,102,97,89,80,68,57,41,29)
    h=w*path(f,.57,.69,.83,.87,.77,.63,.50,.42,.27)
    g.put('breaker',head,165-h*.50,w,h,path(f,1,-3,-7,-6,-1,2,6,3,0),1,smooth(.38,.89,t))
    for i in range(41):
        birth=r.uniform(-.71,4.83)
        start=65+130*(1-(1-(birth+.3)/10)**1.61)
        u=(f-birth)/r.uniform(3.8,6.45)
        arc(g,i,u,start-7,111+birth*3,r.uniform(-41,43),r.uniform(-111,7),103,
            r.uniform(3,15),-110,1,i%5==0)


def slide(g,f):
    # Two independent curling spray fronts, advected from a common bow.
    for k,sign in enumerate([-1,1]):
        r=rand(643+k)
        for i in range(23):
            u=(i/23+f/12+k*.37)%1
            spread = r.uniform(-.16,.13)
            x = 208-175*u
            y = 128+sign*(7+72*ease(1.12*u)+u*spread*105)
            env = smooth(0,.14,u)*(1-smooth(.36,.97,u))
            w = r.uniform(34,53)*(1+.42*u)
            g.soft(i,x,y,w,w*(.49+.51*u),.75*env,
                   -sign*(47-40*u),smooth(.53,.98,u))
        for i in range(47):
            u=(i/47+f/12+k*.19)%1
            size=r.uniform(11,22) if i%6==0 else r.uniform(2.6,7)
            x=217-196*u
            y=128+sign*(11+r.uniform(35,98)*ease(1.14*u))
            g.crumb(i,x,y,size*(1-.41*u),-sign*u*157,
                    smooth(.02,.14,u)*(1-smooth(.66,1,u)))


def glad(g,f):
    # A bouquet of confetti. Fast launch, air resistance, then a slow flutter
    # with the narrow edge of a piece of felt occasionally turning into view.
    r=rand(9002)
    seq=['crimp','coral','flake','bend','dot','curl','pine','flake','honey','curl','bend','dot']
    for i in range(63):
        k=i%12
        key=seq[k]
        strand = i<24 and key in ['crimp','bend','curl']
        flake = key=='flake' and i<36
        if i>=24 and not flake:
            key=('coral','pine','honey','ball','dot')[i%5]
        size = (r.uniform(21,29) if strand else r.uniform(20,26) if flake else
                r.uniform(8,14) if i<24 else r.uniform(3.7,8.6))
        # Low discrepancy directions keep the central opening around the head.
        q = 2*((i*.61803+.13)%1)-1
        h = 159-48*q*q-r.uniform(0,62)
        birth = r.uniform(-1.41,1.05)
        flight = r.uniform(13.4,16.3)
        t = (f-birth)/flight
        peak = .365+r.uniform(-.055,.071)
        phi = r.uniform(0,tau)
        turn = phi + 2*pi*t*r.uniform(-1.18,1.18)
        flutter = r.uniform(6,14)*sin(t*9+phi)*sin(pi*t)
        if not 0<t<1: continue
        lift = 1-((t-peak)/(peak if t<=peak else 1-peak))**2
        x = 128+q*(35+62*ease(1.72*t))+flutter
        y = 190-h*lift+8*cos(turn)+27*t
        s = (.57+.43*smooth(0,.17,t))*(1-smooth(.80,1,t))
        flip = .38+.62*abs(cos(turn)) if strand else .73+.27*abs(cos(turn))
        w = size*s
        g.put(key,x,y,w,w*ART[key].height/ART[key].width*flip,turn*180/pi,1-smooth(.89,1,t))


def sad(g,f):
    x = 128-4*sin(f*.55)
    y = 70+3*sin(f*.74)
    # Three independent releases timed like beats, falling towards the pompom.
    for i,delay in enumerate([1.2,3.85,6.7]):
        u=(f-delay)/8.25
        if not 0<u<1: continue
        px = 128+(-38,36,1)[i]+9*sin(1.7*tau*u+.7*i)
        py = 85+135*(u*.68+.32*u*u)
        w = (32,27,35)[i]*smooth(0,.17,u)*(1-smooth(.75,1,u))
        g.put('flake',px,py,w,None,12+(-1)**i*(88*u+11*sin(u*tau)))
        if u>.71:
            for j in range(5):
                v=(u-.71)/.29
                arc(g,j,v,px,181,27*cos(j*tau/5),sin(j*tau/5)*21,33,5,82)
    if f<15:
        w = path(f,88,133,125,124,125,123,122,124,121,118,110,92,66,42,18)
        h = path(f,41,74,81,77,74,79,78,74,77,71,65,55,39,27,12)
        g.put('cloud',x,y+.42*max(0,f-9)**2,w,h,-3*cos(.55*f),1,smooth(10,14.5,f))
        if f>=10:
            for i in range(6):
                u = (f-10)/5
                q = i*pi*.33
                g.soft(i,x+cos(q)*(28+18*u),y+sin(q)*22-19*u,
                       29-19*u,24-13*u,.54*sin(pi*u),0,u*.76)


@dataclass
class Effect:
    name: str
    draw: object
    count: int
    seconds: float
    anchor: tuple
    metres: float
    moments: tuple
    size: int = 256
    loop: bool = False
    faces: str = 'camera'

    def info(self):
        return dict(file=self.name+'.png',columns=4,rows=ceil(self.count/4),
                    frames=self.count,width=self.size,height=self.size,seconds=self.seconds,
                    loop=self.loop,anchor=list(self.anchor),size=self.metres,faces=self.faces,
                    blend='normal')


FX=[
    Effect('splat',burst,10,.45,(.5,.44),1.24,(0,1,3,5)),
    Effect('splat-big',lambda g,f:burst(g,f,True),14,.9,(.5,.415),2.55,(1,3,6,9),512),
    Effect('splat-face',face,12,.8,(.5,.336),1.02,(1,5,7,9)),
    Effect('splat-wall',wall,10,.6,(.5,.414),.78,(0,1,4,9)),
    Effect('crumble',ground_hit,8,.4,(.5,.59),.81,(0,1,2,4)),
    Effect('trail',trail,8,.4,(.88,.5),1.08,(0,2,4,6),loop=True),
    Effect('release',release,6,.25,(.55,.52),.72,(0,1,2,3)),
    Effect('knead',knead,12,1.2,(.5,.65),.67,(0,2,6,8)),
    Effect('flop',flop,12,.8,(.5,.58),2.1,(0,2,4,6),512),
    Effect('dizzy',dizzy,16,2,(.5,.5),1.13,(0,4,8,12),loop=True),
    Effect('up-shake',shake,10,.6,(.5,.55),1.45,(1,2,4,6)),
    Effect('dodge',dodge,10,.6,(.50,.645),1.47,(0,2,4,6)),
    Effect('slide',slide,12,.8,(.85,.50),1.74,(0,3,6,9),loop=True,faces='ground'),
    Effect('step',lambda g,f:ground_hit(g,f,True),6,.3,(.74,.63),.49,(0,1,2,3)),
    Effect('glad',glad,16,1.8,(.5,.74),2.44,(1,4,8,12),512),
    Effect('sad',sad,16,2.4,(.5,.82),1.0,(1,5,8,11)),
]


def expose(effect,f):
    stage=Stage(effect.size)
    effect.draw(stage,f)
    return stage.frame()


def margin(im):
    box=im.getchannel('A').getbbox()
    if not box: return im.width
    return min(box[0],box[1],im.width-box[2],im.height-box[3])


def study(tag):
    REVIEW.mkdir(exist_ok=True)
    s=152
    for group in range(4):
        page=Image.new('RGB',(8*s,8*s),'#492d45')
        for m,effect in enumerate(FX[4*group:4*group+4]):
            amounts=[]
            for j in range(effect.count):
                im=expose(effect,j)
                if margin(im)<6:
                    print(effect.name,j,im.getbbox(), 'unsafe')
                amounts.append(round(np.asarray(im.getchannel('A')).mean()*1000/255))
                sample = im.resize((s,s),R.LANCZOS)
                bg=Image.new('RGB',sample.size,('#402b43','#ffe9d7')[(j//8+m)%2])
                bg.paste(sample,mask=sample)
                page.paste(bg,(s*(j%8),s*(2*m+j//8)))
            print(effect.name,amounts)
        page.save(REVIEW/(tag+str(group)+'.jpg'),quality=94,subsampling=0)


def bleed(im):
    """Straight RGBA. Extend the closest painted RGB through *all* empty
    pixels of this frame. Ignore unstable RGB where alpha rounded near 0.
    An exact separable distance transform avoids averaging unlike neighbours.
    """
    p = np.array(im)
    h,w = p.shape[:2]
    alpha = p[...,3]
    if not alpha.any():
        p[...,:3] = [196,178,211]
        return Image.fromarray(p)
    # Resampling the darkest wool fibres can round all three premultiplied
    # channels down to zero. Those pixels cannot be colour donors.
    valid = (alpha >= min(12,int(alpha.max()))) & (p[...,:3].max(axis=2)>18)
    assert valid.any()
    xs = np.arange(w, dtype=np.int32)
    left = np.maximum.accumulate(np.where(valid,xs,-2*w),axis=1)
    right = np.minimum.accumulate(np.where(valid,xs,3*w)[:,::-1],axis=1)[:,::-1]
    near = np.where(xs-left<=right-xs,left,right)
    dist = (near-xs)**2
    dist[~valid.any(axis=1),:] = (w+h)**2
    # Lower envelope of parabolas along each column, with the closest row
    # recorded for every interval. All columns are processed together.
    rows = np.zeros((h,w),dtype=np.int32)
    breaks = np.full((h+1,w),np.inf)
    breaks[0] = -np.inf
    top = np.zeros(w,dtype=np.int32)
    for y in range(1,h):
        cols=xs
        while len(cols):
            k=top[cols]
            prev=rows[k,cols]
            cross = ((dist[y,cols]-dist[prev,cols])/(y-prev) + y+prev)*.5
            pop = cross<=breaks[k,cols]
            breaks[k+1,cols] = cross
            cols = cols[pop]
            top[cols]-=1
        top+=1
        rows[top,xs]=y
    breaks[top+1,xs] = np.inf
    top.fill(0)
    for y in range(h):
        while True:
            advance=breaks[top+1,xs]<y
            if not advance.any():
                break
            top+=advance
        row = rows[top,xs]
        p[y,:,:3] = p[row,near[row,xs],:3]
    return Image.fromarray(p)


def export_atlas(effect):
    n = effect.size
    sheet = Image.new('RGBA',(n*4,n*ceil(effect.count/4)),(196,178,211,0))
    minimum = n
    samples = []
    for f in range(effect.count):
        im = expose(effect,f)
        assert margin(im)>=6, (effect.name,f,im.getbbox())
        assert (im.getbbox() is None) == (effect.name=='sad' and f==15), (effect.name,f)
        minimum=min(minimum,margin(im))
        frame=bleed(im)
        sheet.paste(frame,(f%4*n,f//4*n))
        if f in effect.moments:
            samples.append(frame)
    if effect.loop:
        first=expose(effect,0)
        after=expose(effect,effect.count)
        assert first.tobytes()==after.tobytes(), effect.name
    assert (np.asarray(sheet)[...,:3].max(axis=2)>0).all()
    sheet.save(OUT/(effect.name+'.png'), compress_level=6)
    print(f'{effect.name:12} {effect.count:2} frames, {minimum:3} px clear',flush=True)
    return samples


def terrain():
    # Preview backgrounds only. The sprites never include field pixels.
    im = Image.open(ROOT/'refs'/'field.png').convert('RGB')
    snow=im.crop((274,984,388,1098)).resize((512,512),R.BICUBIC)
    snow=Image.blend(snow,Image.new('RGB',snow.size,'#fff0e4'),.31)
    night=Image.blend(snow,Image.new('RGB',snow.size,'#301c34'),.944)
    return snow,night


def contact_sheet(moments,grounds):
    # A pair of four-frame strips in each row, in manifest order.
    s=264
    gutter=22
    book=Image.new('RGB',(8*s+3*gutter,8*s+9*gutter),'#fff9ef')
    for index,strip in enumerate(moments):
        row=index//2
        left=gutter+(index%2)*(4*s+gutter)
        top=gutter+row*(s+gutter)
        # One continuous sweep across each strip, to avoid repeating the
        # same terrain detail four times behind a moving particle.
        base=grounds[(row+index)%2]
        y=round(48+240*(.5+.44*sin(index*1.8)))
        background=base.crop((0,y,512,y+128)).resize((4*s,s),R.LANCZOS)
        if index%2: background=background.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        for j,frame in enumerate(strip):
            sample=background.crop((j*s,0,(j+1)*s,s))
            p=frame.resize((s,s),R.LANCZOS)
            sample.paste(p,mask=p)
            book.paste(sample,(left+j*s,top))
    book.save(OUT/'sheet.jpg',quality=96,subsampling=0)


def uri(im,fmt='JPEG'):
    buf=io.BytesIO()
    im.save(buf,format=fmt,quality=94,subsampling=0)
    return 'data:image/'+fmt.lower()+';base64,'+base64.b64encode(buf.getvalue()).decode('ascii')


def viewer(manifest,grounds):
    html=(ROOT/'viewer.html').read_text()
    html=html.replace('@@MANIFEST@@',json.dumps(manifest,indent=2))
    html=html.replace('@@SNOW@@',uri(grounds[0])).replace('@@NIGHT@@',uri(grounds[1]))
    html=html.replace('@@MARK@@',uri(ART['gold'].resize((86,81),R.LANCZOS),'PNG'))
    (OUT/'preview.html').write_text(html)


NOTES = """# Snowball Meadow

All anchors use the top left of the frame as the origin, with y increasing down. Widths in metres include transparent space. They are estimates from the poses in `moves.png`. Check them on the rig, especially the face pancake and the paw release. Hold the last wall frame for as long as the snow should stick.

The finest crumbs in the tail and the second pat can disappear at distance on a sunlit ridge. The dizzy orbit suggests depth by scale and height. A single camera-facing sheet cannot put the far stars behind an actual hat without a depth mask.

The contact sheet reads across each row in two groups of four, in manifest order. The preview repeats one-shots with a short rest between plays. It respects reduced motion. Use `python3 make.py` one folder up to rebuild from the two paintings, viewer template and field reference.
"""


def build():
    OUT.mkdir(exist_ok=True)
    manifest={e.name:e.info() for e in FX}
    moments=[export_atlas(e) for e in FX]
    (OUT/'effects.json').write_text(json.dumps(manifest,indent=2)+'\n')
    grounds=terrain()
    contact_sheet(moments,grounds)
    viewer(manifest,grounds)
    (OUT/'notes.md').write_text(NOTES)


if __name__=='__main__':
    if '--study' in sys.argv:
        study(sys.argv[-1])
    else:
        build()
