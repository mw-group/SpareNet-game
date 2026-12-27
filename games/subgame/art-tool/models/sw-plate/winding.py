"""Signed solid angle in turns of 4π. The test mesh is closed at the waist."""
import numpy as np
def winding(p,f,x):
    a,b,c=(p[f]-x).transpose(1,0,2)
    la,lb,lc=(np.linalg.norm(d,axis=1) for d in (a,b,c))
    dot=lambda x,y:(x*y).sum(1)
    return np.arctan2(dot(a,np.cross(b,c)),la*lb*lc+dot(a,b)*lc+dot(b,c)*la+dot(c,a)*lb).sum()/(2*np.pi)

