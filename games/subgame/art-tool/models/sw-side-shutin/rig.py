"""Piecewise cubic controls. Knot times in 30 Hz frames, optionally cyclic.
The incoming and outgoing slopes can be split at each knot."""
import numpy as np
def hermite(a,b,m,n,u):
    return a+(b-a)*u*u*(3-2*u)+u*(1-u)*((1-u)*m-u*n)
def curve(t,keys,period=None,tangents=None):
    keys=np.asarray(keys,float)
    x=keys[:,0];y=keys[:,1:]
    if period:t=x[0]+(t-x[0])%period
    i=int(np.clip(x.searchsorted(t)-1,0,len(x)-2))
    def slope(j,side):
        if period:j%=len(x)-1
        if tangents and j in tangents:return np.asarray(tangents[j][side])
        if j==0 and not period or j==len(x)-1:return np.zeros_like(y[j])
        prev=j-1 if j else len(x)-2
        da=x[j]-x[prev] if j else x[-1]-x[-2]
        db=x[j+1]-x[j]
        a=(y[j]-y[prev])/da;b=(y[j+1]-y[j])/db
        # monotone per channel; allow uneven ease lengths at a transfer
        return np.where(a*b>0,np.sign(a)*np.minimum(np.abs((db*a+da*b)/(da+db)),2.2*np.minimum(abs(a),abs(b))),0.)
    dt=x[i+1]-x[i]
    return hermite(y[i],y[i+1],slope(i,1)*dt,slope(i+1,0)*dt,(t-x[i])/dt)
