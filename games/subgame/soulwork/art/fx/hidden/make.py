"""Build the hidden sword plates. Run python3 make.py here (Pillow, numpy, ffmpeg).
Use --study for motion checks or --proof for a quick sheet pass without encoding.
Frame coordinates, including brush thickness and gravity, are in final texels.
"""
from pathlib import Path as FilePath
import argparse, json, math, os, subprocess, time
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = FilePath(__file__).resolve().parent
os.chdir(BASE)
OUT, WORK = FilePath('out'), FilePath('work')
OUT.mkdir(exist_ok=True)
WORK.mkdir(exist_ok=True)
# count, duration, foot/contact pivot, world span, proof frames (zero-based)
SHOW = {
 'cut-hold': (12, 1.0, (.5,.755), 3.65, (0,3,6,9)),
 'cut-one': (14, .9, (.451,.804), 4.8, (0,1,5,10)),
 'cut-two': (14, 1., (.427,.756), 5.8, (0,1,6,10)),
 'cut-three': (18, 1.5, (.5,.625), 7.5, (0,2,7,13)),
 'cut-three-ground': (16, 1.3, (.5,.5), 8.7, (0,2,7,10)),
 'cut-hit': (12, .7, (.5,.50), 2.7, (0,2,5,8)),
 'cut-after': (14, 1.8, (.5,.675), 6.3, (0,4,7,9))
}
SLOW = list(SHOW)[1:6]
S=2
N=512*S
PI=math.pi
sin, cos, exp, sqrt = np.sin,np.cos,np.exp,np.sqrt
def sat(x): return np.clip(x,0.,1.)
def mix(x,y,k): return x+(y-x)*k
def sm(a,b,x):
    t=sat((x-a)/(b-a))
    return t*t*(3-2*t)
def gate(a,b,c,d,x): return sm(a,b,x)*sm(d,c,x)
def hill(x,c,w): return exp(-((x-c)/w)**2)
def interp(x,pts): return np.interp(x,np.linspace(0,1,len(pts)),pts).astype('f')
def rand(seed): return np.random.default_rng(seed)
def paper(v): return (v+5,v+1,v-10)
def black(v): return (v+1,v,v-0.5)
def blend(c,d,t): return tuple(mix(x,y,t) for x,y in zip(c,d))

# Transmittance from the actual paintings. Borders are empty texels.
def scan(name):
    a=np.asarray(Image.open('art/'+name+'.png').convert('L'),dtype='f')
    return sat((249-a)/227)
def trim(a):
    a=a.copy()
    a[[0,-1],:]=a[:,[0,-1]]=0
    return a
sumi=scan('sumi')
BRUSH=[trim(sumi[i:j]) for i,j in [(0,287),(308,499),(515,779),(794,1024)]]
bits=scan('fragments')
MARK=[trim(bits[a:b,l:r]) for a,b,xx in [(0,428,[0,384,768,1152,1536]),(450,674,[0,384,768,1152,1536]),(687,1008,[0,384,770,1158,1536])] for l,r in zip(xx,xx[1:])]
def tex(im,u,v):
    # Bilinear interpolation. u and v can be outside the brush.
    h,w=im.shape
    x=sat(u)*(w-1.001)
    y=sat(v)*(h-1.001)
    xi=x.astype('i'); yi=y.astype('i')
    fx=x-xi.astype('f'); fy=y-yi.astype('f')
    a=yi*w+xi
    t=im.ravel()
    return mix(mix(t[a],t[a+1],fx),mix(t[a+w],t[a+w+1],fx),fy)
TEXNOISE=rand(795).uniform(-1,1,(1024,1024)).astype('f')
def noise(x,y,k=0):
    return tex(TEXNOISE,((x+139.6*k)%1000)*.001,((y+76.4*k)%1000)*.001)
@lru_cache(None)
def table(seed): return rand(seed).uniform(-1,1,4096).astype('f')
def n1(x,k):
    i=x+1000
    j=i.astype('i')
    t=i-j.astype('f')
    return mix(table(k)[j],table(k)[j+1],t*t*(3-2*t))
def fringe(x,k):
    return .55*n1(x*.12,k)+.29*n1(x*.48,k+1)+.18*n1(x*1.22,k+2)

class Paint:
    """Premultiplied only while painting. Average subsamples before unpremultiplying."""
    def __init__(self):
        self.p=np.zeros((N,N,4),dtype='f')
    def put(self,at,opacity,col):
        a=sat(opacity)
        p=self.p[at]
        for i,c in enumerate(col):
            p[...,i]+=a*(c-p[...,i])
        p[...,3]+=a*(1-p[...,3])
        if not isinstance(at[0],slice): self.p[at]=p
    def finish(self):
        p=self.p.reshape(512,S,512,S,4).mean((1,3))
        a=p[:,:,3]
        p[:,:,:3]/=np.maximum(a[...,None],1e-8)
        # Let escaping droplets dry before they reach the safety gutter.
        edge=sm(7,23,np.minimum(np.arange(512),np.arange(511,-1,-1))).astype('f')
        a*=255*edge[:,None]*edge[None,:]
        return Image.fromarray(np.clip(p+.5,0,255).astype('uint8'))
    def mark(self,k,x,y,w,h,angle,opacity=1.,value=19,edge=1.,dry=0.,flip=1):
        """A flake, drop, dust plume or grain with its own moving brush coordinates."""
        if opacity<=.002 or w<.18 or h<.18:return
        co,si=math.cos(angle),math.sin(angle)
        dx=.68*(abs(co)*w+abs(si)*h)+1
        dy=.68*(abs(co)*h+abs(si)*w)+1
        l,r=max(0,int((x-dx)*S)),min(N,int((x+dx)*S)+1)
        t,b=max(0,int((y-dy)*S)),min(N,int((y+dy)*S)+1)
        if r<=l or b<=t: return
        at=(slice(t,b),slice(l,r))
        xx=(np.arange(l,r,dtype='f')[None,:]+.5)/S-x
        yy=(np.arange(t,b,dtype='f')[:,None]+.5)/S-y
        u=(xx*co+yy*si)*flip/w
        v=(yy*co-xx*si)/h
        if k==-1:
            d=(u*u+v*v+u*v*.23)
            m=sm(.28,.12,d)
            rim=sm(.47,.18,(u-.075)**2+(v-.101)**2)*.86
            col=black(value)
        else:
            m=tex(MARK[k],.5+u,.5+v)
            if k>=8:
                tone=sm(.035,.55,m)
                a=sat(m*2.6)*sm(dry*.61-.09,dry*.61+.08,m+.08*noise(u*23,v*20,k))
                self.put(at,opacity*a,paper(mix(217,54,tone)))
                return
            rim=tex(MARK[k],.5+u/(1+min(.48,4/w)),.5+(v-1.16/h)/(1+min(.55,3.5/h)))
            col=black(value+(1-m)*(145 if k>=4 else 40))
            m=sm(.05,.68,m)
            rim=sat(rim*1.6)*(1. if k>=4 else .91)
        a=m+edge*rim*(1-m)
        pigment=blend(paper(216),col,m/(a+1e-5))
        if dry>0:
            a*=sm(dry-.29,dry+.19,.56+.34*noise(u*10,v*9,k+6)+.22*noise(u*23,v*20,k+4))
        self.put(at,a*opacity,pigment)

