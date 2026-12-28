#!/usr/bin/env python3
"""Repaint nine one-shot flipbooks and build their review media, completely offline.
Run python3 make.py. For a working proof use python3 make.py --proof [effect ...].
The scans in paint/ are permanent source files. Only numpy, Pillow and ffmpeg are needed.
"""
import math, json, os, random, argparse
from pathlib import Path
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont
from math import sin, cos, sqrt, atan2, pi, exp, radians, degrees
ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
OUT, WORK = Path('out'), Path('work')
OUT.mkdir(exist_ok=True)
WORK.mkdir(exist_ok=True)
S = 2   # supersampling, in each dimension
# Frame geometry, time, bearing point measured from top left, full quad width, plane
SPEC = {
    'belly-fall':  (512,14,1.1, (256,315), 9.0, 'camera'),
    'arm-sweep':   (256,10,.55, (256,201), 6.2, 'camera'),
    'lead-spew':   (256,12,.8,  (30,94),   7.2, 'camera'),
    'lead-splash': (512,10,.7,  (256,330), 2.6, 'camera'),
    'skin-swoop':  (256,10,.6,  (256,128), 7.5, 'camera'),
    'skin-billow': (512,12,.8,  (256,256), 6.4, 'camera'),
    'house-kick':  (256,10,.55, (84,195),  5.4, 'camera'),
    'house-sit':   (512,14,1.1, (256,316), 10.4,'camera'),
    'six-ring':    (512,12,.8,  (256,256), 6.8, 'ground'),
}
def manifest():
    return {n:dict(file=n+'.png',columns=4,rows=(k+3)//4,frames=k,width=512,height=h,seconds=d,loop=False,
        anchor=[round(p[0]/512,6),round(p[1]/h,6)],size=m,faces=f,blend='normal')
        for n,(h,k,d,p,m,f) in SPEC.items()}

def sat(t):
    return np.clip(t,0.,1.) if isinstance(t,np.ndarray) else max(0.,min(1.,t))
def sm(t):
    t=sat(t)
    return t*t*(3-2*t)
def ease(t,p=2.):
    return 1-(1-sat(t))**p
def span(t,a,b):
    return sm((t-a)/(b-a))
def field(w,h,seed,stretch=1):
    # Stationary in the brush's own coordinates, including its finest paper tooth.
    rng=np.random.default_rng(seed)
    v=np.zeros((h,w),np.float32)
    for k,amp in ((3,.31),(7,.22),(16,.135),(37,.09),(80,.06),(164,.037),(320,.027)):
        grid=rng.standard_normal((k,max(3,round(w/h*k/stretch))),dtype=np.float32)
        v+=amp*np.array(Image.fromarray(grid).resize((w,h),Image.Resampling.BICUBIC))
    return (v-v.mean())/(v.std()+1e-5)
@lru_cache(None)
def scan(f):
    return Image.open('paint/'+f+'.png').convert('L')
# The bounds leave paper outside the loaded tips. Only the lightest paper is keyed.
CROPS={'fat':(0,47,1086,326),'silk':(0,391,1086,615),'dry':(0,679,1086,869),
       'hair':(0,943,1086,1113),'wash':(0,1164,1086,1428),
       'roll':(0,65,659,542),'jet':(668,0,1249,606),'pool':(0,877,659,1089),
       'dab':(903,699,1173,952),'spot':(906,988,1034,1120)}
@lru_cache(None)
def brush(name):
    b=CROPS[name]
    grey=np.asarray(scan('strokes' if name in ('fat','silk','dry','hair','wash') else 'blooms').crop(b),np.float32)
    d=sat((251-grey)/227)
    h,w=d.shape
    seed=list(CROPS).index(name)+177
    flow=field(w,h,seed,2.3 if name in ('fat','silk','dry','hair') else 1.15)
    tooth=field(w,h,seed+10,1.)
    if name in ('silk','hair'): d=sat(d*1.75)**.68
    else: d=d**.81
    opacity=sat(d*1.34)**.80
    tone=sat(d + .075*flow+.035*tooth)
    peel=sat(.38+.205*flow+.115*tooth+.20*d)
    t=np.stack((opacity,tone,peel),axis=2)
    # Pad the ends that approached the paper edge.
    t[:2]=t[-2:]=t[:,:2]=t[:,-2:]=0
    return t
@lru_cache(128)
def mip(name,level):
    p=brush(name)
    if level==0:return p
    h,w=p.shape[:2]
    return np.stack([np.asarray(Image.fromarray(p[:,:,i]).resize((w>>level,h>>level),
            Image.Resampling.BILINEAR)) for i in range(3)],axis=2)
def indices(p):
    n=p.astype(np.int32)
    return n,p-n.astype(np.float32)
def sample(p,u,v):
    # Bilinear reconstruction avoids dancing grain when the stroke is narrow.
    h,w=p.shape[:2]
    x,fx=indices(u*(w-1.001))
    y,fy=indices(v*(h-1.001))
    i=y*w+x
    tab=p.reshape(-1,3)
    a,b,c,d=tab[i],tab[i+1],tab[i+w],tab[i+w+1]
    fx=fx[:,None]
    r=a+(b-a)*fx
    return (r+(c+(d-c)*fx-r)*fy[:,None]).T

PIECES={
 'board':[(9,121,439,329),(445,148,806,323),(807,139,1244,321)],
 'thorn':[(18,433,425,524),(430,441,812,514),(821,437,1241,514)],
 'rock':[(26,643,247,853),(294,621,570,882),(616,637,845,848),(883,594,1228,880)],
 'lead':[(14,979,298,1192),(309,1004,636,1192),(643,996,965,1194),(975,923,1238,1220)]}
@lru_cache(64)
def chip(kind,j):
    if kind in PIECES:
        crops=PIECES[kind]
        z=np.asarray(scan('debris').crop(crops[j%len(crops)]),np.float32)
        a=sat((248-z)/45)
        # Remove the white mat only at the contour. Keep the interior facets.
        g=np.where(z>203,177, (z-14)*1.02+6)
    else:
        b=brush(('spot','dab')[j%2])
        a=b[:,:,0]**.72
        g=15+137*(1-b[:,:,1])
    return Image.fromarray(np.uint8(sat(a)*255)),Image.fromarray(np.uint8(sat(g/255)*a*255))
def patch(arr,bounds):
    x0,y0,x1,y1=bounds
    return arr[y0:y1,x0:x1]
