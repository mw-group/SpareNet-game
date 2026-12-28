"""The snowball uses the same 3D displacement field for its relief and paint."""
import numpy as np
from numpy import sin,cos,pi,exp
STUCK=[(31,19,1,0,'leaf'),(21,28,1,1,'stick'),(19,25,1,1,'leaf'),(43,13,1,0,'stick'),(12,20,1,0,'leaf'),(34,36,1,1,'stick'),(45,28,1,0,'leaf')]
def field(u,v):
    a=(u-.5)*2*pi;b=(v-.5)*pi
    x,y,z=sin(a)*cos(b),-cos(a)*cos(b),sin(b)
    f=.019*sin(6*x+3*y)*cos(8*z-4*y)+.013*cos(8*x-5*z)*cos(9*y+2*x)
    f+=.011*cos(10*x-5*z+sin(8*y))*sin(9*z+3*y)+.007*sin(17*x+2*y)*sin(14*y-11*z)
    f+=.006*sin(23*z+6*x)*sin(17*y+3*z)
    d=0
    rng=np.random.default_rng(296)
    for i in range(58):
        A,B,C=rng.normal(size=3);s=(A*A+B*B+C*C)**-.5
        t=(1-(x*A+y*B+z*C)*s)/rng.uniform(.003,.021)
        f-=.043*exp(-t*1.42)-.009*exp(-(t-1.36)**2*1.9)
        d+=exp(-t*1.35)
    return x,y,z,f,d
def ballmap():
    v,u=np.mgrid[0:1:300j,0:1:465j].astype('f')
    x,y,z,f,d=field(u,v)
    p,q=np.gradient(f)
    h=.65+.26*z-.10*x-.07*y+.04*cos(3*pi*v)+.05*sin(7*x+3*z-4*y)
    h+=1.04*sat(1-abs(z)*1.01)*(p*-19+q*15)+f*2.1-.092*d
    h+=.114*(x*x+y*y)*np.abs(x)**4
    for i,j,w,l,t in STUCK:
        r=((u*64-i-1)*cos((v-.5)*pi)/1.87)**2+((v*40-j-.5)/1.21)**2
        h-=.59*exp(-r)
    return h
def sat(x):return np.clip(x,0,1)
