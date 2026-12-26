"""Shape preserving controller interpolation. Rows are (frame, channel1, ...).
A change of direction breaks the tangent. Repeated values give true holds."""
import numpy as np
from functools import lru_cache
@lru_cache(maxsize=768)
def slopes(rows,period):
    p=np.array(rows,dtype=float)
    if period:
        p=np.vstack((p[-2],p,p[1]))
        p[0,0]-=period
        p[-1,0]+=period
    t=p[:,0]; y=p[:,1:]
    h=np.diff(t)[:,None]
    s=np.diff(y,axis=0)/h
    a,b=s[:-1],s[1:]
    u,v=2*h[1:]+h[:-1],h[1:]+2*h[:-1]
    m=np.zeros_like(y)
    np.divide((u+v)*a*b,u*b+v*a,out=m[1:-1],where=a*b>0)
    return t,y,m
def curve(t,rows,period=0):
    x,y,m=slopes(tuple(rows),period)
    if period:t%=period
    if t<=x[0]:return y[0]
    if t>=x[-1]:return y[-1]
    i=x.searchsorted(t)-1
    h=x[i+1]-x[i];u=(t-x[i])/h
    return y[i]+u*u*(3-2*u)*(y[i+1]-y[i])+h*u*(1-u)*((1-u)*m[i]-u*m[i+1])