def grid():
    q=(np.arange(N,dtype='f')+.5)/S
    return q[None,:],q[:,None]

class Path:
    """An inverse map from the picture to distance and signed offset on the brush."""
    def __init__(self,u,v,length,reach,seed):
        self.ids=np.nonzero((u>-.04)&(u<1.04)&(abs(v)<reach))
        self.u=u[self.ids]; self.v=v[self.ids]
        self.L=length;self.key=seed
        self.x=self.u*length
        self.a=fringe(self.x,seed)
        self.b=fringe(self.x,seed+11)
        self.c=fringe(self.x*.48,seed+21)
        self.pore=noise(self.x*.72,self.v*.94,seed)
        self.slip=n1(self.x*.022,seed+5)
    @classmethod
    def slash(cls,p0,p1,bow,reach,seed):
        x,y=grid()
        x=x-p0[0];y=y-p0[1]
        dx,dy=p1[0]-p0[0],p1[1]-p0[1]
        l=math.hypot(dx,dy);dx/=l;dy/=l
        u=(x*dx+y*dy)/l
        v=-x*dy+y*dx+bow*4*u*(1-u)
        return cls(u,v,l,reach,seed)
    @classmethod
    def ring(cls,cx,cy,rx,ry,start,stop,reach,seed):
        x,y=grid()
        x=(x-cx)/rx;y=(y-cy)/ry
        # Unwrap about the middle of the visible arc.
        mid=(start+stop)*.5
        theta=(np.arctan2(y,-x)-mid+PI)%(2*PI)-PI+mid
        u=(theta-start)/(stop-start)
        v=(sqrt(x*x+y*y)-1)*ry
        return cls(u,v,abs(stop-start)*math.hypot(rx,ry)*.707,reach,seed)
    def ink(self,im,width,opening,red,dry,opacity,tip=1.1,fall=0,kind='one'):
        u,x,k,a,b,c=self.u,self.x,self.key,self.a,self.b,self.c
        ground=kind=='ground'
        near=kind=='near'
        fine=kind in ('far','ground')
        hit=kind=='hit'
        swell=sat(sin(sat(u)*PI))
        # Two torn banks recede independently. The negative space really is empty.
        arch=swell**1.36*(1+.16*sin(12*u+1)+.08*self.slip)
        gap=opening*arch
        d=self.v-fall-(.6*a+1.19*c+1.54*self.slip)
        s=np.where(d<0,-1.,1.).astype('f')
        g=sat(gap*.55)
        lip=gap+g*(1.42*a+1.53*b*s+.68*self.pore+1.6*c+.87*self.slip*s)
        v=d-s*lip
        w=width*(1+.092*self.slip+.108*c)*(1-.14*dry)
        w=np.maximum(.9,w)
        q=v/w
        # Irregular anchoring of the hairs. Different scans cross at the heel and tip.
        U=u+.0018*b+.0007*self.pore
        Q=q+.025*a+.015*self.pore
        relief=noise(x*.118,v*.22,k+5)
        tooth=noise(x*.032,v*.92,k+7)
        if tip<1.:
            # Pull a rough comb out of the leading edge on the strike frame.
            cut=sm(tip+.018,tip-.018,U+.108*abs(q)+.042*tooth+.018*relief-.025)
        else:
            cut=sm(tip,tip-.068,U+.008*relief)
        cut*=sm(-.004,.017,U+.008*relief)
        if near:
            U=.976-U*.97
        main=tex(BRUSH[0],U,.51+.316*Q)
        rake=tex(BRUSH[1],U,.52+.28*Q)
        pool=tex(BRUSH[2],.986-U,.508-.227*Q)
        stain=tex(BRUSH[3],U,.49+.206*Q)
        # Break up the perimeter into long thin brush fibres and beads.
        body=sat(main*1.06+.07*rake)
        body=np.maximum(body,pool*(.89 if kind in ('two','near','hit') else .71))
        body=np.maximum(body,rake*sm(1.94,.66,abs(q))*1.03)
        core=sm(.57,.12,abs(Q)) * gate(-.003,.073,.91,1.01,u)
        body=np.maximum(body,core)
        # Warm, irregular paper backing, two broken contours and exposed fibre.
        off=(1 if fine else 1.9)+1.35*b+.85*relief
        under=tex(BRUSH[0],U,.51+.302*(Q-s*off/w))
        paperbrush=tex(BRUSH[1],.982-U,.52+.237*(Q-s*(1.8+.65*a)/w))
        outer=sat(np.maximum(under*1.22,paperbrush*1.04)+stain*.99)
        outer=np.maximum(outer,pool*.8)
        rim=outer*sat(.95+.22*relief+.19*self.pore+.15*a)
        # Broken tracks where the brush ran dry. Keep the seal line continuous.
        scratches=sm(.09,.39,abs(Q))*sm(.31,.87,tooth+.21*relief-.26*rake+.24*c)
        soaked=sm(.05,.87,body)*(1-.65*scratches)
        val=np.maximum(5,11+8*relief+4*self.pore+6*self.slip+39*(1-body)+stain*9+4*tooth)
        al=soaked+rim*(1-soaked)
        col=blend(paper(218+13*self.pore+10*relief),black(val),soaked/(al+1.e-6))
        exposed=sm(-.48,.68,abs(d)-lip+.25*self.pore)
        al*=exposed
        inner=sm((1.55 if fine else 3.2)+1.58*c+.84*relief,.18,abs(v))*g*exposed
        al=np.maximum(al,inner)
        col=blend(col,paper(223+12*self.pore),inner*sat(.82+.27*tooth+.13*s))
        # Red mineral pigment rides one bank and browns as it dries.
        if not ground:
            thin=(1.37 if kind=='one' else .79 if fine else 1.72)
            thread=abs(d+lip+.28*g+.37*a-.35*b)
            thick=thin*(.12+1.06*swell**.65)*(.97+.27*a+.21*relief+.24*c)
            vein=sm(thick+.52,thick-.37,thread)*gate(.038,.155,.86,.979,u)
            strength=sat(.91+.12*self.pore+.2*tooth)
            inkred=blend((49,30,23),(181+12*relief,54+5*relief,34),red)
            col=blend(col,inkred,vein*strength)
            al=np.maximum(al,vein*strength)
        # Erode from the dry hairs inward using texture locked to material coordinates.
        grit=(.36*tooth+.18*relief+.14*self.pore+.21*noise(x*.019,v*.3,k+1))
        resistance=.35+.22*body+.16*core+.19*rake+grit-.13*abs(2*u-1)
        if near:
            # An interrupted passage of dry brush at the centre, with the red left whole.
            dry=dry+(.48*hill(u,.48,.046)*sat(.94+.31*tooth))*(1-dry)*(1-vein)
        erode=sm(dry*1.18-.33,dry*1.18+.13,resistance+.09*rim*dry)
        im.put(self.ids,al*cut*erode*opacity*(1-.25*scratches),col)

    def hair(self,im,offset,w,start,end,dry,alpha,index=1,reverse=False,white=False,tip=1.1):
        u=(self.u-start)/(end-start)
        d=self.v-offset-.8*self.a-.45*self.b
        q=d/np.maximum(.42,w)
        p=1-u if reverse else u
        m=tex(BRUSH[index],p,.5+q*.31)
        rim=tex(BRUSH[1],p,.5+(d-.9)/(w+1.35)*.23)
        fray=noise(self.x*.042,d*.68,self.key+index)
        a=sm(.028,.88,m)
        r=rim*.87
        al=a+r*(1-a)
        col=blend(paper(221),black(20+12*fray+26*(1-m)),a/(al+1e-6))
        al*=sm(tip,tip-.06,self.u)*sm(dry*1.24-.3,dry*1.24+.15,.24+.3*m+.36*fray+.19*self.pore)
        im.put(self.ids,al*alpha,paper(217+12*fray) if white else col)

