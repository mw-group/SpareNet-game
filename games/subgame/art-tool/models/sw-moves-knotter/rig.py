"""Station curves and the two-bone IK callback used by the original Pose rig."""
import numpy as np
from math import radians,cos,sqrt
def unit(a): return a/max(1e-12,np.linalg.norm(a))
def ik(a,target,pole,l,r,limit=168):
    d=target-a;n=unit(d)
    w=max(sqrt(l*l+r*r+2*l*r*cos(radians(limit))), min(np.linalg.norm(d),l+r-.0014))
    # Round the last few centimetres of reach so the elbow never snaps
    # from deep flexion to the extension stop as the sphere is crossed.
    if l<.4:
        cap=l+r-.0014
        ease=.03
        if w>cap-ease:w=cap-ease*np.exp(-(np.linalg.norm(d)-cap+ease)/ease)
    x=(l*l-r*r+w*w)/(2*w)
    y=sqrt(max(l*l-x*x,0))
    bend=unit(pole-n*(pole@n))
    return a+x*n+y*bend,a+w*n,x,y
def curve(t,keys,loop=None):
    """Broken tangents, monotone through the breakdowns. Natural stops at extrema."""
    if loop:
        t=t%loop
        keys=[(keys[-2][0]-loop,*keys[-2][1:]),*keys,(keys[1][0]+loop,*keys[1][1:])]
    a=np.array(keys,dtype=float)
    if t<=a[0,0]:return a[0,1:]
    if t>=a[-1,0]:return a[-1,1:]
    i=a[:,0].searchsorted(t,side='right')-1
    def tangent(j):
        if j==0 or j==len(a)-1:return 0
        s=(a[j,1:]-a[j-1,1:])/(a[j,0]-a[j-1,0])
        u=(a[j+1,1:]-a[j,1:])/(a[j+1,0]-a[j,0])
        return np.divide(2*s*u,s+u,out=np.zeros_like(s),where=s*u>0)
    w=a[i+1,0]-a[i,0];x=(t-a[i,0])/w
    return a[i,1:]+(a[i+1,1:]-a[i,1:])*x*x*(3-2*x)+w*x*(1-x)*((1-x)*tangent(i)-x*tangent(i+1))
