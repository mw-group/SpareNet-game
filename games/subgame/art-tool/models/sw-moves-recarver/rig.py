"""Math used by refs/controls.py. The supplied rig's utility module is absent.
Coordinates in the control space are character right, forward, up."""
from math import radians,sin,cos,sqrt
import numpy as np
def v(*a):return np.array(a,float)
I=np.eye(3);X,Y,Z=I;O=v(0,0,0)
sides={'R':1,'L':-1}
def norm(p):return sqrt(p@p)
def unit(a):return a/max(norm(a),1e-12)
def axes(x,y):
    x=unit(x); y=unit(y-x*(y@x))
    return np.array([x,y,np.cross(x,y)]).T
def pitch(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array([[1,0,0],[0,c,s],[0,-s,c]])
def yaw(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array([[c,s,0],[-s,c,0],[0,0,1]])
def lean(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def mix(a,b,x):return a+(b-a)*x
def sat(x):return min(1,max(0,x))
def smooth(q):
    q=sat(q);return q*q*(3-2*q)
def curve(t,keys,loop=0):
    if loop:t=t%loop
    times=np.array([r[0] for r in keys])
    return np.array([np.interp(t,times,row) for row in list(zip(*keys))[1:]])
def ik(a,b,pole,l,h,limit):
    d=unit(b-a)
    r=max(sqrt(l*l+h*h+2*l*h*cos(radians(limit))),min(l+h-.0001,norm(b-a)))
    e=unit(pole-d*(pole@d))
    x=(r*r+l*l-h*h)/(2*r);y=sqrt(max(0,l*l-x*x))
    c=a+d*x+e*y;b=a+d*r
    return c,b,axes(c-a,e),axes(b-c,e)