# Physical brush paths and pressure knots, from the point of contact to lift-off.
SWINGS={
 'cut-one': ((36,94),(478,364),42,64,[7,13,15,16,19,16,11,7,1.1]),
 'cut-two': ((80,36),(434,456),54,98,[3,11,21,21,25,30,25,21,5]),
 'cut-hit': ((107,89),(399,411),8,113,[1,5,14,25,41,35,13,6,1])
}
def contact(spec,u):
    p,q,b=spec[:3]
    dx=q[0]-p[0]; dy=q[1]-p[1]
    l=math.hypot(dx,dy)
    return p[0]+dx*u+dy/l*4*b*u*(1-u), p[1]+dy*u-dx/l*4*b*u*(1-u)

def tails(im,t,style):
    """Stray long bristles, ink thrown off the arc and pale dry counterstrokes."""
    curves={
      'cut-one': [
         ((44,86),(296,176),18,1.2),((115,145),(441,339),25,1.3),
         ((59,109),(185,167),4,2.1),((248,141),(432,293),14,2.1)],
      'cut-two': [
         ((43,54),(296,284),32,2.6),((164,70),(417,357),35,3.4),
         ((94,33),(251,117),14,2.9),((240,264),(421,468),24,2.4),
         ((263,162),(447,420),32,4.4),((137,114),(247,230),18,4.5)],
      'cut-hit': [
         ((185,208),(291,372),11,5.6),((161,121),(273,189),5,4.3),
         ((241,174),(386,358),16,3.6)],
      'sweep': [
         ((65,151),(351,131),26,2.3),((50,197),(285,122),31,1.9),
         ((250,131),(455,201),26,1.8),((76,259),(438,304),-56,3.3),
         ((44,271),(352,343),-35,4.8),((154,343),(464,245),-44,2.6),
         ((38,225),(237,264),-20,1.4),((301,268),(477,219),-23,3.9)]}
    R=rand(508).uniform
    for i,(start,end,bow,width) in enumerate(curves[style]):
        k=i if style!='sweep' else i+5
        lag=.088 if ((end[0]>360 and start[0]>200) or (style=='sweep' and i>4)) else 0
        a=sm(-.091,.052,t-lag)*sm(.85,.49,t)
        h=R(2,13)*sm(.15,.93,t)
        wobble=R(1,6)*sm(.0,.45,t)
        p0=(start[0],start[1]+h)
        p1=(end[0],end[1]+h)
        strand(im,p0,p1,bow+wobble,width,623+k,a,sm(.36,.86,t),1 if i%2 else 0,i%3==0)

def spray(im,spec,t,two,hit,front):
    # Each particle owns one point on the sword path, launch time and momentum.
    rng=rand(3454+two+10*hit+front*100)
    R=rng.uniform
    for j in range(46 if hit else 55 if two else 31):
        lead=hit and j<21
        heavy=two and j<10
        u=R(.33,.68) if hit else R(.68,.938) if heavy else R(.08,.91)
        x,y=contact(spec,u)
        side=1 if R()<(.56 if hit else .34) else -1
        if heavy: side=1 if j in (2,4,6,7,9) else -1
        delay=R(-.17,.065)+(u-.25)*.092
        f=max(0.,t-delay)
        dx,dy=(.66,.75) if two or hit else (.84,.54)
        if hit:
            velocity=R(147,318)*(1 if side==-1 else .85)
            drag=(1-math.exp(-2*f))*.50
            along=R(-70,98)*drag
            perp=side*(R(10,32)+velocity*drag)
            up=R(-218,-55) if side==-1 else R(-125,18)
            gravity=R(248,402)
            gravity*=f*f
            x+=dx*along-dy*perp
            y+=dy*along+dx*perp+gravity+up*f
            size=R(17,59)*(1.18 if j in (2,13) else 1.) if lead else R(1.3,6)
            shape=int(R(4,8)) if lead else -1
            angle=R(-1.1,1.35)+R(-2.6,2.6)*f
            w=size; h=size*R(.42,.96)
            value=R(8,49)
        else:
            vel=R(41,138) if heavy else R(12,86)
            outward=side*(R(7,24)+(1-math.exp(-2.8*f))*vel*.49)
            along=R(18,149 if heavy else 97)*f
            g=R(85,246) if heavy else R(18,128)
            x+=dx*along-dy*outward
            y+=dy*along+dx*outward+g*f*f-f*R(12,52)
            size=R(14,34) if heavy else 1.3+R()**3*6
            shape=int(R(0,4)) if heavy or j%6==2 else -1
            w=size
            h=size*(R(1.09,2.4) if shape>=0 else R(.65,1.1))
            angle=R(-1.3,-.15)*math.exp(-2*f)
            value=R(8,26)
        age=f/R(.72,1.15)
        opacity=sm(-.07,.04,t-delay)*sm(1.12,.59,age)*sm(1.01,.79,t)
        opacity*=sm(.8,.62,u) if not t and not hit else 1
        scale=1-.51*sm(.44,1.12,age)
        im.mark(shape,x,y,w*scale,h*scale,angle,opacity,value,.84,sm(.42,1.03,age))