class Paper:
    """Accumulate optical coverage and premultiplied ink value. Export unassociated."""
    def __init__(self,h):
        self.h=h
        self.a=np.zeros((h*S,512*S),np.float32)
        self.c=np.zeros_like(self.a)
    def region(self,x0,y0,x1,y1):
        l,t=max(0,int(x0*S)),max(0,int(y0*S))
        r,b=min(512*S,math.ceil(x1*S)),min(S*self.h,math.ceil(y1*S))
        if l>=r or b<=t:return None
        y,x=np.ogrid[t:b,l:r]
        return ((l,t,r,b),(x.astype(np.float32)+.5)/S,(y.astype(np.float32)+.5)/S)
    def over(self,box,a,v):
        a=sat(a)
        A=patch(self.a,box)
        C=patch(self.c,box)
        A+=a*(1-A)
        C+=a*(v-C)
    def mark(self,region,name,u,v,op=1,ink=(12,180),loss=0,mask=1,width=400,flip=0):
        if op<.002:return
        box,x,y=region
        ok=(u>0)&(u<1)&(v>0)&(v<1)
        yy,xx=np.nonzero(ok)
        if len(yy)==0:return
        ix=(yy,xx)
        def select(value):
            return np.broadcast_to(value,ok.shape)[ix] if np.ndim(value)>0 else value
        u,v=select(u),select(v)
        if flip&1:u=1-u
        if flip&2:v=1-v
        level=max(0,min(3,int(math.log2(brush(name).shape[1]/max(1,width*S)))))
        a,tone,peel=sample(mip(name,level),u,v)
        # Thinner fibres break first. Noise travels with the stroke.
        a*=op*sm((peel+.21-select(loss))/.32)*select(mask)
        a=sat(a)
        val=ink[1]+(ink[0]-ink[1])*tone
        A=patch(self.a,box)
        C=patch(self.c,box)
        A[ix]+=a*(1.-A[ix])
        C[ix]+=a*(val-C[ix])
    def stamp(self,name,x,y,w,h,op=1,ink=(12,175),loss=0,angle=0,flip=0,shear=0,bend=0,seed=0):
        if w<=0 or h<=0 or op<.002:return
        ca,sa=cos(angle),sin(angle)
        dx=abs(ca)*w*.55+abs(sa)*h*.8
        dy=abs(sa)*w*.55+abs(ca)*h*.8
        reg=self.region(x-dx,y-dy,x+dx,y+dy)
        if reg is None:return
        _,X,Y=reg
        u=((X-x)*ca+(Y-y)*sa)/w+.5
        v=(-(X-x)*sa+(Y-y)*ca)/h+.5
        if shear:v+=shear*(u-.5)
        if bend:v+=bend*np.sin(6*u+seed)
        self.mark(reg,name,u,v,op,ink,loss,width=w,flip=flip)
    def stroke(self,name,x0,x1,fn,op=1,ink=(12,175),loss=0,flip=0):
        if op<.002 or x1-x0<1:return
        reg=self.region(x0,0,x1,self.h)
        if reg is None:return
        box,X,Y=reg
        u=(X-x0)/(x1-x0)
        yc,h,mask=fn(u,X)
        v=(Y-yc)/np.maximum(h,.1)+.5
        self.mark(reg,name,u,v,op,ink,loss,mask,width=x1-x0,flip=flip)
    def bit(self,kind,j,x,y,w,h,angle=0,alpha=1,lo=0,hi=1.):
        if alpha<.003 or min(w,h)<.2:return
        a,g=chip(kind,j)
        # Scale in premultiplied space and move the centre fractionally.
        W,H=max(2,round(w*S)),max(2,round(h*S))
        x,y=x*S,y*S
        cx,cy=round(x),round(y)
        def sprite(im):
            return np.array(im.resize((W,H),Image.Resampling.BILINEAR).rotate(
                -degrees(angle),Image.Resampling.BILINEAR,expand=True,translate=(x-cx,y-cy)),np.float32)
        A=sprite(a)
        G=sprite(g)
        h,w=A.shape
        l,t=cx-w//2,cy-h//2
        i,k=max(l,0),max(t,0)
        j,m=min(l+w,512*S),min(t+h,self.h*S)
        if i>=j or k>=m:return
        sub=np.s_[k-t:m-t,i-l:j-l]
        a=A[sub]*(alpha/255)
        p=np.minimum(G[sub]*(alpha*hi)+a*lo,232*a)
        dest=np.s_[k:m,i:j]
        self.a[dest]+=a*(1-self.a[dest])
        self.c[dest]+=p-a*self.c[dest]
    def finish(self):
        # Downsample with area integration *before* dividing out alpha.
        def mean(q):
            return q.reshape(self.h,S,512,S).mean((1,3)) if S>1 else q.copy()
        a=mean(self.a)
        grey=mean(self.c)/np.maximum(a,1e-6)
        y,x=np.ogrid[:self.h,:512]
        dist=np.minimum(np.minimum(x,511-x),np.minimum(y,self.h-1-y))
        a*=sm((dist-5)/8)
        alpha=np.rint(255*sat(a)).astype(np.uint8)
        grey=bleed(grey,alpha>0)
        # Warmth increases only with the value of the paper.
        rgb=grey[:,:,None]*np.array([1.024,1.,.947],np.float32)+[.5,.5,.5]
        return Image.fromarray(np.dstack((np.uint8(np.clip(rgb,0,255)),alpha)))
def bleed(g,m):
    # Extend the nearest painted colour through all transparent texels in each
    # individual cell. A row pass followed by a vertical distance transform.
    if not m.any():return np.full_like(g,65)
    h,w=g.shape
    x=np.arange(w,dtype=np.int32)[None,:]
    l=np.maximum.accumulate(np.where(m,x,-3000),axis=1)
    r=np.minimum.accumulate(np.where(m,x,3000)[:,::-1],axis=1)[:,::-1]
    xx=np.where(x-l<=r-x,l,r)
    d=(xx-x)**2
    out=np.take_along_axis(g,xx.clip(0,w-1),1)
    # Forward and backward sweeps propagate nearby colours vertically.
    for seq,step in [(range(1,h),1),(range(h-2,-1,-1),-1)]:
        dy=np.zeros(w,np.int32)
        for i in seq:
            e=d[i-step]+2*dy+1
            take=e<d[i]
            dy=np.where(take,dy+1,0)
            np.copyto(d[i],e,where=take)
            np.copyto(out[i],out[i-step],where=take)
    return out

DARK=(10,154)
ASH=(41,205)
DUST=(103,227)
CHALK=(176,239)
BONE=(137,232)
TAU=pi*2

def scatter(p,rng,num,origin,dx,dy,age,op=.8,light=.23,sz=4,fall=0):
    # A scatter of ink grains. Birth coordinates and velocities remain fixed.
    for i in range(num):
        x,y=origin
        x+=dx*rng.uniform(.05,1.1)*age
        y+=dy*rng.uniform(-.23,1)*age+fall*age**2
        w=rng.uniform(.24,1)**2*sz+.55
        val=140 if rng.random()<light else 4
        p.bit('grit',i,x,y,w*rng.uniform(.65,1.5),w,0,op*rng.uniform(.36,1),val,.73)

