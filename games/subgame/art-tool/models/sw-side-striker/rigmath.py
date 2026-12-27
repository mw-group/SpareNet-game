"""Vector and two-link IK helpers for refs.controls, in right, forward, up space."""
import numpy as np
from math import *
import sys
def v(x,y,z):return np.array([x,y,z],float)
I=np.eye(3)
X,Y,Z=I
O=np.zeros(3)
sides={'R':1,'L':-1}
def norm(a):return np.linalg.norm(a)
def unit(a):return a/norm(a)
def axes(d,pole):
    u=unit(d)
    w=unit(np.cross(u,pole))
    return np.column_stack([u,np.cross(w,u),w])
def pitch(a):
    s,c=sin(radians(a)),cos(radians(a))
    return np.array([[1.,0,0],[0,c,s],[0,-s,c]])
def lean(a):
    s,c=sin(radians(a)),cos(radians(a))
    return np.array([[c,0,s],[0,1.,0],[-s,0,c]])
def yaw(a):
    s,c=sin(radians(a)),cos(radians(a))
    return np.array([[c,s,0],[-s,c,0],[0,0,1.]])
def mix(a,b,t):return a+(b-a)*t
def smooth(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)
def curve(t,keys,period=None):
    # Monotone, cyclic Hermite. Extremes take zero tangents. Nonuniform key times.
    a=np.asarray(keys,float)
    if period:
        t=(t-a[0,0])%period+a[0,0]
        a=np.vstack([a[-2],a,a[1]])
        a[0,0]-=period
        a[-1,0]+=period
    i=int(np.searchsorted(a[:,0],t,side='right'))-1
    if i<0:return a[0,1:]
    if i>=len(a)-1:return a[-1,1:]
    def velocity(j):
        if j==0 or j==len(a)-1:return np.zeros(a.shape[1]-1)
        l,c,r=a[j-1:j+2]
        u=(c[1:]-l[1:])/(c[0]-l[0])
        w=(r[1:]-c[1:])/(r[0]-c[0])
        return np.divide(2*u*w,u+w,out=np.zeros_like(u),where=(u*w>0))
    h=a[i+1,0]-a[i,0];r=(t-a[i,0])/h
    return mix(a[i,1:],a[i+1,1:],r*r*(3-2*r))+h*r*(1-r)*((1-r)*velocity(i)-r*velocity(i+1))
def ik(A,B,pole,a,b,bend):
    U=axes(B-A,pole)
    d=np.clip(norm(B-A),sqrt(a*a+b*b+2*a*b*cos(radians(bend))),a+b-1.e-9)
    B=A+d*U[:,0]
    x=(a*a-b*b+d*d)/(2*d)
    C=A+U[:,0]*x+U[:,1]*sqrt(max(0,a*a-x*x))
    return C,B,axes(C-A,U[:,1]),axes(B-C,U[:,1])
sys.modules['refs.rig']=sys.modules[__name__]
from refs.controls import Pose,bones,names,origin,direct,length
# +X in glTF is the actor's left. glTF Y is height.
G=np.array([[-1.,0,0],[0,0,1],[0,1,0]])