def slash(name):
    count=SHOW[name][0]
    spec=SWINGS[name]
    hit=name=='cut-hit';two=name=='cut-two'
    path=Path.slash(*spec[:4],775 if hit else 105 if two else 83)
    u=path.u
    w=interp(u,spec[4])
    bell=sin(PI*sat(u))
    for f in range(count):
        t=f/(count-1)
        im=Paint()
        speed=sm(0,.12,t)
        tip=1.077 if f else (1.05 if hit else .76 if two else .72)
        motion=t-(u-.43)*(.103 if two else .08 if hit else .089)
        crack=gate(.018,.348 if not hit else .173,.42 if not hit else .227,.735 if not hit else .64,motion)
        opening=crack*(12.3 if two else 8.1 if not hit else 16.5)
        dry=sm(.36 if hit else .414,1.07,t)
        red=sm(.81 if not hit else .6,.26,t)
        fall=sm(.49,1.1,t)*(21 if two else 10 if not hit else 31)*(u+.17)
        op=sm(.997,.68,t)
        tails(im,t,name)
        spray(im,spec,t,two,hit,False)
        if two:
            path.hair(im,-(w*1.06+14*bell+16*u+opening*bell)+fall,3+7*bell,.027,.90,dry,op*.97,1,False,False,tip)
            path.hair(im,w*.96+17*bell+opening*bell+fall,1.4+10*bell,.104,1.,dry,op*.9,1,True,False,tip)
            path.hair(im,-(w+32*bell+6)+fall,1.3+1.95*bell,.16,.65,dry,op*.82,0,False,True,tip)
        elif not hit:
            path.hair(im,-w*.84-6*bell-opening*bell+fall,1.4+4.3*bell,.04,.838,dry,op*.86,1,False,False,tip)
            path.hair(im,w*1.12+7*(1-u)+opening*bell+fall,1.2+3*bell,.126,.976,dry,op*.88,1,True,False,tip)
        else:
            path.hair(im,-w*.82-14*bell-opening*bell+fall,12*bell+1,.093,.773,dry,op*.94,2,True,False,tip)
            path.hair(im,w*.88+8*bell+opening*bell+fall,9*bell+1,.16,.941,dry,op*.97,1,False,False,tip)
        path.ink(im,w*(.94+.06*speed),opening,red,dry,op,tip,fall,name[4:])
        spray(im,spec,t,two,hit,True)
        yield im.finish() if f+1<count else Image.new('RGBA',(512,512))

def lift(im,t,ground):
    # A bank of ink wash below the blade. Wind gets ahead of the settling grit.
    R=rand(745 if ground else 879).uniform
    for i in range(142):
        dust=i<22
        u=R(.04,.99)
        delay=u*.106+R(-.12,.033)
        f=max(0,t-delay)
        age=f/R(.54,1.20)
        out=(1-math.exp(-3.1*f))*R(22,73)
        size=(R(57,114) if ground else R(72,142))*(1+.35*f) if dust else 1.1+R()**3*6.2
        if ground:
            th=PI*(u*1.265-.128)
            rad=R(158,188)+out*.8
            x=256-math.cos(th)*rad
            y=256-math.sin(th)*rad
            angle=th-2.35+R(-.41,.47)
            flip=1
        else:
            th=PI*u
            x=255-math.cos(th)*(R(152,212)+out*.55)+R(-23,23)*f
            y=282+math.sin(th)*R(56,96)-out*R(.79,1.91)+f*f*(41 if dust else R(89,142))
            flip=1 if x>240 else -1
            angle=R(-.31,.31)
        strength=sm(-.112,.13,t-delay)*sm(1.16,.37,age)*sm(1.01,.69,t)
        im.mark(int(R(8,12)) if dust else -1,x,y,size,size*R(.49,1.05),angle,strength*(.74 if dust else .82),R(21,91),.74,sm(.37,1.15,age),flip)

def downpour(im,t):
    R=rand(2391).uniform
    for i in range(133):
        x=R(53,458)
        arc=math.sqrt(1-((x-255)/215)**2)
        y=220+arc*(78+R(-9,28))
        d=t-R(.384,.636)+.092*(1-x/512)
        f=max(0,d)
        slide=R(-5,14)
        gravity=R(287,874)
        y+=gravity*f*f
        x+=slide*f
        big=i<45
        size=R(6,26) if big else R(1,5.3)
        stretch=R(21,71) if big else R(2,16)
        s=sm(-.013,.123,d)*sm(.997,.79,t)
        h=size+stretch*sm(0,.29,f)
        im.mark(int(R(0,4)) if big else -1,x,y,size*(1-.43*f),h,-slide*.003,s,14,1.,sm(.71,1.05,t))