def fall(p,t,house=False):
    y=316 if house else 315
    r=random.Random(808 if house else 47)
    U=r.uniform
    # The centre of pressure is wider and flatter under the sill.
    d=ease((t+.12)/.97,4.55)
    peak=(1-.19*span(t,.034,.36))*(1-.96*span(t,.1,1.09))
    loss=.04+.9*t**1.45
    centre=378 if house else 318
    p.stamp('pool',253,y+3,centre+74*d, (43 if house else 75)*(1.2-.5*d),
            .82*(1-span(t,.02,1.04)),DARK,loss,angle=.015,flip=1)
    for i in range(4):
        p.stamp(('hair','dry','wash','hair')[i],U(226,275),y+U(0,32),U(240,325)+89*d,
                U(6,20),.63*peak, CHALK if i==1 else DARK,loss,angle=U(-.05,.05),flip=i%2)
    for sign in (-1,1):
        left=sign<0
        z=(.94 if left else 1.) if house else (.92 if left else 1.)
        src=256+sign*(94 if house else 61)
        edge=256+sign*((161 if house else 123)+(76 if house else 113)*d)*z
        w=abs(edge-src)
        # Turbulent outer plumes, shaded from the inside and broken up on the lift.
        for j in range(5):
            q=U(.65,1.09)
            h=(U(35,89) if house else U(60,112))*(.91+.21*span(t,0,.42)-.13*t)
            h*=((1.08 if left else .76) if house else (1.09 if left else .7))
            b=U(89,147)*(1+.28*t)
            if j==2 or (j==1 and not left):
                b*=1.6
                h*=.86
            x=src+sign*(w-b*(.55 if not house else .45))*q
            yy=y+U(-3,15)-h*(.42+.24*t)
            p.stamp('roll' if j in (1,2,4) else 'dab', x,yy,b,h,
                    (.57 if j<4 else .72)*peak, [DUST,ASH,DUST,BONE,ASH if not house else DUST][j],
                    loss*.83,angle=sign*U(-.21,.02),flip=(left^(j in ((1,2,3) if left else (0,2,4)))),
                    bend=.1,seed=j*2+sign)
        if not house:
            # Tongues of wet ink are forced through and past the dust.
            for j in range(3):
                b=(100+55*d)*U(.56,1)
                h=U(57,116)*(1.13-.68*d)*(1.18 if (left and j==0) else .94)
                x=src+sign*(w*U(.49,.94)-b*.37)
                p.stamp('jet',x,y+U(-6,6)-h*.42,b,h,.9*peak,
                        DARK if j!=1 else ASH,loss+.06,angle=U(-.22,.03)*sign,flip=left,
                        shear=(.29 if left else .06)*sign)
            # A sheet of escaping lead, sheared out along the ground.
            for j in range(3):
                h=[48,26,12][j]*(1.17-.48*d)
                b=w+37+17*j
                p.stamp(('wash','fat','dry')[j],edge-sign*b*.43,y-14+j*6,b,h,peak*.9,
                        [ASH,DARK,BONE][j],loss+.015*j,angle=(-.14+.025*j)*sign,flip=not left,
                        bend=-.2,seed=3 if left else .6)
        else:
            # Straw, grain and long narrow grey jets against the two corners.
            for j in range(5):
                b=(w+24)*(.74+.19*sin(j*2+sign))
                p.stamp('wash' if j%2 else 'dry',edge-sign*b*.39,y-10+j*3,b,28-j*4,peak*.88,
                        [ASH,DUST,CHALK,DARK,BONE][j],loss,angle=sign*(-.13+.048*j),flip=not left)
        for j in range(6):
            reach=U(.74,1.04)
            b=(w+U(45,79))*reach
            x=edge-sign*(b*.52+U(-6,23))
            yy=y+U(-10,9)
            thick=(U(8,23) if house else U(19,55))*(1.29-.6*d)
            p.stamp(('dry','wash','wash','fat','hair','dry')[j], x,yy,b,thick,
               peak*U(.48,.9), [DARK,DARK,BONE,ASH,CHALK,DARK][j],loss+.02,
               angle=U(-.14,.03)*sign,flip=(not left) if j in (0,3,5) else left^(j%2),bend=.07,seed=U(0,6))
        # The lip folds under and frays before the outer dust.
        jet_rng=random.Random((348 if house else 765)+sign)
        for j in range(4):
            wj=(106 if house else 123)+j*8
            p.stamp(['wash','hair','dry','hair'][j],edge-sign*wj*.39,y-4-j*4,wj,20+3*j,
                    peak*[.88,.91,.71,.75][j],(ASH,CHALK,DARK,DUST)[j],
                    loss+.047*j,angle=sign*(-.038*j-.025),flip=not left,bend=.14,seed=j)
        for j in range(48):
            dist=jet_rng.uniform(4,92)
            z=jet_rng.uniform(-.19,1.)
            wj=jet_rng.uniform(.78,4.1)
            yy=y+jet_rng.uniform(-10,9)-z*(1.28-d)*dist*.75
            xx=edge+sign*((29 if left else 20)-dist+8*d)
            p.bit('grit',j,xx,yy,wj*(1.5 if house else 1.1),wj*.84,
                  -.46*z*sign,peak*.76,134 if j%4==1 else 9)
        # Gravity, with horizontal skidding only after ground contact.
        for i in range(64):
            major=i<9
            start=U(-.12,.04)
            age=max(0.,t-start)
            a=U(.46,.87) if major else U(.22,.62)
            flight=sat(age/a)
            hop=(a/.8)**2*U(43,116)*(.79 if house else .91)
            base=U(51,122) if house else U(37,117)
            distance=U(17,220-base)
            x=256+sign*(base+distance*flight+13*ease((age-a)/.28))
            yy=y+U(-13,13)-4*hop*flight*(1-flight)
            alpha=span(age,-.04,.03)*(1-span(age,a-.12,a+.18))
            spin=U(-4.8,4.8)
            angle=U(-1.3,1.3)+spin*flight
            length=U(14,44) if major else U(2,11)
            bright=U(0,1)
            val=137 if bright<.2 else 4
            if house:
                if major:
                    kind='board' if i in (0,3,5) else 'thorn'
                    p.bit(kind,i,x,yy,length*1.19,length*(.38 if kind=='board' else .16),angle,alpha,31 if kind=='board' else val,1.04)
                else:
                    p.bit('thorn',i,x,yy,length*2,U(.8,2.8),angle,alpha*.86,22 if bright>.56 else 142,.86)
            else:
                size=length*(.51 if major else .5)
                p.bit('rock' if major else 'grit',i,x,yy,size*1.15,size*.85,angle,alpha,min(44,val),1.03)
        scatter(p,r,90,(src,y-8),sign*117,-71,.32+.68*d,peak,.25,4,26)
    if house:
        p.stamp('dry',259,y-6,341+64*d,12,peak*.58,DARK,loss+.04,flip=1)
        p.stamp('hair',270,y+1,368+65*d,19,peak*.83,CHALK,loss)

def arm(p,t):
    rng=random.Random(331)
    U=rng.uniform
    drive=ease((t+.26)/.9,2.58)
    edge=40+439*drive
    start=17+355*t**1.9
    op=1-.94*span(t,.12,1.04)
    loss=.087+.811*t**1.64
    # A heavy hand swells just before the end of the pass. The heel scrapes the floor.
    p.stamp('pool',edge*.50+15,205,edge*.91,31,.61*op,ASH,loss,angle=.015)
    for j in range(8):
        x=U(55,edge-37)
        b=U(60,144)
        h=U(37,85)*(1-t*.4)
        p.stamp('roll',x,206-h*.43,b,h,U(.38,.76)*op,DUST if j%3 else ASH,loss,
                angle=U(-.06,.04),flip=j%2,bend=.07,seed=j)
    def path(u):
        return 132+24*np.sin(2.84*u-.53)-21*u+7*np.sin(u*5+t*3)
    def heavy(u,x):
        return path(u), (94+37*np.sin(u*2.45))*(1.02-t*.4),(.29+.63*sm(u*1.34))
    for j in range(3):
        p.stroke(('hair','wash','dry')[j],start,edge+U(-11,16),
           lambda u,x:(path(u)+(-46+59*j),[31,132,23][j],1),.64*op,[ASH,BONE,DARK][j],loss)
    p.stroke('fat',start,edge,heavy,.94*op,DARK,loss+.066)
    p.stroke('wash',start+23,edge-8,
      lambda u,x:(path(u)+20*np.sin(u*4+.3),80-49*u,.83),op*.74,(55,211),loss+.03)
    p.stroke('dry',start+2,edge-9,
      lambda u,x:(path(u)-33+15*np.sin(5*u+t),25-17*u,1),op*.81,(130,221),loss)
    p.stroke('hair',start-15,edge+7,
      lambda u,x:(path(u)+39,42,1),op*.85,CHALK,loss)
    for j in range(23):
        y=U(184,219)
        xx=edge*U(.45,.97)
        p.stamp('dry',xx-53,y,U(60,116),U(2,12),op*U(.4,.89),DARK if j%4 else BONE,loss,angle=U(-.135,.05),flip=j%2)
    for i in range(78):
        x=U(.2,1.04)*edge
        y=U(179,217)-U(9,92)*4*t*(1-t)
        q=U(.38,3.7)
        p.bit('grit',i,x,y,q*U(1.2,3.3),q,U(-.42,.42)+t*.4,op*U(.4,.94),130 if i%5==1 else 8)
    scatter(p,rng,43,(edge-27,111),51,-89,.25+.74*drive,op,.33,5,33)

def spew(p,t):
    r=random.Random(95)
    U=r.uniform
    # Travel parameter is horizontal distance. Late packets always fall
    # through the same arc. Their varying velocities stretch the connections.
    lead=.414+1.061*t
    tail=-.229+1.083*t
    def curve(q):return 94-217*q+331*q*q
    def dy(q):return -217+662*q
    def stream(x,yoff):
        q=(x-30)/438
        b=lead-q
        a=.96+.081*np.sin(53*b)+.09*np.sin(22*b+.9)+.136*np.cos(35*b-1)
        yc=curve(q)+4*np.sin(19*b)+yoff
        return q,b,a,yc
    x0,x1=30+438*max(0,tail),min(469,30+438*lead)
    op=(1-.19*span(t,.056,.39))*(1-.95*span(t,.54,1.12))
    loss=.015+.82*span(t,.18,1.1)
    for j in range(5):
        def shape(u,x):
            q,b,a,yc=stream(x,[0,10,3,-4,-7][j])
            thick=([68,45,57,41,17][j] * a * (1.18-.35*q))
            end=sm((q-tail)*8+.1)*sm(b*12+.55)
            return yc,thick*(.3+.7*end), sm((1.05-q)*10)*end
        p.stroke(['wash','fat','fat','wash','dry'][j],x0,x1,shape,
                 op*[.91,.86,.86,.84,.74][j],[DUST,DARK,(37,132),(72,193),BONE][j],loss+.05*(j==2),flip=int(j==2))
    # Heavier and lighter globs diverge in both axes.
    for i in range(93):
        main=i<8
        b=[0,.085,.15,.27,.37,.425,.51,.59][i] if main else U(-.035,.72)
        q=lead-b
        k=U(-1,1)
        amp=U(7,15) if main else U(27,87)
        x=30+438*q
        y=curve(q)+k*amp*(.28+q)+5*sin(19*b)
        dia=U(16,30) if main else U(2,13)**1.2*.57
        if i==0:dia=41
        ang=atan2(dy(q),438)
        a=op*(1 if i==0 else .82)*span(q,-.023,.044)*(1-span(q,.95,1.037))*(1-span(y,208,233))
        if y<30:a*=span(y,12,30)
        p.bit('lead' if main or dia>=5 else 'grit',[1,0,2,1][i%4],x,y,
              dia*(1.55 if main else U(.94,1.74)),dia,ang+pi+U(-.24,.24),a,
              24 if i%5 else 51,1.05)
    for i in range(18):
        b=U(.02,.56)
        q=lead-b
        a=op*span(q,0,.12)*(1-span(q,.77,.99))
        y=curve(q)+U(21,51)*(q+.43)
        dia=U(1.4,7)
        p.bit('lead',i,30+438*q,y,dia*1.58,dia,pi+atan2(dy(q)+123,438),a,12,1.2)
    for j in range(3):
        def spine(u,x):
            q,b,a,yc=stream(x,0)
            return yc+[-4,5,13][j]+3.2*np.sin(32*b+j*.7),[28,14,9][j]*a,sm((q-tail)*7)
        p.stroke(('wash','hair','dry')[j],x0+6,x1-4,spine,
                 [.69,.86,.68][j]*op,[(77,169),(139,208),(23,89)][j],loss+.02)

