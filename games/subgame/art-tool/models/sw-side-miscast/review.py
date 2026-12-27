"""Independent GLB readback. Reuses the original skin sampler, adjacency and triangle test."""
from lateral import *
import verify,allhits,struct
from proof import skin
original_slerp=verify.slerp

def read_pair():
    from motion import DUR
    verify.DUR=DUR
    idle=verify.Glb('refs/sw-miscast.glb')
    verify.DUR=LENGTH
    book=verify.Glb('out/sw-side-miscast.glb')
    # Normalise both endpoints before spherical interpolation, including
    # almost constant channels across very short segments.
    old=original_slerp
    verify.slerp=lambda a,b,t:old(unit(a),unit(b),t)
    a=idle.g;b=book.g
    assert b.keys()==a.keys()
    for k in b.keys()-{'buffers','accessors','bufferViews','animations'}:
        assert a[k]==b[k],k
    assert b['bufferViews'][:14]==a['bufferViews'][:14]
    assert b['accessors'][:13]==a['accessors'][:13]
    def prefix(path):
        raw=Path(path).read_bytes()
        start=struct.unpack_from('<I',raw,12)[0]+28
        return raw[start:start+a['bufferViews'][14]['byteOffset']]
    assert prefix('refs/sw-miscast.glb')==prefix('out/sw-side-miscast.glb')
    for clip in b['animations']:
        assert len(clip['channels'])==len(clip['samplers'])==57
        assert all(s['input']==clip['samplers'][0]['input'] for s in clip['samplers'])
    return idle,book


def feet(book,j):
    x,w=book.data[:2]
    p,R=bind[j]
    along=(x[:,:3]-p)@R[:,1]
    mask=w[:,list(bind).index(j)]==1
    ids=np.flatnonzero(mask & (along>along[mask].max()-.0001))
    assert len(ids)>3
    return ids


def plant(book,n):
    # Track a complete unwrapped stance on each side, including its ends.
    i,d,N=params(n)
    worst=[]
    for palm in [False,True][:2 if i==0 else 1]:
        for k,s in SIDES.items():
            ids=feet(book,('tip' if palm else 'shin')+k)
            a,b=swing(i,s==d,palm)
            t0=(b-START[i])*N-(ARM_ADVANCE if palm else 0.)
            duration=(1+a-b)*N
            ts=np.linspace(t0,t0+duration,int(np.ceil(duration*16))+1)
            trace=np.stack([book.points(n,t%N)[ids]+d*X*t*RATE[i]/30 for t in ts])
            worst.append(1000*np.linalg.norm(np.ptp(trace,axis=0),axis=-1).max())
    return max(worst[:2]),max(worst[2:],default=0.)


def mappings(book):
    # Weld only for the overlap test. These are indices into the delivered
    # vertices. UV and normal splits in the GLB do not change adjacency.
    rest=book.data[0][:,:3]
    take=[]
    for q in allhits.d[0][:,:3]:
        diff=np.max(abs(rest-q),axis=1)
        assert diff.min()<1.e-6
        take.append(np.argmin(diff))
    assert len(allhits.joints)==len(book.data[2])
    return np.array(take)