def whirl(ground):
    count=SHOW['cut-three-ground' if ground else 'cut-three'][0]
    if ground:
        p=Path.ring(256,256,171,171,.142*PI,-1.176*PI,69,545)
        w=interp(p.u,[1,4,6,9,7,6,9,7,4,1])
    else:
        p=Path.ring(255,220,212,78,-.105*PI,1.145*PI,76,122)
        far=Path.ring(255,220,208,77,.026*PI,-1.014*PI,36,465)
        fu=far.u
        wf=interp(fu,[.7,2.,4.2,6,6.1,4.8,4.5,3,1.1])
        w=interp(p.u,[.34,2.4,6,21,29,17,25,23,9,2,1])
    u=p.u
    bell=sat(sin((u-.072)*PI*1.22))
    for f in range(count):
        im=Paint()
        t=f/(count-1)
        lift(im,t,ground)
        tip=(.823 if ground else .692) if not f else 1.08
        if ground:
            dry=sm(.27,1.02,t)
            op=sm(1,.56,t)
            # Multiple scores in the pavers, some crossing and splitting.
            p.hair(im,13+bell*5+3*p.slip,5+bell*2,.06,.86,dry,op*.95,1,True,False,tip)
            p.hair(im,-6-9*bell+2*p.slip,1.1+2*bell,.25,.987,dry,op*.93,0,False,False,tip)
            p.hair(im,-11-10*bell,2+bell*4,.063,.58,dry,op*.94,1,False,True,tip)
            p.ink(im,w*(.87+.16*p.slip),1.56*gate(.046,.24,.27,.6,t),0,dry,op,tip,0,'ground')
            # Short faults branch tangentially away from the sword's score.
            R=rand(4590).uniform
            for k in range(32):
                theta=PI*R(-.123,1.140)
                r=R(163,178)
                x=256-r*math.cos(theta); y=256-r*math.sin(theta)
                skew=theta-R(.48,1.42)
                span=R(12,54)*(.77+.23*sm(.01,.17,t))
                end=(x-span*math.cos(skew),y-span*math.sin(skew))
                strand(im,(x,y),end,R(-4,3),R(.77,2.6),211+k,op*sm(tip,tip-.09,theta/PI),dry,2 if k%3 else 1)
        else:
            crack=gate(.032,.28,.49,.721,t-(u-.46)*.105)
            dry=sm(.456,.950,t)
            red=sm(.771,.29,t)
            op=sm(.957,.64,t)
            fall=sm(.55,1.1,t)*(18+10*p.slip+5*p.c)*bell
            far.hair(im,5+5.8*sin(fu*PI),2.1+2.5*sin(fu*PI),.038,.81,dry,op*.87,1,False)
            far.ink(im,wf,2.42*gate(.025,.295,.49,.7,t),red,sm(.411,.936,t),op*.95,1.08,0,'far')
            tails(im,t,'sweep')
            downpour(im,t)
            # Side curls travel with the leading edge, then tear into the rain.
            R=rand(8331).uniform
            for i in range(49):
                side=1 if i%4 else -1
                size=R(4,22)
                speed=R(28,109)
                dt=max(t-.09,0.)
                x=255+side*(R(112,193)+speed*dt)
                y=R(188,261)+R(-115,46)*dt+164*dt**2
                ang=side*R(-2.29,-1.77)*math.exp(-.62*t)
                im.mark(i%4,x,y,size,size*R(1.31,2.7),ang,sm(-.14,.12,t-.05)*sm(.86,.51,t),
                        17,.98,sm(.45,.91,t))
            p.hair(im,-w-(10+crack*10)*bell+fall,1+6*bell,.099,.77,dry,op*.9,1,False,False,tip)
            p.hair(im,w+(12+crack*11)*bell+fall,.5+7*bell,.19,.975,dry,op*.9,1,True,False,tip)
            # Let the paper show through at the hero's shins.
            open_air=1-.12*hill(u,.478,.037)
            p.ink(im,w,10*crack,red,dry,op*open_air,tip,fall,'near')
            R=rand(4481).uniform
            for i in range(81):
                th=PI*R(.07,.939)
                r=R(198,223)+R(4,51)*math.sin(t*2)
                x=255-math.cos(th)*r
                y=220+math.sin(th)*(R(60,113)+t*R(-38,56))+94*t*t
                s=1.25+R()**2*5.2
                im.mark(-1,x,y,s,s*R(.76,1.32),th,op*sm(tip,tip-.14,th/PI),17,.87,dry)
        yield im.finish()

def strand(im,start,end,bow,width,seed,opacity,dry=0,brush=0,reverse=False,pulse=None):
    """Local curved strip for an unravelling thread or floating remnant."""
    if opacity<.005:return
    x0,y0=start; x1,y1=end
    dx=x1-x0; dy=y1-y0
    L=math.hypot(dx,dy)
    if L<1:return
    dx/=L; dy/=L
    pad=abs(bow)+2*width+4
    l=max(0,int((min(x0,x1)-pad)*S))
    r=min(N,int((max(x0,x1)+pad)*S)+1)
    t=max(0,int((min(y0,y1)-pad)*S))
    b=min(N,int((max(y0,y1)+pad)*S)+1)
    if r<=l or b<=t:return
    X=(np.arange(l,r,dtype='f')[None,:]+.5)/S-x0
    Y=(np.arange(t,b,dtype='f')[:,None]+.5)/S-y0
    u=(X*dx+Y*dy)/L
    v=Y*dx-X*dy+4*bow*u*(1-u)
    j,i=np.nonzero((u>0)&(u<1)&(abs(v)<width*2+3))
    u=u[j,i];v=v[j,i];at=(t+j,l+i)
    s=u*L
    wav=fringe(s,seed)
    v+=wav*.64
    w=width*(.24+.83*sat(sin(PI*u))**.67+.12*wav)
    if pulse is not None:
        ripple=sin(2*PI*(u-pulse))*.27+.68
        w*=ripple
        opacity=opacity*(.62+.4*ripple)
    p=1-u if reverse else u
    m=tex(BRUSH[brush],p,.5+.29*v/w)
    a=sm(.04,.76,m)
    rr=tex(BRUSH[0],p,.5+.29*(v-.55)/(w+.91))
    tooth=noise(s*.095,v*.58,seed)
    rim=sat(rr*1.4)*sat(.82+.28*tooth+.19*wav)
    full=a+rim*(1-a)
    erode=sm(dry*1.4-.38,dry*1.4+.1,.22+.35*m+.29*tooth+.27*wav)
    col=blend(paper(219+10*tooth),black(17+12*tooth+23*(1-m)),a/(full+1e-5))
    im.put(at,opacity*full*erode,col)

def hold():
    # Every path takes an integral number of periods. Hide the return at zero mass.
    for frame in range(12):
        im=Paint()
        t=frame/12
        R=rand(467).uniform
        breath=math.sin(2*PI*t)
        # The thread persists for the full breath. Pressure rolls along its length.
        for j,(x,y,bow,width) in enumerate([
                (47,350,27,1.4),(112,399,62,2.8),(150,397,38,1.04),
                (195,421,26,2.12),(338,397,98,2.1),(427,381,111,1.16),
                (377,411,76,1.8),(150,308,40,1.34)]):
            end=(R(102,136),R(84,134))
            phase=t+j*.157
            strand(im,(x,y),end,bow+1.42*math.sin(PI*2*phase),width,224+j,.87,0,j%3,True,phase)
        for j in range(4):
            strand(im,(110+8*j,85+j*4),(155+j*10+1.6*breath,149+j*12),-6+j*3+breath,1.3+j*.41,765+j,.83+.05*breath,0,j%3,True,t+j*.1)
        for i in range(97):
            phase=(t+R())%1
            a=gate(0,.277,.67,1.,phase)
            sx=R(42,438);sy=R(336,424)
            if i%4==1:
                sx=R(44,175);sy=R(149,319)
            right=sx>238
            u=phase**1.32*R(.22,.56)
            x=mix(sx,R(102,135),u)-sin(PI*u)*R(14,62)
            y=mix(sy,R(69,136),u**(1.58 if right else 1.0))
            flake=i<31
            size=(R(15,37) if flake else R(1.73,5.6))*(1-.42*u)
            im.mark(int(R(4,8)) if flake else -1,x,y,size,size*R(.49,.94),R(-.94,1.13)+u*R(-2,2),a,R(8,43),.98)
        yield im.finish()