def splash(p,t):
    rng=random.Random(63)
    U=rng.uniform
    y=330
    # A retained stain and three slow rings of dragged metal.
    d=ease((t+.067)/.94,3.65)
    w=185+240*d
    p.stamp('pool',252,y+4,w,55+50*d,.91,(11,131),.025,angle=-.035)
    p.stamp('pool',266,y,w*.72,50+12*d,.86,(47,155),.08,angle=.036,flip=3)
    p.stamp('hair',262,y+9,w*.72,42,.79,(135,206),.04,angle=-.018,bend=.16)
    p.stamp('dry',263,y+24,w*.52,13,.56,ASH,.12,flip=3)
    for j in range(19):
        ang=U(0,TAU)
        x=256+w*U(.33,.55)*cos(ang)
        yy=y+U(26,57)*sin(ang)*d
        dia=U(2,10)
        p.bit('lead',2,x,yy,dia*1.9,dia*.63,0,.85,5)
    op=1-span(t,.045,.64)
    loss=.03+.89*span(t,.01,.59)
    for sign in (-1,1):
        b=U(128,187)*(1+.33*d)
        h=U(141,213)*(.7+.47*sin(6*t))
        p.stamp('jet',256+sign*b*.38,y-.42*h,b,h,.82*op,ASH,loss,
               angle=sign*(t*.56-.04),flip=sign<0)
    # Spaced crown tips drag up ink webs, pinch free, and fall into the pool.
    for i in range(64):
        heavy=i<11
        theta=(i+U(-.32,.32))*TAU/11 if heavy else U(0,TAU)
        dx=cos(theta)
        z=sin(theta)
        dur=U(.51,.82) if heavy else U(.35,.84)
        phase=sat((t+U(.073,.184))/dur)
        base=256+dx*U(14,61)
        sy=y+z*30
        reach=U(159,231)
        height=U(84,230)*(dur/.78)**1.32
        X=base+(256+reach*dx-base)*phase*(1.09-.19*phase)+(i%4-1.68)*39*phase
        Y=sy-4*height*phase*(1-phase)
        dia=(U(18,41) if heavy else U(2,16))*(1-.44*phase)
        tilt=atan2(X-base,max(1,sy-Y))
        if heavy:
            # The upright ink stems narrow as the surface breaks.
            stem=1-span(phase,.3,.6)
            # Map from the drop back into a broad liquid foot.
            if stem>.01 and sy-Y>5:
                reg=p.region(min(X,base)-76,Y-5,max(X,base)+76,sy+8)
                _,xx,yy=reg
                along=(yy-Y+6)/(sy-Y+13)
                bend=(.65+.36*abs(dx))*(X-base+24*sin(i*2.4))*along*(1-along)
                xc=X+(base-X)*along-bend
                width=dia*(.69+.47*np.cos(6.28*along)+2.16*sat(along)**1.42)
                for m in range(3):
                    v=(xx-xc)/width
                    p.mark(reg,['fat','wash','dry'][m],along,(v+.18*m)/[1,.8,.17][m]+.5,
                           stem*[.95,.89,.65][m],[(19,125),(70,169),BONE][m],loss,width=sy-Y)
        squash=span(phase,.87,1)
        a=1-span(phase,.87,1)
        angle=tilt*.8+U(-.25,.25)
        if heavy and phase<.75:
            X+=4*(i%2-.5)*span(phase,.23,.57)
        p.bit('lead',3 if i%3==1 else 0,X,Y,dia*(1+1.25*squash),dia*(1.34-.94*squash),
               angle+2.65 if i%3==1 else angle,a,17 if heavy else 4,1.01)
    p.stamp('wash',247,y-4,221+81*d,55*op+20,.98*op,DARK,loss,flip=1)
    p.stamp('hair',239,y+5,229,35,.91*op,CHALK,loss)

def swoop(p,t):
    r=random.Random(54)
    U=r.uniform
    op=(1-.14*span(t,.061,.46))*(1-.955*span(t,.29,1.085))
    loss=.015+.93*t**1.68
    advance=ease((t+.28)/.977,3.1)
    end=465*advance+20
    # Three folds fly in the wake, each pulled taut at the leading edge.
    # A ripple takes time to travel from the leading edge back to the torn ends.
    for i,(base,phase,bias,height,thickness,lag) in enumerate([
           (78,1.32,-14,25,55,28),(155,4.44,53,22,49,46),(140,.2,-26,27,66,6)]):
        x0=[31,76,29][i]+(241+29*i)*t**1.34
        x1=end-lag+(i%2)*30
        def cloth(u,x):
            wave=phase+u*5.85+4.7*t
            yc=125+.85*(base-125+(bias+11*sin(phase+4*t))*(1-u)+height*np.sin(wave)*(1-.37*u)+16*np.sin(2.51*u-2*t))
            thick=(thickness+12*np.sin(wave+.7))*(1-.5*u)*(1+.12*sin(t*5))
            return yc,thick
        for j in range(6):
            def ribbon(u,x):
                y,h=cloth(u,x)
                v=[0,-.14,.14,.39,-.31,.18][j]
                y=y+h*(v+.078*np.cos(7*u+phase+j+t*6))
                h=h*[1.48,1,.87,.137,.33,.64][j]
                return y,h,(.4+.6*np.sin(u*pi*.72))*sm(u*5.2+.26)
            p.stroke(('silk','silk','silk','dry','hair','hair')[j],x0-3*j,x1+2*j,ribbon,
                     op*[.68,.95,.88,.74,.93,.87][j],[BONE,(23,154),CHALK,DARK,ASH,(171,230)][j],
                     loss+.035*(j%3),flip=(i+j)%4)
        # Fine threads separate in a slipstream.
        for j in range(4):
            off=U(-.79,.81)
            amp=U(8,24)
            a=U(0,5)
            p.stroke('hair' if j%2 else 'dry',x0+U(-17,39),x1+U(-50,16),
              lambda u,x:(cloth(u,x)[0]+cloth(u,x)[1]*off+amp*np.sin(7*u+a+5*t),
                          (6+j*1.9)*(1-.41*u),1),.85*op,[ASH,DARK,BONE,CHALK][j],loss+.02,flip=j)
    for i in range(54):
        q=U(.02,.94)
        x=23+q*(end-28)+(1-q)*175*t**1.5
        y=U(35,207)+13*sin(5*q+4*t+i)
        b=U(6,51)
        p.stamp('dry' if i%3 else 'silk',x,y,b,U(2,6),U(.26,.78)*op,CHALK if i%2 else DARK,
                loss+.05,angle=U(-.35,.29)+.14*cos(i+6*t),flip=i%4,bend=.11,seed=i)

def annular(p):
    reg=p.region(9,9,503,503)
    _,x,y=reg
    a=np.arctan2(y-256,x-256)
    rad=np.hypot(x-256,y-256)
    return reg,a,rad

