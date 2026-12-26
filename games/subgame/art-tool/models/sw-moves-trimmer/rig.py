"""Vector and chain helpers for the supplied analytic rig (x right, y ahead, z up)."""
import numpy as np
from math import *
def v(*a): return np.array(a,float)
I=np.eye(3); X,Y,Z=I
O=np.zeros(3)
sides={'R':1,'L':-1}
def norm(a):return sqrt(a@a)
def unit(a):return a/max(1e-12,norm(a))
def axes(d,ref):
    a=unit(d)
    b=unit(ref-a*(ref@a))
    return np.column_stack((a,b,np.cross(a,b)))
def cs(a): return cos(radians(a)),sin(radians(a))
def pitch(a):
    c,s=cs(a)
    return np.array([[1.,0,0],[0,c,s],[0,-s,c]])
def yaw(a):
    c,s=cs(a)
    return np.array([[c,s,0],[-s,c,0],[0,0,1.]])
def lean(a):
    c,s=cs(a)
    return np.array([[c,0,s],[0,1.,0],[-s,0,c]])
def mix(a,b,t):return a+(b-a)*t
def sat(x):return max(0.,min(x,1.))
def smooth(x):x=sat(x);return x*x*(3-2*x)
def curve(t,keys,period=0):
    a=np.asarray(keys,float)
    if period:
        a=np.vstack([a[-2],a,a[1]])
        a[0,0]-=period;a[-1,0]+=period;t=t%period
    if t<=a[0,0]:return a[0,1:]
    if t>=a[-1,0]:return a[-1,1:]
    j=a[:,0].searchsorted(t);i=j-1
    def slope(i):
        l=max(0,i-1);r=min(len(a)-1,i+1)
        return (a[r,1:]-a[l,1:])/(a[r,0]-a[l,0])
    h=a[j,0]-a[i,0];u=(t-a[i,0])/h
    return mix(a[i,1:],a[j,1:],smooth(u))+h*u*(1-u)*((1-u)*slope(i)-u*slope(j))
def ik(A,end,pole,a,b,cap):
    d=unit(end-A)
    l=max(sqrt(a*a+b*b+2*a*b*cos(radians(cap))),min(norm(end-A),a+b-.0002))
    side=unit(pole-d*(pole@d))
    x=(a*a-b*b+l*l)/(2*l)
    C=A+x*d+sqrt(max(0,a*a-x*x))*side
    B=A+l*d
    return C,B,axes(C-A,side),axes(B-C,side)
