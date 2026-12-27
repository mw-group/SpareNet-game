from proof import *
from collections import Counter
detect=ct.CDLL('./tmp/unlit.dylib').countHits
cut=np.load('tmp/cut.npz')
F=np.ascontiguousarray(cut['ids'][cut['F']],np.int32)
def cross(p):
    pts=np.ascontiguousarray(p,float);hits=np.zeros((50000,2),np.int32)
    n=detect(len(F),*[ct.c_void_p(x.ctypes.data) for x in (pts,F,hits)])
    return F[hits[:n]]
def test(verbose=False):
    m=model()
    for n in [*clips,*tests]:
        if n in clips:
            fn,d=clips[n];poses=[fn(i,m) for i in range(0,d,1 if verbose else (4 if d==54 else 22))]
        else:poses=[stress(n,m)]
        results=[];collisions=[]
        for pose in poses:
            p=pose.skin(m);c=cross(p)
            results.append(len(c));collisions+=list(c)
        print(n,np.array(results),flush=True)
        if collisions:
            cnt=Counter(tuple(sorted([max(m.w[a[0]],key=m.w[a[0]].get),max(m.w[b[0]],key=m.w[b[0]].get)])) for a,b in collisions)
            print(cnt,[a.tolist() for a in collisions[:3]])
if __name__=='__main__':test()
