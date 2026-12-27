from quick import *
from dance import *
from collections import Counter,defaultdict
detect=ct.CDLL('./tmp/unlit.dylib').countHits
F=np.ascontiguousarray(r.ids[g.f],np.int32)
dan=[max(w,key=w.get) for w in M.w]
def intersect(p):
    q=np.ascontiguousarray(p,float);h=np.zeros((50000,2),np.int32)
    n=detect(len(F),*[ct.c_void_p(x.ctypes.data) for x in (q,F,h)])
    return F[h[:n]]
def contacts(p):
    h=intersect(p)
    a=Counter(tuple(sorted([dan[x[0]],dan[y[0]]])) for x,y in h)
    return ' '.join('-'.join(k)+'/'+str(v) for k,v in a.items())
def show(n,f):
    p=f.skin(M);print(n,round(p[:,2].min(),4),dan[p[:,2].argmin()],contacts(p))
if __name__=='__main__':
    for n,p in keyposes().items():show(n,p)
