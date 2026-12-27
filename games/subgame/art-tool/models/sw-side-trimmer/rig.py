"""Vector helpers for the existing analytic rig in refs/motion.py.
The source control axes are right, forward, up (in the character's own frame).
"""
import numpy as np
from math import radians,cos,sin,sqrt

def v(*a): return np.array(a,dtype=float)
I=np.eye(3)
X,Y,Z=I
O=np.zeros(3)
sides={'R':1,'L':-1}
def norm(a):return np.linalg.norm(a)
def unit(a):return a/norm(a)
def axes(d,ref):
    d=unit(d)
    n=unit(np.cross(d,ref))
    return np.column_stack((d,np.cross(n,d),n))
def yaw(t):
    c,s=cos(radians(t)),sin(radians(t))
    return np.array(((c,s,0),(-s,c,0),(0,0,1)))
def pitch(t):
    c,s=cos(radians(t)),sin(radians(t))
    return np.array(((1,0,0),(0,c,s),(0,-s,c)))
def lean(t):
    c,s=cos(radians(t)),sin(radians(t))
    return np.array(((c,0,s),(0,1,0),(-s,0,c)))
def ik(a,b,pole,l,r,cap):
    # Aim the in-plane height of the joint at the projected pole.
    e=unit(b-a)
    p=unit(pole-e*(e@pole))
    dist=min(norm(b-a),l+r-1e-8)
    dist=max(dist,sqrt(l*l+r*r+2*l*r*cos(radians(cap))))
    u=(l*l-r*r+dist*dist)/(2*dist)
    joint=a+e*u+p*sqrt(max(0,l*l-u*u))
    end=a+e*dist
    return joint,end,axes(joint-a,pole),axes(end-joint,pole)
def mix(a,b,t):return a+(b-a)*t
def sat(t):return min(1,max(0,t))
def smooth(t):
    u=sat(t)
    return u*u*(3-2*u)
def curve(t,keys,period):
    # Cyclic non-uniform cubic Hermite. Zero slope where the control reverses.
    a=np.array(keys,dtype=float)
    t=t%period
    i=max(0,np.searchsorted(a[:,0],t,side='right')-1)
    def slope(i):
        j=i%(len(a)-1)
        d0=(a[j,1:]-a[j-1 if j else -2,1:])/((a[j,0]-a[j-1 if j else -2,0])%period)
        d1=(a[j+1,1:]-a[j,1:])/(a[j+1,0]-a[j,0])
        return np.where(d0*d1>0,(d0+d1)*.5,0)
    dt=a[i+1,0]-a[i,0]
    u=(t-a[i,0])/dt
    return mix(a[i,1:],a[i+1,1:],smooth(u))+dt*u*(1-u)*((1-u)*slope(i)-u*slope(i+1))
