"""Loop interpolation for the reference controls. New poses use nonperiodic tracks."""
import numpy as np
def curve(t,keys,period):
    t=t%period
    x=np.array(keys,float)
    j=np.searchsorted(x[:,0],t,side='right')-1
    a,b=x[j:j+2]
    prev=x[j-1] if j else x[-2]-np.r_[period,np.zeros(len(a)-1)]
    nxt=x[j+2] if j+2<len(x) else x[1]+np.r_[period,np.zeros(len(a)-1)]
    u=(t-a[0])/(b[0]-a[0])
    return ((1-u)**2*((1+2*u)*a+u*(b[0]-a[0])*(b-prev)/(b[0]-prev[0]))+
            u**2*((3-2*u)*b-(1-u)*(b[0]-a[0])*(nxt-a)/(nxt[0]-a[0])))[1:]
