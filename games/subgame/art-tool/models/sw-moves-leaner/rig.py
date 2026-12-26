"""Local replacements for the missing math utilities of refs.motion."""
import numpy as np
from math import radians,cos,sin,sqrt
def v(*a): return np.asarray(a,float)
I=np.eye(3)
X,Y,Z=I
O=Z*0
def norm(x):return np.linalg.norm(x)
def unit(x):return x/max(1e-10,norm(x))
def pitch(d):
    a=radians(d);c=cos(a);s=sin(a)
    return np.array([[1.,0,0],[0,c,s],[0,-s,c]])
def lean(d):
    a=radians(d);c=cos(a);s=sin(a)
    return np.array([[c,0,s],[0,1.,0],[-s,0,c]])
def yaw(d):
    a=radians(d);c=cos(a);s=sin(a)
    return np.array([[c,s,0],[-s,c,0],[0,0,1.]])
def axes(d,p):
    y=unit(d);x=unit(np.cross(y,p))
    return np.array([x,y,np.cross(x,y)]).T
def ik(a,t,p,u,w,limit=158):
    A=axes(t-a,p)
    l=np.clip(norm(t-a),sqrt(u*u+w*w+2*u*w*cos(radians(limit))),u+w-.00001)
    r=(l*l+u*u-w*w)/(2*l)
    b=a+A@v(0,r,sqrt(max(0.,u*u-r*r)))
    c=a+l*A[:,1]
    return b,c,axes(b-a,A[:,2]),axes(c-b,A[:,2])
def smooth(t):
    t=min(max(0.,t),1.)
    return t*t*(3-2*t)
def curve(t,keys,period=None):
    if period:t%=period
    k=np.array(keys,float)
    if t<=k[0,0]:return k[0,1:]
    if t>=k[-1,0]:return k[-1,1:]
    j=np.searchsorted(k[:,0],t)
    a,b=k[j-1:j+1];w=b[0]-a[0];f=(t-a[0])/w
    def slope(i):
        if i in (0,len(k)-1):return 0.
        x,y,z=k[i-1:i+2]
        e=(y[1:]-x[1:])/(y[0]-x[0]);g=(z[1:]-y[1:])/(z[0]-y[0])
        return np.where(e*g>0,2*e*g/np.where(e+g==0,1.,e+g),0.)
    return a[1:]+smooth(f)*(b[1:]-a[1:])+w*f*(1-f)*((1-f)*slope(j-1)-f*slope(j))
