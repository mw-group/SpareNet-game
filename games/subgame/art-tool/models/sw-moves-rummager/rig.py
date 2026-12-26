"""Helpers for the two-bone controllers in refs/motion.py."""
import numpy as np
from math import cos,radians,sqrt
from functools import lru_cache

@lru_cache(256)
def controls(keys,T):
    a=np.array(keys,float)
    if T:
        a=np.vstack((a[-2],a,a[1]))
        a[0,0]-=T
        a[-1,0]+=T
    x=a[:,0]
    y=a[:,1:]
    d=np.diff(x)[:,None]
    assert np.all(d>0)
    slopes=np.diff(y,axis=0)/d
    m=np.zeros_like(y)
    p,q=slopes[:-1],slopes[1:]
    # Non-uniform Hermite tangents. A reversal or a hold breaks the curve.
    m[1:-1]=np.where(p*q>0,2*p*q/np.where(p+q!=0,p+q,1),0)
    return x,y,m

def curve(t,keys,T=None):
    if T:t%=T
    x,y,m=controls(tuple(tuple(row) for row in keys),T)
    if t<=x[0]:return y[0].copy()
    if t>=x[-1]:return y[-1].copy()
    i=np.searchsorted(x,t)-1
    h=x[i+1]-x[i]
    u=(t-x[i])/h
    return y[i]+(y[i+1]-y[i])*u*u*(3-2*u)+h*u*(1-u)*((1-u)*m[i]-u*m[i+1])

def ik(P,goal,pole,a,b,limit):
    u=goal-P
    d=np.linalg.norm(u);u=u/d
    q=pole-u*(u@pole)
    q/=max(np.linalg.norm(q),1e-10)
    d=min(a+b-.0004,max(d,sqrt(a*a+b*b+2*a*b*cos(radians(limit)))))
    x=(a*a+d*d-b*b)/(2*d)
    return P+x*u+sqrt(max(0,a*a-x*x))*q,P+d*u,u,q