def after():
    for frame in range(14):
        im=Paint()
        t=frame/13
        R=rand(254).uniform
        for j in range(98):
            # Suspended strips settle in eddies outside the hero's shoulders.
            sx=R(49,466);sy=R(87,361)
            if 187<sx<310 and sy>158:sy=106+sy*.18
            dx=R(-23,31)
            phase=R(-2,4)
            x=sx+t*dx+10*(math.sin(phase+t*3)-math.sin(phase))
            y=sy+R(47,119)*t*(.78+.22*t)
            age=t/R(.8,1.24)
            dry=sm(.14,1.11,age)
            a=sm(1.13,.59,age)*sm(1,.77,t)
            size=R(14,57)
            tilt=R(-1.14,1.25)+.51*math.sin(phase+t*3)
            if j<33:
                vx=math.sin(tilt)*size/2;vy=math.cos(tilt)*size/2
                strand(im,(x-vx,y-vy),(x+vx,y+vy),R(-6,5),R(1.2,4.2),500+j,a,dry,[1,0,2][j%3],j%2)
            else:
                s=R(2.3,7.3)
                im.mark(j%4 if j%3 else -1,x,y,s,s*R(1,2.62),tilt*.47,a,19,.8,dry)
        yield im.finish()

def generate(name):
    if name in SWINGS:return slash(name)
    if name=='cut-hold':return hold()
    if name=='cut-after':return after()
    return whirl(name.endswith('ground'))

