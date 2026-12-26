from choreography import *
import ctypes,subprocess
if not os.path.exists('tmp/test.dylib') or os.path.getmtime('tmp/test.dylib')<os.path.getmtime('collide.c'):
    subprocess.run(['clang','-O3','-dynamiclib','-o','tmp/test.dylib','collide.c'],env=dict(os.environ,TMPDIR=os.path.abspath('tmp')),check=True)
from collections import Counter,defaultdict
test=ctypes.CDLL(os.path.abspath('tmp/test.dylib')).test
test.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p]
F=np.asarray(np.vstack([B.f,S.f+len(B.v)]),np.int32)
zone=np.concatenate([B.zone,['stone']*len(S.f)])
def contacts(p,detail=False):
    v=np.ascontiguousarray(np.vstack([p.skin(B),p.skin(S)]),float)
    a=np.empty((4096,2),np.int32)
    h=a[:test(v.ctypes.data,F.ctypes.data,len(F),a.ctypes.data)]
    c=Counter('/'.join(sorted([zone[i],zone[j]])) for i,j in h)
    if detail:
        d=defaultdict(list)
        for i,j in h:d[zone[i]+'/'+zone[j]].append([i,j])
        for pair,ids in d.items():
            a,b=F[np.array(ids).T]
            print(pair,len(ids),'v',a.min(),a.max(),b.min(),b.max(),'center',v[a].mean((0,1)).round())
    return c