def billow(p,t):
    rng=random.Random(394)
    U=rng.uniform
    reg,ang,rad=annular(p)
    f=ease((t+.099)/.72,4.2)
    op=(1-.19*span(t,.055,.38))*(1-.96*span(t,.45,1.078))
    loss=.018+.91*span(t,.23,1.12)
    # Irregular open lengths of skin with one edge still turning under itself.
    # angle, span, rise between edges, width, opening radius, phase
    folds=[(-.47,1.12,104,71,57,.51),(.42,1.43,112,112,34,1.8),
           (1.73,.97,70,72,61,3.5),(2.5,1.23,117,63,48,5.2),
           (3.49,1.62,92,118,38,2.4),(4.79,.83,78,89,52,.1),
           (5.32,.71,116,59,41,4.9)]
    for i,(angle,sweep,rise,thick,base,phase) in enumerate(folds):
        s=angle+.47*f+.25*t+.1*sin(t*4+phase)
        arc=sweep*(.89+.18*f-.13*t)
        u=((ang-s+.38)%TAU-.38)/arc
        wave=phase+5*t+5.7*u
        crest=base+57*f+(u-.05)*rise*(.61+.34*f)
        crest+=13*np.sin(wave)+9*np.sin(3*u+3*t+phase)
        h=thick*(.7+.31*f)*(.98+.22*np.sin(wave+1.3)-.56*u)
        for j in range(5):
            v=(rad-crest)/np.maximum(6,h)
            v=(v+[0,.21,-.08,.34,-.34][j]+.085*np.sin(wave+1.6*j))/[1.53,.82,1.12,.36,.21][j]+.5
            p.mark(reg,['silk','silk','silk','hair','dry'][j],u+.04*j-.08,v,
              op*[.58,.87,.92,.89,.88][j], [BONE,(28,164),CHALK,DARK,ASH][j],
              loss+.035*(j%3),mask=sm(u*4+.32),width=175,flip=(i+j)%4)
    for i in range(66):
        a=U(0,TAU)+.56*f+.38*t
        R=U(34,107)+f*U(52,119)
        b=U(4,37)
        p.stamp('dry' if i%3 else 'silk',256+R*cos(a),256+R*sin(a),b,U(2,12),op*U(.53,.93),
                [DARK,CHALK,ASH][i%3],loss,angle=a+U(-.23,1.4)+.25*sin(i+t*5),flip=i%4,bend=.14,seed=i)

def kick(p,t):
    r=random.Random(93)
    U=r.uniform
    d=ease((t+.26)/.86,2.22)
    x0=32+185*t**2
    x1=129+302*d
    op=1-.96*span(t,.14,1.02)
    loss=.045+.94*t**1.36
    p.stamp('pool',157+76*t,206,255,39,op*.7,DARK,loss)
    # The pressure changes sharply where the beam catches on the ground.
    for j in range(7):
        w=U(116,221)
        x=U(120,254)+94*t
        p.stamp('roll',x,178+U(-16,7),w,U(54,107),op*U(.54,.78),
                DUST if j%2 else ASH,loss,angle=U(-.33,.08),flip=j%2,bend=.116,seed=j)
    for j in range(8):
        def sweep(u,x):
            yc=185+12*np.sin(3*u)-139*(x/431)**3
            thick=(.46+.5*u+.25*np.sin(4*u))*[77,87,46,31,18,7,5,6][j]
            yc+=(-4,6,2,-6,17,-24,-30,27)[j]*(.35+.64*u)
            return yc,thick,1
        p.stroke(('wash','dry','dry','fat','dry','dry','dry','dry')[j],x0+U(-8,37),x1+U(-21,10),
                 sweep,op*[.58,.97,.84,.74,.87,.92,.8,.68][j],
                 (BONE,DARK,ASH,DARK,BONE,CHALK,DARK,DARK)[j],loss+.025*j,flip=2 if j%3 else 0)
    # A fan of tumbling wood. Large splinters travel with the swinging tip,
    # sawdust lags behind. No telegraph before the impact.
    for i in range(121):
        big=i<18
        tau=U(.6,1.19)
        age=(t+.17)/tau
        q=ease(age,1.69)
        dx=U(90,242)
        x=U(138,241)+dx*q
        y0=U(155,196)
        dy=U(46,143)
        y=y0-4*dy*age*(1-age)
        angle=U(-1.16,.13)+U(-2.96,2.84)*t
        active=(1-span(t,.2,1))*(1-span(age,.74,1.02))
        b=U(14,56) if big else U(2,21)
        light=120 if i%4==0 else 24
        h=b*(.3 if i in (1,7,13) else U(.065,.195))
        p.bit('board' if i in (1,7,13) else 'thorn',i,x,y,b,max(h,.9),angle,active,light,.92)
    scatter(p,r,69,(197,194),175,-98,.37+.62*d,op,.3,4,39)

def ring(p,t):
    reg,theta,r=annular(p)
    # One full turn sampled on [0,1). Non-uniform sectors and individual
    # radius profiles keep a specific brush head trackable across a half-step.
    turn=t*TAU
    rng=random.Random(129)
    U=rng.uniform
    ends=[.24,1.14,2.31,3.49,4.25,5.42]
    for i,head in enumerate(ends):
        sweep=(head-ends[i-1])%TAU
        phase=i*1.73
        u=((theta-turn-head+sweep+.45)%TAU-.45)/sweep
        radius=[180,173,168,176,176,165][i]
        width=[76,49,51,71,55,65][i]
        delta=[20,-9,4,17,-3,-6][i]
        mid=radius+.78*delta*(u-.52)+4*np.sin(3.9*u+phase)+1.6*np.sin(7*u+phase)
        h=width*(.54+.49*u+.09*np.sin(5*u+phase))
        # One main black rub with a dry outer contour, a pale inner return
        # stroke and very fine overrun from the previous hand.
        for j in range(6):
            v=(r-mid)/np.maximum(8,h)
            v=(v+[-.03,.02,-.09,.26,-.48,.49][j]+.04*np.sin(6*u+j+phase))/[1.31,1,.54,.42,.135,.09][j]+.5
            q=(u+[.21,.04,.035,.26,.08,.36][j])/[1.12,.985,.951,1.12,1.04,1.14][j]
            pigment=[BONE,DARK,(23,140),CHALK,ASH,DARK][j]
            if i==2 and j==1:pigment=(64,203)
            p.mark(reg,('silk','dry','dry','dry','dry','dry')[j],q,v,
                [.83,.99,.81,.83,.92,.85][j],pigment,.03+.051*(i%3)+(.24 if j==2 else 0),
                mask=.54+.46*sm(u*2.35),width=183,flip=(i+j)%2*2)
        for j in range(14):
            a=head+turn+U(-.56,.075)
            dist=radius+U(-44,45)
            size=U(.9,5)
            p.bit('grit',j,256+cos(a)*dist,256+sin(a)*dist,size*U(1,3.1),size,a+pi/2,.74,143 if j%3 else 8)
def frame(name,f):
    h,k,*_=SPEC[name]
    p=Paper(h)
    t=f/(k if name=='six-ring' else k-1)
    {'belly-fall':fall,'arm-sweep':arm,'lead-spew':spew,'lead-splash':splash,
     'skin-swoop':swoop,'skin-billow':billow,'house-kick':kick,
     'house-sit':lambda p,t:fall(p,t,True),'six-ring':ring}[name](p,t)
    if name=='six-ring':
        # Integrate a short shutter tail in the direction of travel.
        for q in (p.c,p.a):
            src=Image.fromarray(q)
            q*=.60
            for deg,weight in ((1.5,.11),(3,.09),(4.5,.075),(6,.06),(8,.04),(10,.025)):
                q+=weight*np.asarray(src.rotate(deg,Image.Resampling.BILINEAR))
    # Keep background silhouettes legible even under the densest overlaps.
    density={'belly-fall':.91,'arm-sweep':.84,'lead-spew':.98,'lead-splash':.96,
             'skin-swoop':.85,'skin-billow':.86,'house-kick':.93,'house-sit':.91,'six-ring':.92}[name]
    # Give the first two exposures the weight of the blow, then shed density
    # as the footprint expands. The held pool and turning ring stay continuous.
    if name not in ('six-ring','lead-splash'):
        fade={'skin-billow':.108,'lead-spew':.118,'skin-swoop':.083,
              'arm-sweep':.079,'house-kick':.066,'house-sit':.055,'belly-fall':.052}[name]
        density*=1-fade*span(f,.82,2.3)
    p.a*=density
    p.c*=density
    return p.finish()