def extend(a):
    """Colour bleed in straight-alpha space, isolated per cell.
    Propagate the nearest edge at full resolution, fill deep voids from a pyramid.
    """
    A=np.array(a)
    src=A[:,:,3]>0
    if not src.any():return Image.new('RGBA',a.size)
    def grow(rgb,valid):
        h=len(valid)
        if h==1 or valid.all():return rgb
        # For each transparent sample use adjacent painted texels first.
        for dy,dx in ((0,1),(0,-1),(1,0),(-1,0),(1,1),(-1,-1),(-1,1),(1,-1)):
            s=np.s_[max(0,dy):h+min(0,dy),max(0,dx):h+min(0,dx)]
            d=np.s_[max(0,-dy):h-max(0,dy),max(0,-dx):h-max(0,dx)]
            np.copyto(rgb[d],rgb[s],where=(valid[s]&~valid[d])[...,None])
        valid=np.asarray(Image.fromarray(valid.astype('uint8')).filter(ImageFilter.MaxFilter(3)))!=0
        if valid.all():return rgb
        coarse=np.zeros((h//2,h//2,3),np.uint8)
        exists=np.zeros((h//2,h//2),bool)
        for i,j in ((0,0),(1,0),(0,1),(1,1)):
            v=valid[i::2,j::2];exists|=v
            np.copyto(coarse,rgb[i::2,j::2],where=v[...,None])
        rest=grow(coarse,exists)
        np.copyto(rgb,rest.repeat(2,0).repeat(2,1),where=~valid[...,None])
        return rgb
    A[:,:,:3]=grow(A[:,:,:3],src)
    return Image.fromarray(A)

def build(name):
    then=time.time()
    n=SHOW[name][0]
    sheet=Image.new('RGBA',(2048,512*((n+3)//4)))
    for f,img in enumerate(generate(name)):
        sheet.paste(extend(img),(512*(f%4),512*(f//4)))
    assert f+1==n
    sheet.save(OUT/(name+'.png'),compress_level=6)
    print('Painted',name,round(time.time()-then,2),'seconds',flush=True)

def manifest():
    return {n:dict(file=n+'.png',columns=4,rows=(count+3)//4,frames=count,width=512,height=512,
              seconds=sec,loop=n=='cut-hold',anchor=list(pivot),size=size,
              faces='ground' if n.endswith('ground') else 'camera',blend='normal')
           for n,(count,sec,pivot,size,_) in SHOW.items()}

def load(name):
    plate=Image.open(OUT/(name+'.png')).convert('RGBA')
    return [plate.crop((512*(i%4),512*(i//4),512*(i%4+1),512*(i//4+1))) for i in range(SHOW[name][0])]

# Review against the same paving, in sun and deep shadow.
@lru_cache(None)
def stone(dark=False):
    src=Image.open('refs/3.jpg').convert('L').crop((14,620,467,1062)).resize((512,512),Image.Resampling.LANCZOS)
    a=np.array(src,dtype='f')
    v=(a-a.mean())*(.70 if dark else .76)
    v+=rand(118).normal(0,2.05,a.shape)
    v-=(((np.arange(512,dtype='f')-256)/256)**2)[None,:]*8
    base=np.array((52,50,48) if dark else (203,197,185))
    return Image.fromarray(np.clip(v[...,None]+base,4,251).astype('uint8'))
def composite(img,bg,x=0,y=0):
    b=bg.copy()
    b.paste(img,(x,y),img.getchannel('A'))
    return b

def in_game(n,a,ref):
    # Simulated billboards. For the decal flatten towards the viewer's horizon.
    view=Image.open('refs/'+ref+'.jpg').resize((960,540),Image.Resampling.LANCZOS)
    x,feet,h=(483,446,194) if ref!='3' else (482,412,145)
    if ref=='ink-a':x,feet,h=340,525,202
    _,_,anchor,size,_=SHOW[n]
    if n=='cut-hit':
        x,feet,h=(475,216,216) if ref=='3' else (255,308,221)
    wide=int(size*h/1.78)
    high=int(wide*.34) if n.endswith('ground') else wide
    a=a.resize((wide,high),Image.Resampling.LANCZOS)
    return composite(a,view,round(x-anchor[0]*wide),round(feet-anchor[1]*high))

def study(run):
    run=WORK/run
    run.mkdir(exist_ok=True)
    scenes=Image.new('RGB',(2*576,len(SHOW)*324))
    boards=[Image.new('RGB',(5*240,len(SHOW)*240)) for _ in range(2)]
    for row,n in enumerate(SHOW):
        frames=load(n)
        nframes=SHOW[n][0]
        choices=[*SHOW[n][-1],nframes-2]
        for i,idx in enumerate(choices):
            for d in range(2):
                bg=stone(d)
                boards[d].paste(composite(frames[idx],bg).resize((240,240),Image.Resampling.LANCZOS),(i*240,row*240))
        refs=('3','4') if n=='cut-hit' else ('3','5') if n in ('cut-three-ground','cut-three') else ('2','5')
        for i,ref in enumerate(refs):
            v=in_game(n,frames[choices[1+i]],ref)
            scenes.paste(v.resize((576,324),Image.Resampling.LANCZOS),(i*576,row*324))
        # Playback strip in reading order, second row is absolute difference from previous.
        strip=Image.new('RGB',(204*6,204*2*((nframes+5)//6)),'#191918')
        mass=[];delta=[]
        prev=np.array(composite(frames[-1],stone(0)),dtype='f')
        for i,f in enumerate(frames):
            im=composite(f,stone(0))
            a=np.array(im,dtype='f')
            diff=np.abs(a-prev)
            mass.append(round(np.asarray(f)[:,:,3].sum()/255))
            delta.append(round(float(diff.mean())*10,1))
            prev=a
            pos=(204*(i%6),408*(i//6))
            strip.paste(im.resize((204,204),Image.Resampling.LANCZOS),pos)
            change=Image.fromarray(np.minimum(255,diff*1.68).astype('uint8'))
            strip.paste(change.resize((204,204),Image.Resampling.LANCZOS),(pos[0],pos[1]+204))
        strip.save(run/(n+'.jpg'),quality=93)
        print(n,'\n  ink ',mass,'\n  diff',delta,flush=True)
    scenes.save(run/'game.jpg',quality=95)
    for i,side in enumerate(('light','dark')):boards[i].save(run/(side+'.jpg'),quality=94)

# Presentation. Use the same plates in the proof, the browser and the film.
import io, base64

INK=(34,31,27)
PAPER=(233,228,217)
FAINT=(90,84,76)
RED=(149,51,35)
RULE=(167,158,143)
RES=Image.Resampling.LANCZOS

@lru_cache(None)
def face(size,style='roman'):
    file,index={'roman':('Supplemental/Baskerville.ttc',0),'ital':('Supplemental/Baskerville.ttc',2),
                'sans':('HelveticaNeue.ttc',0),'mono':('Menlo.ttc',0),'bold':('HelveticaNeue.ttc',1)}[style]
    try:
        return ImageFont.truetype('/System/Library/Fonts/'+file,size,index=index)
    except OSError:
        for font in ('DejaVuSerif.ttf' if style in ('roman','ital') else 'DejaVuSans.ttf','Arial.ttf'):
            try:return ImageFont.truetype(font,size)
            except OSError:pass
        return ImageFont.load_default(size=size)

def label(im,x,y,txt,sz,style='roman',color=INK,anchor='lm'):
    ImageDraw.Draw(im).text((x,y),txt,font=face(sz,style),fill=color,anchor=anchor)
def rule(im,y,x=36,end=None):
    ImageDraw.Draw(im).line((x,y,end or im.width-x,y),RULE)
def stock(w,h):
    grain=rand(258).normal(0,2.32,(h,w)).astype('f')
    return Image.fromarray(np.clip(grain[:,:,None]+np.array(PAPER,dtype='f'),0,255).astype('uint8'))
def trace(im,x,y,w,h):
    m=Image.fromarray((BRUSH[0]*235).astype('uint8')).resize((w,h),RES)
    im.paste(RED,(x,y,x+w,y+h),m)
def desc(n):
    frames,duration,*_=SHOW[n]
    return f'{duration:.1f} s   /   {frames} frames'

def contact_sheet(all_frames):
    size=392
    sep=6
    w=2*48+4*size+3*sep
    height=176+len(SHOW)*(size+76)+48
    im=stock(w,height)
    label(im,48,52,'LIGHTER THAN THE DEAD',19,'bold',RED)
    label(im,45,111,'The hidden great sword',68)
    label(im,w-48,102,'Strong attack',37,'ital',INK,'rm')
    label(im,w-48,143,'07 EFFECTS     /     100 FRAMES     /     512 × 512',18,'mono',FAINT,'rm')
    trace(im,48,150,234,10)
    for i,(n,info) in enumerate(SHOW.items()):
        y=184+i*(size+76)
        rule(im,y,48)
        label(im,48,y+37,f'{i+1:02d}',21,'mono',RED)
        label(im,98,y+34,n,39)
        label(im,w-48,y+37,desc(n),21,'mono',FAINT,'rm')
        for j,k in enumerate(info[-1]):
            x=48+j*(size+sep)
            dark=j in (1,2) if i%2==0 else j in (0,2)
            cell=composite(all_frames[n][k],stone(dark)).resize((size,size),RES)
            label(cell,14,22,f'{k+1:02d}',16,'mono',PAPER if dark else INK)
            im.paste(cell,(x,y+66))
    im.save(OUT/'sheet.jpg',quality=96,subsampling=0)

def data_url(image):
    data=io.BytesIO()
    image.save(data,'JPEG',quality=92)
    return 'data:image/jpeg;base64,'+base64.b64encode(data.getvalue()).decode()

def foreground(scene):
    """Restore the character over the ground plane in the still-image preview."""
    factor=scene.width/1216
    box=tuple(round(v*factor) for v in (581,382,639,487))
    hero=scene.crop(box)
    value=np.asarray(hero.convert('L'),dtype='f')
    hero.putalpha(Image.fromarray((sat((132-value)/58)*255).astype('uint8')))
    return hero,box[:2]

def webpage():
    template=(BASE/'art/viewer.html.in').read_text()
    backdrops=[data_url(stone(i)) for i in range(2)]
    scene=Image.open('refs/3.jpg').resize((1280,720),RES)
    page=template.replace('/*MANIFEST*/',json.dumps(manifest())).replace('/*GROUNDS*/',json.dumps(backdrops))
    page=page.replace('/*SCENE*/',json.dumps(data_url(scene)))
    hero,xy=foreground(scene)
    buf=io.BytesIO()
    hero.save(buf,'PNG')
    overlay=['data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode(),*xy]
    page=page.replace('/*HERO*/',json.dumps(overlay))
    (OUT/'preview.html').write_text(page,encoding='utf-8')

def frame_at(n,t,rate=1.0):
    count,sec=SHOW[n][:2]
    return int(t*rate*count/sec+1e-7)%count

def movie(all_frames):
    W,H=1280,832
    fps=30
    process=subprocess.Popen(['ffmpeg','-nostdin','-y','-hide_banner','-loglevel','error',
        '-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-',
        '-an','-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p',
        '-movflags','+faststart',str(OUT/'preview.mp4')],stdin=subprocess.PIPE)
    page=stock(W,H)
    label(page,32,36,'Lighter Than the Dead',36)
    label(page,1248,38,'HIDDEN GREAT SWORD     /     STRONG ATTACK',15,'mono',FAINT,'rm')
    trace(page,32,61,157,9)
    def send(im):
        process.stdin.write(im.tobytes())
    def caption(im,n,y,left=32):
        idx=list(SHOW).index(n)
        label(im,left,y,f'{idx+1:02d}',16,'mono',RED)
        label(im,left+36,y-2,n,31)
        label(im,540,y,desc(n),15,'mono',FAINT,'rm')
        label(im,628,y,'1×',23,'ital',RED,'rm')
        label(im,1248,y,'¼×',23,'ital',RED,'rm')
    @lru_cache(maxsize=140)
    def pair(n,k,sz):
        image=Image.new('RGB',(sz*2,sz))
        for dark in (0,1):
            image.paste(composite(all_frames[n][k],stone(dark)).resize((sz,sz),RES),(dark*sz,0))
        return image
    # Hold opens at full size. The comparison spreads use independent clocks.
    hold=page.copy()
    rule(hold,86,32)
    label(hold,32,130,'01',16,'mono',RED)
    label(hold,68,127,'cut-hold',36)
    label(hold,1248,130,'1.0 s    /    12 frames    /    loop    /    1×',16,'mono',FAINT,'rm')
    for j in range(60):
        image=hold.copy()
        image.paste(pair('cut-hold',frame_at('cut-hold',j/fps),608),(32,164))
        send(image)
    # Compare the two slashes, then both views of the river, then its consequences.
    for names,span in [(('cut-one','cut-two'),4.),(('cut-three','cut-three-ground'),6.),
                       (('cut-hit','cut-after'),3.6)]:
        mat=page.copy()
        for i,n in enumerate(names):
            y=84+i*366
            rule(mat,y,32)
            caption(mat,n,y+29)
        for j in range(round(span*fps)):
            image=mat.copy()
            for i,n in enumerate(names):
                for side,rate in enumerate((1.,.25)):
                    k=frame_at(n,j/fps,rate)
                    image.paste(pair(n,k,298),(32+side*620,138+i*366))
            send(image)
        pair.cache_clear()
    # Composite over a still, with ground occlusion underneath the character.
    mat=page.copy()
    rule(mat,83,32)
    label(mat,32,106,'Three cuts',28)
    label(mat,1248,106,'GAME STILL     /     1×',15,'mono',FAINT,'rm')
    scene=Image.open('refs/3.jpg').resize((1216,684),RES)
    hero,xy=foreground(scene)
    plan=[('cut-hold',0),('cut-one',.87),('cut-two',1.69),('cut-three-ground',2.58),
          ('cut-three',2.58),('cut-hit',2.76),('cut-after',3.99)]
    @lru_cache(None)
    def billboard(n,k):
        scale=1216/960
        w=round(SHOW[n][3]*(156 if n=='cut-hit' else 145)*scale/1.78)
        h=round(.34*w) if n.endswith('ground') else w
        a=all_frames[n][k].resize((w,h),RES)
        x,y=(476,208) if n=='cut-hit' else (482,412)
        anchor=SHOW[n][2]
        pos=(round(x*scale-anchor[0]*w),round(y*scale-anchor[1]*h))
        return a,pos
    for j in range(174):
        image=mat.copy()
        view=scene.copy()
        for n,start in plan:
            t=j/fps-start
            if not 0<=t<SHOW[n][1]:continue
            a,pos=billboard(n,frame_at(n,t))
            view.paste(a,pos,a.getchannel('A'))
            if n.endswith('ground'):
                # The floor sprite passes behind the original hero silhouette.
                view.paste(hero,xy,hero.getchannel('A'))
        image.paste(view,(32,130))
        send(image)
    process.stdin.close()
    if process.wait()!=0:raise RuntimeError('Video encoding failed')

def verify(plates):
    """Test the exported PNGs, including invisible colour and unused cells."""
    meta=json.loads((OUT/'effects.json').read_text())
    assert meta==manifest()
    assert sum(d['frames'] for d in meta.values())==100
    for n,frames in plates.items():
        entry=meta[n]
        with Image.open(OUT/entry['file']) as sheet:
            assert sheet.mode=='RGBA' and sheet.size==(2048,entry['rows']*512)
            for j in range(len(frames),entry['rows']*4):
                left,top=512*(j%4),512*(j//4)
                assert not sheet.crop((left,top,left+512,top+512)).getchannel('A').getbbox()
        activity=[]
        for im in frames:
            data=np.array(im)
            a=data[:,:,3]
            activity.append(float(a.mean()))
            assert max(a[:6].max(),a[-6:].max(),a[:,:6].max(),a[:,-6:].max())==0
            if a.max():
                assert (data[:,:,:3].max(axis=2)>0).all(),n
        assert activity[0]>0 and activity[1]>0
        if not entry['loop']:assert activity[-1]==0
        else:
            pixels=np.stack([np.asarray(composite(f,stone(False)),dtype='f') for f in frames])
            delta=abs(pixels-np.roll(pixels,1,axis=0)).mean(axis=(1,2,3))
            assert delta[0]<1.15*max(delta[1:])
            print('Hold seam / mean frame change',round(float(delta[0]/delta.mean()),3))
    print('Verified durations, grids, alpha margins, colour extension and endpoints.')

NOTES="""# Hidden great sword

I set the scale against a 1.78 m hero. Anchors run from the top left and sit at his feet, except for cut-hit, which sits on the point of contact. The open side of the ground ring faces the player.

The long dry hairs and the last rain lose contrast fastest on dark stone. The near sweep still crosses the shins. I checked the placement over stills, so a lower camera or a crouched pose may need a pivot adjustment.

Rebuild from the parent directory with `python3 make.py`. Add `--study` for light, dark, scene and frame-difference proofs under `work/review/`.
"""

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--study',action='store_true',help='Export scene and difference studies to work/review')
    parser.add_argument('--proof',action='store_true',help='Skip encoding the video')
    parser.add_argument('--present',action='store_true',help='Reuse the existing PNGs')
    args=parser.parse_args()
    if not args.present:
        with ProcessPoolExecutor(max_workers=3) as pool:
            list(pool.map(build,SHOW))
    (OUT/'effects.json').write_text(json.dumps(manifest(),indent=2)+'\n')
    plates={name:load(name) for name in SHOW}
    verify(plates)
    contact_sheet(plates)
    webpage()
    (OUT/'notes.md').write_text(NOTES,encoding='utf-8')
    if args.study:study('review')
    if not args.proof:movie(plates)
    print('Finished',OUT.resolve())

if __name__=='__main__':
    main()
