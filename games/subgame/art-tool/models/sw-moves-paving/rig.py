"""Sparse control keys, component-wise Hermite interpolation in frame space."""
import numpy as np
def ramp(t,a,b):
    return min(1.,max(0.,(t-a)/(b-a)))
def smooth(t,a=0,b=1):
    x=ramp(t,a,b)
    return x*x*(3-2*x)
def curve(t,keys,period=None):
    if period:t=t%period
    if t<=keys[0][0]:return np.array(keys[0][1:],float)
    if t>=keys[-1][0]:return np.array(keys[-1][1:],float)
    i=next(i for i,k in enumerate(keys) if k[0]>t)-1
    def slope(i):
        if i<0 or i+1>=len(keys):return 0
        return (np.array(keys[i+1][1:],float)-keys[i][1:])/(keys[i+1][0]-keys[i][0])
    def tangent(a,b):
        return np.where(a*b>0,np.sign(a)*np.minimum(np.minimum(abs(a),abs(b))*2,abs(a+b)*.5),0)
    a=np.array(keys[i][1:],float)
    b=np.array(keys[i+1][1:],float)
    dt=keys[i+1][0]-keys[i][0];f=(t-keys[i][0])/dt
    v=slope(i)
    return a+(b-a)*smooth(f)+dt*f*(1-f)*((1-f)*tangent(v,slope(i-1))-f*tangent(v,slope(i+1)))
