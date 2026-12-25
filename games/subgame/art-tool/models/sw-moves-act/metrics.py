from rig import *
def points(obj,f):
    return np.dot(obj['skin'],f.palette(obj['names']).transpose(0,2,1).reshape(-1,3))
