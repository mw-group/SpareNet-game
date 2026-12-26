"""Ink wash, chipped dry edges and shaped brush marks. Coordinates are local to the cuts in the atlas."""
import numpy as np
from math import pi
from numpy import sin,cos,exp,abs,minimum,maximum,sqrt,arctan2
def sat(x):return np.clip(x,0,1)
def mix(a,b,t):return a+(b-a)*sat(t)
def go(x,c,w):return sat(.5+(x-c)/w)
def band(x,l,h,w):return go(x,l,w)-go(x,h,w)
def stripe(x,c,d,blur):return go(d-abs(x-c),0,blur)
def near(x,c):return (x-c+.5)%1-.5
def g(x):return exp(-x*x)
def noise(x,y,n):
    # A repeatable pool of ink, sampled at several brush sizes
    a=x.astype('float32')+2345.1+n*6.45;b=y.astype('float32')+1225.7
    i=a.astype(int);j=b.astype(int);u=a-i;v=b-j
    u=u*u*(3-2*u);v=v*v*(3-2*v)
    p=pool[j%521,i%509]*(1-u)+pool[j%521,(i+1)%509]*u
    return p*(1-v)+(pool[(j+1)%521,i%509]*(1-u)+pool[(j+1)%521,(i+1)%509]*u)*v
pool=np.random.default_rng(184).uniform(-1,1,(521,509))
class Sheet:
    def __init__(self,seed):
        self.im=np.full((512,512),65.,float)
        self.seed=seed;self.rect={}
    def cut(self,id,x,y,w,h,paint,*args):
        self.rect[id]=(x,y,w,h)
        # run pigment four or five pixels across each seam
        u,v=np.meshgrid(np.arange(-5,w+5)+.5,np.arange(-5,h+5)+.5)
        b=Brush(u,v,w,h,self.seed);self.seed+=3
        gray=paint(b,*args)
        self.im[y-5:y+h+5,x-5:x+w+5]=gray+2.6*b.tooth
    def uv(self,k,x,y):
        a,b,w,h=self.rect[k]
        return ((a+x*w)/512,(b+y*h)/512)
    def rgb(self):
        a=np.clip(self.im,12,249)
        return np.dstack([a*1.013+1,a*.996,a*.961+1]).clip(0,255).astype('uint8')
class Brush:
    def __init__(self,u,v,w,h,k):
        self.w=w;self.h=h;self.k=k;self.u=u;self.v=v
        self.x=u/w;self.y=v/h
        self.tooth=noise(u/.9,v/.85,k)
        self.fine=noise(u/2.1,v/2.4,k+4)
        self.grit=noise(u/5.3,v/4.7,k+5)
        self.wash=noise((u+.41*v)/16,v/15,k+3)
        self.cloud=noise((u-.32*v)/41,v/39,k+2)
        self.rag=self.tooth*.26+.41*self.fine+.55*self.grit+.42*self.wash
        self.ink=self.tooth*4+self.fine*7+self.grit*11+self.wash*17+self.cloud*25
        self.fiber=noise(u/2.1,v/20,k+6)
        self.flow=noise(u/9,v/55,k+1)
    def dab(self,x,y,r,s,slant=0,broken=.2):
        a=(self.x-x)/r;t=(self.y-y-slant*(self.x-x))/s
        return go(1-a*a-t*t+self.rag*broken,0,.34)
    def streak(self,x,y,r,s,slant=0,broken=.25):
        t=(self.y-y)/s
        a=(self.x-x-slant*(self.y-y))/r
        return go(1-abs(a)**1.6-abs(t)**1.7+(self.rag+self.fiber*.8)*broken,0,.36)
    def round(self):
        a=(self.x-.5)*2;b=(self.y-.5)*2
        return sqrt(a*a+b*b),arctan2(a,-b)
    def stroke(self,path,r,broken=.28):
        mask=0
        for (a,b,p),(c,d,q) in zip(path,path[1:]):
            x=(self.x-a)*self.w;y=(self.y-b)*self.h
            dx=(c-a)*self.w;dy=(d-b)*self.h
            u=sat((dx*x+dy*y)/(dx*dx+dy*dy))
            e=sqrt((x-dx*u)**2+(y-dy*u)**2)
            mask=maximum(mask,go((p+u*(q-p)+broken*self.rag)*r-e,0,1.15))
        return mask
def rivet(z,b,x,y,r):
    a=(b.x-x)*b.w/r;t=(b.y-y)*b.h/r
    h=sqrt(a*a+t*t)+b.rag*.11
    z=mix(z,17,go(1.37-h,0,.36))
    z=mix(z,94+27*(t-a)+b.ink,go(1.01-h,0,.22))
    return mix(z,225,stripe(h,.84,.21,.14)*go(t-a,0,.6))
def sew(a,k,l,axis=0,reach=6):
    """Carry pigment and edge padding across a cut in a long strip."""
    def ends(i):
        x,y,w,h=a.rect[i]
        if axis==1:return a.im.T[x-4:x+w+4,y:y+h]
        return a.im[y-4:y+h+4,x:x+w]
    s=ends(k);t=ends(l)
    left=s[-reach-4:-4].copy();right=t[4:4+reach].copy()
    # Align bristles over the cut. Ease only the last few pixels.
    for i in range(reach):
        d=i/(reach-1)
        s[-5-i]=mix(left[-1-i],right[i],.5*(1-d)**2)
        t[4+i]=mix(right[i],left[-1-i],.5*(1-d)**2)
    s[-4:]=t[4:8];t[:4]=s[-8:-4]
