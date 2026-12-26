"""Math support for refs/controls.py. Controls space is striker's right, forward, up."""
import numpy as np
from math import *
sides={'R':1,'L':-1}
def v(*xyz): return np.array(xyz,dtype=float)
I=np.eye(3);X,Y,Z=I;O=X*0
def norm(x):return sqrt(x@x)
def unit(x):
    l=norm(x)
    return x/l if l>1e-10 else X
def smooth(x):
    x=min(1,max(x,0))
    return x*x*(3-2*x)
def mix(a,b,t):return a+(b-a)*t
def axes(a,b):
    x=unit(a);z=unit(np.cross(a,b))
    return np.column_stack((x,np.cross(z,x),z))
def pitch(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array(((1.,0,0),(0,c,s),(0,-s,c)))
def yaw(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array(((c,s,0),(-s,c,0),(0,0,1.)))
def lean(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array(((c,0,s),(0,1.,0),(-s,0,c)))
def ik(a,b,pole,l1,l2,bend):
    d=unit(b-a);q=unit(pole-d*(pole@d))
    r=min(l1+l2-1e-5,max(norm(b-a),sqrt(l1*l1+l2*l2+2*l1*l2*cos(radians(bend)))))
    h=(l1*l1+r*r-l2*l2)/(2*r)
    elbow=a+h*d+sqrt(max(0,l1*l1-h*h))*q
    end=a+r*d
    return elbow,end,axes(elbow-a,q),axes(end-elbow,q)
def curve(*args):raise ValueError('Legacy clips are read from GLB')
