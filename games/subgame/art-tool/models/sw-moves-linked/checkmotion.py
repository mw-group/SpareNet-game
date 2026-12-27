from review import *
import ctypes as ct,subprocess
from collections import defaultdict
if not os.path.exists('tmp/cross.dylib') or os.path.getmtime('cross.c')>os.path.getmtime('tmp/cross.dylib'):
    subprocess.run(['clang','-O3','-dynamiclib','cross.c','-o','tmp/cross.dylib'],check=True,env=dict(os.environ,TMPDIR=os.path.abspath('tmp')))
lib=ct.CDLL(os.path.abspath('tmp/cross.dylib'))
def setup():
    U,L=build()
    info=[]
    for m,g in [(L,'lower'),(U,'upper')]:
        p,f,q,j,w=ref.mesh[g]
        v=p@conv
        inv=np.concatenate([np.argmin(np.sum((part[:,None]-m.v[None,:])**2,-1),axis=1) for part in np.array_split(v,40)])
        assert np.max(abs(m.v[inv]-v))<1e-5
        d={tuple(sorted(set(face))):n for face,n in zip(m.f,m.tags)}
        tags=[None]*len(f)
        faces=inv[f]
        adjacent=defaultdict(list)
        for face,n in zip(m.f,m.tags):
            for j in face:adjacent[j].append((set(face),n))
        for j,face in enumerate(faces):
            tags[j]=next(n for fc,n in adjacent[face[0]] if fc.issuperset(face))
        info.append((inv,tags))
    return info
(lower,lowtags),(upper,uptags)=setup()
def collisions(data):
    v,f,q=data
    if len(v)>714:ids=np.concatenate([lower,upper+1157]);tags=lowtags+uptags
    else:ids=upper;tags=uptags
    pairs=np.empty((4096,2),'i')
    args=[np.ascontiguousarray(x,dtype=y) for x,y in zip((v,f,ids,pairs),('d','i','i','i'))]
    n=lib.collisions(len(f),*[ct.c_void_p(x.ctypes.data) for x in args])
    return [(tuple(sorted([tags[a],tags[b]])),a,b) for a,b in pairs[:n]]
def check(name,frames,detail=False):
    pairs=defaultdict(list);hi=0;poseprev=None;turns=[];arm=[]
    for t in frames:
        p,d,h=act(name,t)
        data=extract(p,d,h)
        v,f,q=data;hi=max(hi,v[:,2].max())
        hits=collisions(data)
        for k,a,b in hits:
            pairs[k].append(t)
            if detail:print(t,k,a,b,v[f[a]].mean(0).round(3),v[f[b]].mean(0).round(3))
        if poseprev:
            for a,(_,R) in p.items():
                if h and a[0] in 'bcdhf':continue
                delta=np.arccos(np.clip(.5*(np.trace(R.T@poseprev[a][1])-1),-1.,1.))*180/pi
                turns.append((round(float(delta),1),a,t))
        poseprev=p
    print(name,'max h',round(hi,3),'turns',sorted(turns,reverse=True)[:4])
    for k,x in pairs.items():print(' ',k,min(x),max(x),len(set(x)),len(x))
if __name__=='__main__':
    for name in sys.argv[1:] or clips:check(name,range(clips[name]+1))
