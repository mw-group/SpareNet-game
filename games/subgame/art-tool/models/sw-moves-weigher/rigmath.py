"""Math dependency of refs/controls.py. +Y forward, +X his right, Z up."""
import numpy as np
from math import *
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(__file__),'refs'))
sys.modules['refs.rig']=sys.modules[__name__]
def v(x,y,z):return np.array((x,y,z),float)
I=np.eye(3);X,Y,Z=I;O=v(0,0,0)
sides={'R':1,'L':-1}
def norm(a):return sqrt(a@a)
def unit(a):return a/norm(a)
def sat(q):return min(1.,max(0.,q))
def mix(a,b,q):return a+(b-a)*q
def smooth(q):
    q=sat(q)
    return q*q*(3-2*q)
def yaw(a):
    c=cos(radians(a));s=sin(radians(a))
    return np.array(((c,s,0),(-s,c,0),(0,0,1)))
def lean(a):
    c=cos(radians(a));s=sin(radians(a))
    return np.array(((c,0,s),(0,1,0),(-s,0,c)))
def pitch(a):
    c=cos(radians(a));s=sin(radians(a))
    return np.array(((1,0,0),(0,c,s),(0,-s,c)))
def cross(a,b):
    x,y,z=a;u,v0,w=b
    return v(y*w-z*v0,z*u-x*w,x*v0-y*u)
def axes(a,b):
    x=unit(a);z=unit(cross(x,b))
    return np.column_stack((x,cross(z,x),z))
def ik(A,D,pole,l,m,limit):
    u=unit(D-A);w=unit(cross(u,pole));p=cross(w,u)
    d=np.clip(norm(D-A),sqrt(l*l+m*m+2*l*m*cos(radians(limit))),l+m-.0008)
    h=(d*d+l*l-m*m)/(2*d)
    Q=A+h*u+p*sqrt(max(l*l-h*h,0));E=A+d*u
    return Q,E,axes(Q-A,w),axes(E-Q,w)
def curve(*args):
    raise NotImplementedError("waits is sampled directly from the supplied GLB")
