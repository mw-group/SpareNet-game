"""Missing numeric primitives for refs/motion.py. Coordinates in the rig:
+X anatomical right, +Y towards the player, +Z up. Angles in degrees."""
import numpy as np
from math import radians,sin,cos,sqrt
I=np.eye(3)
X,Y,Z=I
O=np.zeros(3)
norm=np.linalg.norm
def v(*a):return np.array(a,dtype=float)
def unit(a):return a/norm(a)
def smooth(t):
    t=np.clip(t,0.,1.)
    return t*t*(3-2*t)
def lean(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def pitch(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array([[1,0,0],[0,c,s],[0,-s,c]])
def yaw(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array([[c,s,0],[-s,c,0],[0,0,1]])
def axes(direction,pole):
    y=unit(direction)
    x=unit(np.cross(y,pole))
    return np.column_stack((x,y,np.cross(x,y)))
def ik(start,goal,pole,a,b,limit=158):
    delta=goal-start
    axis=unit(delta)
    d=np.clip(norm(delta),sqrt(a*a+b*b+2*a*b*cos(radians(limit))),a+b-1e-6)
    l=.5*(d+(a*a-b*b)/d)
    h=sqrt(max(0.,a*a-l*l))
    rise=unit(pole-axis*(pole@axis))
    joint=start+axis*l+rise*h
    end=start+axis*d
    return joint,end,axes(joint-start,rise),axes(end-joint,rise)

def curve(t,keys,period=None):
    """Cubic Hermite control with independent monotone tangents at the accents."""
    data=np.array(keys,float)
    if period is not None:
        t=(t-data[0,0])%period+data[0,0]
        offset=np.zeros(data.shape[1]);offset[0]=period
        data=np.vstack([data[-2]-offset,data,data[1]+offset])
    if t<=data[0,0]:return data[0,1:]
    if t>=data[-1,0]:return data[-1,1:]
    x=data[:,0];y=data[:,1:]
    i=np.searchsorted(x,t,side='right')-1
    def slope(j):
        if j==0 or j==len(x)-1:return 0.
        a=(y[j]-y[j-1])/(x[j]-x[j-1])
        b=(y[j+1]-y[j])/(x[j+1]-x[j])
        return np.where(a*b>0,np.sign(a)*np.minimum(np.abs(a+b)*.5,2*np.minimum(abs(a),abs(b))),0.)
    width=x[i+1]-x[i];u=(t-x[i])/width
    return y[i]+(y[i+1]-y[i])*(3-2*u)*u*u + width*u*(1-u)*((1-u)*slope(i)-u*slope(i+1))
