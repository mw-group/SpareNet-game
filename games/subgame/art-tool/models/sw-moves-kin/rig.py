"""Curve helpers for motion.py. The accepted idle is read directly from its keys."""
import numpy as np
def smooth(x):
    x=max(0,min(x,1))
    return x*x*(3-2*x)
def curve(t,keys,cycle=None):
    if cycle:t%=cycle
    for a,b in zip(keys,keys[1:]):
        if t<b[0]:
            x=smooth((t-a[0])/(b[0]-a[0]))
            return np.array(a[1:])*(1-x)+np.array(b[1:])*x
    return np.array(keys[-1][1:])