def render(name):
    h,k,*_=SPEC[name]
    atlas=Image.new('RGBA',(2048,h*((k+3)//4)),(81,79,75,0))
    for f in range(k):
        im=frame(name,f)
        atlas.paste(im,(f%4*512,f//4*h))
    atlas.save(OUT/(name+'.png'),compress_level=6)
    print(name,flush=True)
def render_all(names):
    with ProcessPoolExecutor(min(5,len(names))) as pool:
        list(pool.map(render,names))
    (OUT/'effects.json').write_text(json.dumps(manifest(),indent=2)+'\n')

# Review tools and offline player
def unpack(name):
    h,k,*_=SPEC[name]
    a=Image.open(OUT/(name+'.png'))
    return [a.crop((i%4*512,i//4*h,i%4*512+512,i//4*h+h)) for i in range(k)]
@lru_cache(8)
def ground(w,h,dark):
    # Texture from the paving in the Swallower arena, with a very shallow wash.
    src=Image.open('refs/3.jpg').convert('L').crop((150,678,787,913))
    z=np.asarray(src.resize((w,h),Image.Resampling.BICUBIC),np.float32)
    y,x=np.ogrid[-1:1:h*1j,-1:1:w*1j]
    a=np.random.default_rng(77).standard_normal((h,w),dtype=np.float32)
    v=.34*(z-z.mean())+a*2.1+field(w,h,153)*2.8-5*(x*x+y*y)
    v=(48 if dark else 209)+v*(.86 if dark else 1)
    return Image.fromarray(np.uint8(np.clip(v[:,:,None]*[1.028,1,.944],0,255)))
@lru_cache(20)
def font(px,kind='serif'):
    paths={'serif':('/System/Library/Fonts/Supplemental/Georgia.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'),
           'sans':('/System/Library/Fonts/Supplemental/Arial.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),
           'mono':('/System/Library/Fonts/Menlo.ttc','/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf')}
    for f in paths[kind]:
        if Path(f).exists():return ImageFont.truetype(f,px)
    return ImageFont.load_default(size=px)
def label(im,xy,txt,sz=16,color='#d5d0c7',kind='mono',anchor='lm',track=0):
    draw=ImageDraw.Draw(im)
    ft=font(sz,kind)
    if not track:
        draw.text(xy,txt,fill=color,font=ft,anchor=anchor)
    else:
        x,y=xy
        for ch in txt:
            draw.text((x,y),ch,fill=color,font=ft,anchor=anchor)
            x+=ft.getlength(ch)+track
def onto(bg,im,x=0,y=0):
    bg.paste(im,(int(x),int(y)),im.getchannel('A'))
    return bg
def scale(im,w):
    return im.resize((w,round(w*im.height/im.width)),Image.Resampling.LANCZOS)
# Height limits for a close look, only the review media crops empty margins.
def window(n):
    return {'belly-fall':(164,403),'house-sit':(163,402),'lead-splash':(55,421),
            'six-ring':(12,500),'skin-billow':(12,500)}.get(n,(0,256))
def proofs():
    pack={n:unpack(n) for n in SPEC}
    for dark in (False,True):
        w=310
        H=0
        for n in SPEC:
            y0,y1=window(n)
            H+=round((y1-y0)*w/512)+4
        out=Image.new('RGB',(5*w,H),'#817e75')
        y=0
        for n,frames in pack.items():
            h,k,*_=SPEC[n]
            a,b=window(n)
            for i,f in enumerate([0,1 if n!='six-ring' else 2,round(.33*k),int(.56*k),int(k*.8)]):
                tile=ground(512,b-a,dark).copy()
                onto(tile,frames[f],0,-a)
                tile=scale(tile,w)
                out.paste(tile,(i*w,y))
            y+=tile.height+4
        out.save(WORK/('dark.jpg' if dark else 'light.jpg'),quality=94)
    game=Image.new('RGB',(3*540,3*304))
    for j,(n,frames) in enumerate(pack.items()):
        ref=[3,3,3,1,4,3,5,2,5][j]
        g=Image.open('refs/'+str(ref)+'.jpg').resize((1080,608))
        h,k,d,(x,y),m,face=SPEC[n]
        f=[2,2,2,1,2,4,2,2,0][j]
        w=[723,565,500,261,722,525,570,875,703][j]
        im=scale(frames[f],w)
        if face=='ground':
            im=im.resize((w,int(w*.31)),Image.Resampling.LANCZOS)
        X,Y=[(540,394),(539,375),(540,143),(765,488),(540,363),(540,268),(374,468),(540,431),(555,461)][j]
        onto(g,im,X-w*x/512,Y-im.height*y/h)
        game.paste(scale(g,540),(540*(j%3),304*(j//3)))
    game.save(WORK/'game.jpg',quality=96)
    for n,frames in pack.items():
        h,k,*_=SPEC[n]
        a,b=window(n)
        h=b-a
        w=260
        hh=round(w*h/512)
        pairs=Image.new('RGB',(w*5,hh*2*math.ceil(k/5)),'#181716')
        prev=None
        means=[]
        changes=[]
        boxes=[]
        for i,im in enumerate(frames):
            rgba=np.asarray(im,dtype=np.float32)
            A=rgba[:,:,3]/255
            V=rgba[:,:,1]
            means.append([round(np.sum(A)/100),round(np.sum(A*(V-40))/1e4),round(np.sum(A*(210-V))/1e4)])
            boxes.append(im.getbbox())
            tile=ground(512,h,False).copy()
            onto(tile,im,0,-a)
            x,y=w*(i%5),hh*2*(i//5)
            pairs.paste(scale(tile,w),(x,y))
            pix=np.stack((A,A*V/255),2)
            if prev is not None:
                d=pix-prev
                v=np.maximum(np.abs(d[:,:,0]),np.abs(d[:,:,1]))
                changes.append(round(np.sum(v)/100))
                comp=np.stack((np.maximum(-d[:,:,0],0),np.abs(d[:,:,1]),np.maximum(d[:,:,0],0)),2)
                pairs.paste(scale(Image.fromarray(np.uint8(255*sat(comp[a:b]*1.36))),w),(x,y+hh))
            prev=pix
        pairs.save(WORK/(n+'-motion.jpg'),quality=94)
        print(n,'coverage / dark / light / change')
        for col in zip(*means):print(*col)
        print('  ',*changes)
        print('limits',min(q[0] for q in boxes if q),min(q[1] for q in boxes if q),max(q[2] for q in boxes if q),max(q[3] for q in boxes if q))

HTML = r"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="dark">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src 'self' data: file:;">
<title>Lighter Than the Dead · Attacks</title>
<style>
*{box-sizing:border-box}
:root{--ink:#171715;--paper:#ebe6dc;--muted:#bbb5a9;--rule:#494740;--small:12px/1.4 ui-monospace,Menlo,monospace}
body{background:var(--ink);color:var(--paper);margin:0;font:16px Georgia,serif}
main,header,.barin,footer{max-width:1600px;margin:auto;padding-inline:clamp(14px,3.8vw,70px)}
header{padding-block:38px 24px;display:flex;align-items:end;justify-content:space-between;gap:14px;flex-wrap:wrap}
h1,h2,h3,p{margin:0;font-weight:normal}
h1{font:clamp(29px,4vw,58px)/1.1 Georgia,serif;letter-spacing:-.04em}
.meta,.caps,button,output,footer,select{font:var(--small);color:var(--muted);font-variant-numeric:tabular-nums}
.caps,button{letter-spacing:.12em;text-transform:uppercase}
.caps{font-size:11px}
header .caps{padding-bottom:10px}
nav{position:sticky;top:0;z-index:2;background:var(--ink);border-block:1px solid var(--rule)}
.barin,.group,.name,.control,.pairtop,.buttons{display:flex;align-items:center;gap:12px}
.barin{min-height:58px;justify-content:space-between;flex-wrap:wrap;padding-block:8px}
button,select{cursor:pointer;background:var(--ink);border:1px solid #716d64;color:var(--paper);padding:8px 13px;border-radius:2px}
button:hover,button:focus-visible,select:hover{border-color:var(--paper)}
#play{background:var(--paper);color:var(--ink);min-width:90px}
button:focus-visible,input:focus-visible,select:focus-visible{outline:2px solid var(--paper);outline-offset:3px}
.group{margin:38px 0 3px;align-items:baseline}
.group:after{content:"";flex:1;border-top:1px solid var(--rule);align-self:center;margin-left:10px}
h2{font:italic 28px Georgia,serif}
article{padding-block:20px 11px;display:grid;grid-template-columns:1fr 1fr;gap:10px clamp(12px,2.5vw,40px)}
.name{grid-column:1/-1;align-items:baseline;gap:14px;flex-wrap:wrap}
h3{font:22px Georgia,serif}
.pairtop,.control{justify-content:space-between}
.pairtop{margin-bottom:7px}
.pairtop .caps:first-child{color:var(--paper)}
.both{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:2px}
canvas{width:100%;height:auto;background-size:100% 100%;display:block}
canvas:first-child{background-image:url(@@DAY@@)}
canvas:last-child{background-image:url(@@NIGHT@@)}
.control{grid-column:1/-1}
input{min-width:40px;flex:1;cursor:ew-resize;accent-color:#d7cfc0;height:11px}
output{min-width:58px;text-align:right}
body[data-view=normal] .slow,body[data-view=slow] .normal{display:none}
body[data-view=normal] article,body[data-view=slow] article{grid-template-columns:1fr;max-width:1060px;margin:auto}
footer{border-top:1px solid var(--rule);margin-top:28px;padding-block:18px 40px}
@media(max-width:800px){article{grid-template-columns:1fr;row-gap:14px}.barin>.caps{display:none}header{padding-block:26px 18px}.group{margin-top:26px}h2{font-size:24px}}
@media(max-width:430px){.buttons{gap:6px}button,select{font-size:11px;padding:7px}#play{min-width:65px}article .name{gap:7px}.name .meta{font-size:10px}.pairtop .caps{font-size:10px}}
</style>
<header>
 <div><div class="caps">Boss attacks &nbsp; / &nbsp; Motion studies</div><h1>Lighter Than the Dead</h1></div>
 <div class="meta">09 attacks &nbsp; · &nbsp; 104 frames</div>
</header>
<nav aria-label="Playback"><div class="barin">
 <div class="buttons"><button id="play">Pause</button><button id="restart">Restart</button></div>
 <span class="caps">Light stone &nbsp; / &nbsp; Dark stone</span>
 <select id="view" aria-label="Playback comparison">
 <option value="both">Both speeds</option><option value="normal">Game speed</option><option value="slow">Quarter speed</option></select>
</div></nav>
<main id="list"></main>
<footer>Drag a timeline to pause and inspect both speeds on the same frame. Space toggles playback. The ring turns once per attack.</footer>
<script>
const effects=@@DATA@@, crop=@@CROP@@, rows=[];
const byId=id=>document.getElementById(id);
let playing=!matchMedia('(prefers-reduced-motion: reduce)').matches, last=0, loaded=false;
const pad=n=>String(n).padStart(2,'0');
function node(tag,cls,txt,parent){
  const el=document.createElement(tag);el.className=cls;el.textContent=txt;parent.append(el);return el;
}
function paint(row,take,idx){
  if(idx===take.idx || !loaded)return;
  take.idx=idx;
  const {im,data,a,b}=row;
  const top=Math.floor(idx/4)*data.height+a, left=idx%4*512;
  for(const ctx of take.ctx){
    ctx.clearRect(0,0,512,b-a);ctx.drawImage(im,left,top,512,b-a,0,0,512,b-a);
  }
  take.counter.textContent=pad(idx+1)+' / '+pad(data.frames);
  if(take.speed===(byId('view').value==='slow' ? .25 : 1))row.seek.value=idx;
}
function redraw(row){
  for(const t of row.takes)paint(row,t,Math.min(row.data.frames-1,Math.floor(t.time*t.speed*row.data.frames/row.data.seconds+1e-7)));
}
function seek(row,f){
  for(const t of row.takes)t.time=f*row.data.seconds/row.data.frames/t.speed;
  redraw(row);
}
function toggle(b){
  playing=b;last=performance.now();
  byId('play').textContent=b?'Pause':'Play';
}
for(const [j,[name,data]] of Object.entries(effects).entries()){
  if(j===0||j===6){
    const head=node('div','group','',byId('list'));
    node('span','caps',j?'II':'I',head);
    node('h2','',j?'The Household':'The Swallower',head);
  }
  const el=node('article','','',byId('list'));
  const title=node('div','name','',el);
  node('span','caps',pad(j+1),title);
  node('h3','',name,title);
  node('span','meta',data.seconds+' s   ·   '+data.width+' × '+data.height+'   ·   '+data.size+' m',title);
  const [a,b]=crop[name], im=new Image(),row={data,a,b,im,takes:[]};
  im.src=data.file;
  for(const speed of [1,.25]){
    const part=node('div',speed===1?'normal':'slow','',el);
    const top=node('div','pairtop','',part);
    node('span','caps',speed===1?'Game speed   /   1×':'Quarter speed   /   ¼×',top);
    const counter=node('output','','',top);
    const pair=node('div','both','',part),ctx=[];
    for(const bg of ['light','dark']){
      const c=node('canvas','','',pair);c.width=512;c.height=b-a;
      c.setAttribute('aria-label',name+' on '+bg+' stone at '+speed+' speed');
      ctx.push(c.getContext('2d'));
    }
    row.takes.push({speed,ctx,counter,idx:-1,time:0});
  }
  const controls=node('div','control','',el);
  row.seek=node('input','','',controls);
  Object.assign(row.seek,{type:'range',min:0,step:1,max:data.frames-1,value:0});
  row.seek.setAttribute('aria-label',name+' frame');
  row.seek.oninput=()=>{toggle(false);seek(row,Number(row.seek.value));};
  rows.push(row);
}
function tick(now){
  if(playing&&!document.hidden){
    const dt=Math.max(0,(now-last)/1000);
    for(const row of rows){
      for(const t of row.takes){
        const period=row.data.seconds/t.speed+(row.data.faces==='ground'?0:.335);
        t.time=(t.time+dt)%period;
      }
      redraw(row);
    }
  }
  last=now;requestAnimationFrame(tick);
}
toggle(playing);
byId('view').onchange=e=>{
 const choice=e.target.value;
 document.body.dataset.view=choice;
 for(const r of rows)r.seek.value=r.takes[choice==='slow'?1:0].idx;
};
byId('play').onclick=()=>toggle(!playing);
byId('restart').onclick=()=>{rows.forEach(r=>seek(r,0));toggle(true);};
document.addEventListener('visibilitychange',()=>last=performance.now());
document.addEventListener('keydown',e=>{
 if(e.code==='Space'&&e.target===document.body){e.preventDefault();toggle(!playing);}
});
Promise.all(rows.map(r=>r.im.decode())).then(()=>{
 loaded=true;last=performance.now();
 rows.forEach(r=>seek(r,playing?0:1));
 requestAnimationFrame(tick);
}).catch(()=>byId('list').textContent='Keep the nine PNG sheets beside preview.html.');
</script>
</html>"""

def page():
    import base64, io
    def jpeg(dark):
        stream=io.BytesIO()
        ground(512,340,dark).save(stream,format='JPEG',quality=87)
        return 'data:image/jpeg;base64,'+base64.b64encode(stream.getvalue()).decode('ascii')
    html=HTML.replace('@@DAY@@',jpeg(False)).replace('@@NIGHT@@',jpeg(True))
    html=html.replace('@@DATA@@',json.dumps(manifest())).replace('@@CROP@@',json.dumps({n:window(n) for n in SPEC}))
    (OUT/'preview.html').write_text(html)

PAPER='#eee9de'
SILVER='#beb9af'
SOOT='#1b1b19'
RULE='#55534e'
def text_rule(im,x,y,end):
    ImageDraw.Draw(im).line((x,y,end,y),fill=RULE)
def sheet():
    # Four key exposures, two on each value of stone.
    moments=[[0,2,5,8],[0,1,3,5],[0,3,5,8],[0,1,3,9],[0,2,4,6],
             [0,2,5,7],[0,2,4,6],[0,2,5,8],[0,3,6,9]]
    W=2048
    tw=434
    heights=[round((window(n)[1]-window(n)[0])/512*tw) for n in SPEC]
    H=146+sum(heights)+len(SPEC)*12+2*60+32
    im=Image.new('RGB',(W,H),SOOT)
    label(im,(42,47),'BOSS ATTACKS    /    FOUR EXPOSURES',16,SILVER,track=2)
    label(im,(39,99),'Lighter Than the Dead',53,PAPER,'serif')
    label(im,(W-42,98),'09  ATTACKS     /     104  FRAMES',19,SILVER,anchor='rm')
    y=146
    for i,(name,(h,k,d,_,m,face)) in enumerate(SPEC.items()):
        if i in (0,6):
            text_rule(im,42,y,W-42)
            label(im,(42,y+29),'I    THE SWALLOWER' if i==0 else 'II   THE HOUSEHOLD',17,PAPER,track=2)
            y+=60
        frames=unpack(name)
        a,b=window(name)
        th=heights[i]
        cy=y+th//2
        label(im,(42,cy-51),f'{i+1:02}',16,SILVER)
        label(im,(42,cy-13),name,29,PAPER,'serif')
        label(im,(42,cy+30),f'{k} FR   /   {d:g} s',16,SILVER)
        label(im,(42,cy+56),f'{m:g} m    {face.upper()}',15,SILVER)
        for j,idx in enumerate(moments[i]):
            tile=ground(512,b-a,j>=2).copy()
            onto(tile,frames[idx],0,-a)
            tile=scale(tile,tw)
            label(tile,(12,16),f'{idx+1:02}',15,'#625f58' if j<2 else SILVER)
            im.paste(tile,(W-42-4*tw-3*4+j*(tw+4),y))
        y+=th+12
    im.save(OUT/'sheet.jpg',quality=96,subsampling=0)

FPS=60
SCENES=[
    (4.8,'The Swallower',['belly-fall','arm-sweep']),
    (3.6,'The Swallower',['lead-spew','lead-splash']),
    (3.6,'The Swallower',['skin-swoop','skin-billow']),
    (4.8,'The Household',['house-kick','house-sit']),
    (3.2,'The Household',['six-ring'])]

def film_tile(im,name,w,h,dark):
    tile=ground(w,h,dark).copy()
    a,b=window(name)
    k=min((w-6)/512,(h-4)/(b-a))
    stamp=scale(im.crop((0,a,512,b)),round(512*k))
    return onto(tile,stamp,(w-stamp.width)//2,(h-stamp.height)//2)
def scene(index):
    duration,boss,names=SCENES[index]
    base=Image.new('RGB',(1280,720),SOOT)
    label(base,(33,38),'Lighter Than the Dead',31,PAPER,'serif')
    label(base,(1246,39),boss.upper()+f'      /      {index+1:02}   OF   05',14,SILVER,anchor='rm')
    text_rule(base,34,74,1246)
    layers=[]
    def place_pair(n,images,x,y,w,h,rate,stacked=False):
        for j in range(2):
            tiles=[film_tile(im,n,w,h,j) for im in images]
            layers.append((n,rate,x+(0 if stacked else j*(w+2)),y+(j*(h+2) if stacked else 0),tiles))
    for j,n in enumerate(names):
        frames=unpack(n)
        h,k,d,pt,m,face=SPEC[n]
        if len(names)==1:
            label(base,(34,143),n,38,PAPER,'serif')
            label(base,(36,191),'12 FRAMES    /    0.8 s',14,SILVER)
            label(base,(36,221),'GROUND    /    6.8 m',14,SILVER)
            label(base,(36,325),'One revolution',20,PAPER,'serif')
            label(base,(36,358),'Clockwise from above',17,SILVER,'sans')
            for rate,x in ((1,353),(.25,819)):
                label(base,(x,108),'GAME SPEED    /    1×' if rate==1 else 'QUARTER SPEED    /    ¼×',15,PAPER,track=1)
                place_pair(n,frames,x,134,426,276,rate,True)
        else:
            top=79+j*306
            if j:text_rule(base,34,top,1246)
            label(base,(34,top+31),n,26,PAPER,'serif')
            label(base,(219,top+32),f'{k} FR    /    {d:g} s',14,SILVER)
            label(base,(629,top+32),'GAME SPEED   /   1×',14,PAPER,anchor='rm')
            label(base,(1246,top+32),'QUARTER SPEED   /   ¼×',14,PAPER,anchor='rm')
            place_pair(n,frames,34,top+57,297,234,1)
            place_pair(n,frames,650,top+57,297,234,.25)
    def stream():
        total=round(duration*FPS)
        for i in range(total):
            fr=base.copy()
            for n,rate,x,y,tiles in layers:
                # Preserve exact authored exposure duration. Freeze the last
                # cel only during the short pause between blows.
                run=round(FPS*SPEC[n][2]/rate)
                cycles=max(1,total//run)
                ticks=(i*cycles)%total
                f=min(len(tiles)-1,ticks*len(tiles)//(cycles*run))
                fr.paste(tiles[f],(x,y))
            yield fr
    return stream()

def movie():
    import subprocess
    args=['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-y',
          '-f','rawvideo','-pix_fmt','rgb24','-s:v','1280x720','-r',str(FPS),
          '-i','-','-an','-c:v','libx264','-pix_fmt','yuv420p','-preset','veryfast',
          '-crf','16','-movflags','+faststart',str(OUT/'preview.mp4')]
    with subprocess.Popen(args,stdin=subprocess.PIPE) as pipe:
        for i in range(len(SCENES)):
            for pic in scene(i):pipe.stdin.write(pic.tobytes())
        pipe.stdin.close()
        if pipe.wait():raise RuntimeError('ffmpeg could not write preview.mp4')

def notes():
    (OUT/'notes.md').write_text("""# Lighter Than the Dead

The widths are estimates from the bosses’ heights. Check them against collision in the game. At the proposed scale the lead travels about 6.2 m right and 1.6 m down from its release point.

Anchors use the top-left origin. Start each sheet on contact or release. Hold the last lead-splash frame for the puddle.

The straw in house-sit is easy to lose on pale paving. The six brush heads still move in noticeable steps at quarter speed. I kept the dry edges and the empty centre clear.
""",encoding='utf8')

def validate():
    data=json.loads((OUT/'effects.json').read_text())
    assert data==manifest()
    for n,m in data.items():
        sheet=Image.open(OUT/m['file'])
        assert sheet.mode=='RGBA' and sheet.size==(2048,m['rows']*m['height'])
        for i in range(m['rows']*4):
            x,y=i%4*512,i//4*m['height']
            im=sheet.crop((x,y,x+512,y+m['height']))
            a=np.asarray(im.getchannel('A'))
            if i>=m['frames']:
                assert not np.any(a)
                continue
            assert not a[:6].any() and not a[-6:].any() and not a[:,:6].any() and not a[:,-6:].any()
            assert a.max()>1
            if n=='six-ring':
                assert a[176:336,176:336].max()==0
            rgb=np.asarray(im)[:,:,:3]
            # Transparent neighbours have a local pigment, never a white mat.
            assert rgb[a==0].max()<255 and rgb[a==0].min()>0
            touching=np.zeros(a.shape,bool)
            matching=np.zeros_like(touching)
            for shift,axis in ((1,0),(-1,0),(1,1),(-1,1)):
                inside=np.roll(a,shift,axis)>0
                touching|=inside
                matching|=inside & (np.roll(rgb[:,:,1],shift,axis)==rgb[:,:,1])
            assert not ((a==0)&touching&~matching).any(),(n,i)
    print('Validated all nine atlases and 104 painted frames.',flush=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--proof',action='store_true',help='skip the movie for a faster working proof')
    parser.add_argument('--media',action='store_true',help='reuse existing atlases and regenerate review media')
    parser.add_argument('effects',nargs='*',help='repaint specific effects instead of the full set')
    args=parser.parse_args()
    names=args.effects or list(SPEC)
    for n in names:
        if n not in SPEC:parser.error('Unknown effect '+n)
    if not args.media:
        missing=[n for n in SPEC if n not in names and not (OUT/(n+'.png')).exists()]
        render_all(names+missing)
    validate()
    proofs()
    sheet()
    page()
    notes()
    if not args.proof:movie()
if __name__=='__main__':
    main()
