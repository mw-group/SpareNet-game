from choreography import *
import ctypes,subprocess,io
from collections import Counter,defaultdict
if not os.path.exists('tmp/raster.dylib') or os.stat('raster.c').st_mtime>os.stat('tmp/raster.dylib').st_mtime:
    subprocess.run(['clang','-O3','-shared','-fPIC','raster.c','-o','tmp/raster.dylib'],check=True,env=dict(os.environ,TMPDIR=os.path.abspath('tmp')))
lib=ctypes.CDLL(os.path.abspath('tmp/raster.dylib'))
lib.collisions.argtypes=[ctypes.c_int]+[ctypes.c_void_p]*3
lib.draw.argtypes=[ctypes.c_int]*3+[ctypes.c_void_p]*6
lib.draw.restype=None
def contacts(src,p):
    f=np.ascontiguousarray(src.T,np.int32)
    p=np.ascontiguousarray(p,np.float64)
    pairs=np.empty((10000,2),np.int32)
    n=lib.collisions(len(f),p.ctypes.data,f.ctypes.data,pairs.ctypes.data)
    return pairs[:n]
def group(src):
    from shape import areas
    a=src.U.mean(1)
    tags=np.array(['??      ']*len(a))
    for k,(l,t,r,b) in areas.items():
        tags[(a[:,0]>=l)&(a[:,0]<=r)&(a[:,1]>=t)&(a[:,1]<=b)]=k
    for k in ['L','R']:
        tags[(tags==k)&(a[:,1]<640)]='cap'+k
    return tags
def compact(v):
    from itertools import groupby
    out=[]
    for k,g in groupby(enumerate(v),lambda z:z[0]-z[1]):
        a=list(g);out.append(str(a[0][1])+(('-'+str(a[-1][1])) if len(a)>1 else ''))
    return ','.join(out)
def survey(src,anim,acts,verbose=False):
    tags=group(src)
    for name in acts:
        frames=defaultdict(list);cnt=Counter();angles=defaultdict(list)
        pts=[];ds=[]
        for i in range(durations[name]+1):
            d=anim(name,i);p=src.skin(d)
            pts.append(p);ds.append(d)
            cs=contacts(src,p)
            bytype=Counter(tuple(sorted(pair)) for pair in tags[cs])
            for k,vv in bytype.items():
                frames[k].append(i);cnt[k]+=vv
            if verbose and len(cs):print(i,' '.join('%s-%s:%s'%(*a,b) for a,b in bytype.items()))
            if i:
                for j,(x,r) in d.items():
                    rel=np.linalg.solve(ds[-2][j][1],r)
                    angles[j].append(np.degrees(np.arccos(np.clip(((rel/np.linalg.norm(rel,axis=0)).trace()-1)*.5,-1,1))))
        pts=np.array(pts);a,b=np.unravel_index(pts[:,:,2].argmin(),pts[:,:,2].shape)
        print(name,'floor %.4f'%pts[a,b,2],a,order[src.W[b].argmax()],'max rotation steps',[(j,round(float(max(v)),1),int(np.argmax(v)+1)) for j,v in angles.items() if max(v)>22])
        for pair,sub in frames.items():print(' ',*pair,cnt[pair],compact(sub))
if __name__=='__main__':
    survey(File(SOURCE),pose_at,sys.argv[1:] or durations)
