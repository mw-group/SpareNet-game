"""Check glTF channels and the actual deformed skin, no Blender involved."""
from metrics import *
from pathlib import Path
def shells(a):
    adjacent=defaultdict(set)
    for i,j,k in a.weld[a.f]:
        adjacent[i].update([j,k]);adjacent[j].update([k,i]);adjacent[k].update([i,j])
    pieces=0
    while adjacent:
        pieces+=1
        stack=[next(iter(adjacent))]
        while stack:stack.extend(adjacent.pop(stack.pop(),[]))
    return pieces
def check(a,step=.5):
    sg,sb=read(src);g,b=read(out)
    assert sb[:580084]==b[:580084]
    for k in sg:
        if k not in ('accessors','bufferViews','animations','buffers'):assert sg[k]==g[k],k
    for k,m in [('accessors',7),('bufferViews',8)]:assert sg[k][:m]==g[k][:m]
    assert list(a.tracks)==list(lengths)
    assert np.all(a.base['root','translation']==0)
    print('shells',shells(a))
    counts={}
    reversals=0
    for n,e in lengths.items():
        t=a.times[n]
        assert min(np.diff(t))>0 and t[0]==0 and abs(t[-1]-e)<.00001
        for k in parents:
            q=a.tracks[n][k,'rotation']
            assert np.max(abs(np.linalg.norm(q,axis=1)-1))<1e-5
            assert min((q[1:]*q[:-1]).sum(1))>.8
        assert np.all(a.tracks[n]['root','rotation']==a.base['root','rotation'])
        assert ('root','translation') not in a.tracks[n]
        T=np.unique(np.round(np.r_[np.arange(0,e+.0001,step),t],3))
        poles={}
        zmin=1;zmax=0;angles=[];bad=defaultdict(list);nbad=0
        for r in T:
            p,J=a.skin(n,r,True)
            z=p[:,2]*(-1 if n in ceiling_clips else 1)
            zmin=min(zmin,z.min());zmax=max(zmax,z.max())
            for k in sides:
                for arm in (True,False):
                    x,y,z1,h=tipset(None,k,arm)
                    U=unit(J[y]-J[x]);L=unit(J[z1]-J[y])
                    # A flip would reverse the signed bend plane of this chain.
                    normal=unit(np.cross(U,L))
                    if x in poles and poles[x]@normal<=0:reversals+=1
                    poles[x]=normal
                    angles.append(degrees(acos(np.clip(U@L,-1,1))))
            hits=a.hits(p)
            for key in set('/'.join(sorted((str(a.tri[i]),str(a.tri[j])))) for i,j in hits):bad[key].append(float(r))
            if len(hits):nbad+=1
        counts[n]=(len(T),1000*zmin,1000*zmax,min(angles),max(angles),nbad)
        print(n,np.round(counts[n],3),'folds',dict(bad),flush=True)
    print("Pole reversals",reversals)
    assert not reversals
    return counts
def joins(a):
    pairs=[((n,0),(None,0)) for n in ['notice','drop','hurt']]+[((n,lengths[n]),(None,0)) for n in ['drop','hurt','arrives']]
    pairs+= [(('drop-hold',0),('drop',32.4)),(('drop-hold',30),('drop',51)),(('leap-hold',0),('leap',33.6)),(('open',0),('cling',0))]
    pairs.extend([((n,lengths[n]),('cling',0)) for n in ['leap','leap-hold']])
    pairs.extend([((n,0),('open',66)) for n in ['climb','killed','die']])
    worst=0
    for p,q in pairs:
        val=np.max(np.linalg.norm(a.skin(*p)-a.skin(*q),axis=1))*1000
        print(p,q,'join',val)
        worst=max(worst,val)
    return worst
def seams(a):
    vals=[]
    for n in ['cling','creeps']:
        e=lengths[n];h=.001
        x,y,z,w=[a.skin(n,t) for t in [0,h,e-h,e]]
        vals.append((np.max(np.linalg.norm(w-x,axis=1))*1000,np.max(np.linalg.norm(((y-x)-(w-z))*30/h,axis=1))))
    return np.array(vals)
if __name__=='__main__':
    a=Actor()
    print('joins',joins(a),'seams',seams(a))
    check(a,.25)
