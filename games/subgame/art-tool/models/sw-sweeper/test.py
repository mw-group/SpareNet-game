from proof import *
from collections import Counter
cross=ctypes.CDLL(os.path.abspath('tmp/raster.dylib')).collisions
cross.argtypes=[ctypes.c_int]+[ctypes.c_void_p]*3
def check(pair,d):
    a,b=pair
    P=np.ascontiguousarray(np.vstack([a.skin(d),b.skin(d)]))
    F=np.ascontiguousarray(np.vstack([a.T,b.T+len(a.P)]),np.int32)
    hit=np.zeros((10000,2),np.int32)
    n=cross(len(F),P.ctypes.data,F.ctypes.data,hit.ctypes.data)
    return hit[:n]
if __name__=='__main__':
    a,b=build();tags=a.tags+b.tags
    for act,frames in [('',[0]),('waits',range(0,120,10)),('sweeps',range(0,48,4)),('bow',[0]),('draw',[0]),('lean',[0]),('lift',range(0,180,45)),('push',[0]),('seat',[0])]:
        for t in frames:
            d=pose(act,t)
            hit=check((a,b),d)
            print(act,t,len(hit),Counter((tags[i],tags[j]) for i,j in hit))
            if not act:
                for i,j in hit[:45]:
                    print(i,j,*(str(a.T[f])+' '+str(a.P[a.T[f]].mean(0).round(3)) for f in (i,j) if f<len(a.T)))