def validate(idle,book,n,take,res=8):
    i,d,N=params(n)
    ts,ch=book.clips[n]
    assert np.all(np.diff(ts)>0)
    assert all(np.array_equal(q[0],q[-1]) for q in ch.values())
    assert np.max(abs(ch[book.ids[0],'translation']))==0
    for path in ('translation','scale','rotation'):
        a=ch[book.ids[0],path]
        assert np.max(abs(a-a[0]))<1.e-6
    for (j,path),q in ch.items():
        if path=='rotation':
            assert np.max(abs(np.linalg.norm(q,axis=1)-1))<2e-6
            assert np.min((q[:-1]*q[1:]).sum(1))>.97
    # Compare the one-sided derivatives at the *stored* float32 duration.
    h=1.e-4
    p=book.points(n,0);last=book.points(n,ts[-1])
    assert np.max(abs(p-last))<1.e-10
    maxlen=lambda a:np.linalg.norm(a,axis=1).max()
    speed=30000*maxlen(book.points(n,h)-p-last+book.points(n,ts[-1]-h))/h
    slip,hand=plant(book,n)
    norms=np.linalg.norm(idle.points(IDLES[i])-p,axis=1)
    ids=[feet(book,'shin'+k) for k in SIDES]
    limit=lambda x:np.degrees(np.arccos(np.clip(x,-1,1)))
    poles=[];ranges=[];floor=[];ground=[];separation=[];err=[];hits=[]
    # Sweep on the regular grid and on extra event keys between samples.
    sweep=np.unique(np.r_[np.arange(0,N*res+1)/res,np.round(ts,4)])
    for t in sweep:
        f=book.pose(n,t)
        P=skin(book.data,f)
        if t%1==0:
            err.append(np.max(abs(deform(f)-deform(sample(n,t)))))
        assert np.max(abs(deform(f)[0]-np.eye(4)[:3]))<1.e-6
        floor.append(P[:,2].min())
        ground.append(min(P[q,2].min() for q in ids))
        separation.append(P[ids[1],0].min()-P[ids[0],0].max())
        for k,s in SIDES.items():
            l,m,a,b,c=[unit(f[j+k][1][:,1]) for j in ('leg','shin','arm','fore','tip')]
            poles.append([np.cross(l,m)@(-s*X if i==1 else s*Y),np.cross(a,b)@(s*Y),-l[2],-m[2]])
            ranges.append([limit(l@m),limit(a@b),limit(b@c)])
        for a,b in allhits.collisions(P[take],allhits.joints):
            hits.append((t,allhits.labels[a],allhits.labels[b]))
    angles=np.round(np.stack([np.min(ranges,axis=0),np.max(ranges,axis=0)]),1).T
    print('%s  slip %.4f (+hand %.4f) mm   floor %.5f  plant cutoff %.5f mm  gap %.3f m   loop dv %.4f mm/s  seam avg %.4f max %.4f'%
          (n,slip,hand,min(floor)*1000,max(ground)*1000,min(separation),speed,np.mean(norms),np.max(norms)),flush=True)
    print('  joint ranges',angles.tolist(),'poles',np.min(poles,axis=0).round(4),'pose error',max(err),'hits',len(hits),hits[:4],flush=True)
    assert max(err)<.00002
    assert min(floor)>-.015 and max(ground)<.0001
    assert min(separation)>.2 and np.min(poles)>0
    assert np.max(ranges)<90.
    assert not hits
    assert max(slip,hand)<20 and speed<2.
    return dict(n=n,foot=slip,hand=hand,speed=speed,ang=angles,avg=1000*np.mean(norms),peak=1000*np.max(norms),
                count=len(sweep),floor=min(floor)*1000,ground=max(ground)*1000,gap=1000*min(separation))
if __name__=='__main__':
    idle,book=read_pair()
    take=mappings(book)
    for n in LENGTH:validate(idle,book,n,take)


def blends(idle,book,n,take):
    """0.16 s blend, idle frame zero into the running loop. Both skin
    and skeleton match, so interpolate the local TRS tracks directly."""
    import copy
    clip=copy.copy(book)
    ts,ch=book.clips[n]
    iseq,start=idle.clips[IDLES[params(n)[0]]]
    steps=np.linspace(0,4.8,41)
    interpolated={}
    def sample(a,t,path):
        j=np.searchsorted(ts,t,side='right')-1
        q=(t-ts[j])/(ts[j+1]-ts[j])
        return (verify.slerp if path=='rotation' else verify.mix)(a[j],a[j+1],q)
    for key,a in ch.items():
        mix=verify.slerp if key[1]=='rotation' else verify.mix
        interpolated[key]=np.array([mix(start[key][0],sample(a,t,key[1]),t/4.8) for t in steps])
    clip.clips={n:(steps,interpolated)}
    hits=[];z=[]
    for t in steps:
        P=clip.points(n,t)
        z.append(P[:,2].min())
        for a,b in allhits.collisions(P[take],allhits.joints):
            hits.append((t,allhits.labels[a],allhits.labels[b]))
    print(n, 'blend',len(hits),hits[:3],'floor',min(z))
    return len(hits),min(z)
