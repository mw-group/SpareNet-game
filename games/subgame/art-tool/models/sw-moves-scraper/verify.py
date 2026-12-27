"""Independent tests using the exported glTF transforms and actual skin weights."""
import moves
from moves import bones,run,skins,lengths,sides,IK,evaluate,handoff,travel_data,unit,norm,V,Y
from playback import File
from clash import collisions
from pathlib import Path
import numpy as np
from collections import defaultdict
FILE='out/sw-moves-scraper.glb'
def point(gl,P,k,x):
    T=P[gl.names.index(k)]
    return T[:,:3]@x+T[:,3]
def read_asset():
    ref=File('refs/sw-scraper.glb');g=File(FILE)
    for k in g.g.keys()-{'accessors','bufferViews','buffers','animations'}:
        assert g.g[k]==ref.g[k],k
    assert ref.g['bufferViews'][:20]==g.g['bufferViews'][:20] and ref.g['accessors'][:19]==g.g['accessors'][:19] and g.buf[:632884]==ref.buf[:632884]
    assert list(g.actions)==list(lengths)
    for n,L in lengths.items():
        assert all(t[0]==0 and abs(t[-1]-L)<1e-4 and (np.diff(t)>0).all() and p!='scale' for i,p,t,v in g.actions[n])
        assert {i for i,p,t,v in g.actions[n] if p=='rotation'}==set(g.joints)
        assert all(np.max(abs(norm(v,axis=1)-1))<1e-5 for i,p,t,v in g.actions[n] if p=='rotation')
    return ref,g
def edge(g,P,k):
    n='blade'+k
    return point(g,P,n,bones[n][2])
def hinge(joints,k,labels):
    a,b,c=(joints[n+k] for n in labels)
    return np.degrees(np.arccos(np.clip(unit(b-a)@unit(c-b),-1,1)))
def bind_skin(g,m):
    # Map each GLB seam split to the reference topological vertex. Use only
    # connectivity and face classification from the cage for intersection tests.
    v=g.mesh['body'].p
    idx=np.array([np.argmin(((v-a)**2).sum(1)) for a in m.p])
    assert np.max(norm(v[idx]-m.p,axis=1))<.001
    return idx
def summary():
    ref,g=read_asset()
    m=skins()[0]
    idx=bind_skin(g,m)
    stats={}
    starts=[]
    returns=[]
    pole_alignment=[]
    err=0
    for name,n in lengths.items():
        first=g.pose(name,0);last=g.pose(name,n)
        pairs=[(first,g.pose(*handoff[name]) if name in handoff else ref.pose('scrapes',0))]
        if name not in ('open','killed','die'):pairs.append((last,ref.pose('scrapes',0)))
        for f,expected in pairs:
            starts.append(max(norm(a.p-b.p,axis=1).max() for a,b in zip(g.apply(f),g.apply(expected))))
        if name in ('notice','scrape','plane','puff','burst','hurt'):
            v0=(g.pose(name,.01)-first)*3000;v1=(last-g.pose(name,n-.01))*3000
            returns.append((np.max(abs(last-first)),np.max(abs(v1-v0))))
        feet={k:None for k in sides}
        near={k:None for k in sides}
        drift=0;under=1e6;zmin=100;zmax=-100;drift_near=0
        angles=[];bad=defaultdict(list);root=0
        seq=np.unique(np.r_[np.arange(0,n+.01,.125),g.actions[name][0][2].round(4)])
        for t in seq:
            P=g.pose(name,t)
            root=max(root,norm(g.loc['root']))
            body,sack=g.apply(P)
            flat=g.apply(P,True)[1]
            under=min(under,*[a.p[:,2].min() for a in (body,sack,flat)])
            pos=body.p[idx]
            for k in collisions(pos,True):bad[k].append(t)
            if t==round(t):
                f=evaluate(name,t)
                err=max(err,max(norm(v-f.p[k]) for k,v in g.loc.items()))
            for k,s in sides.items():
                angles.append([hinge(g.loc,k,z) for z in [('arm','fore','blade'),('leg','shin','foot')]])
                leg=IK[name][5+(k=='R')](t)
                arm=IK[name][3+(k=='R')](t)
                poles=[V(s*leg[-2],1,leg[-1]),V(s*arm[-3],*arm[-2:])]
                for labels,pole in zip([('leg','shin','foot'),('arm','fore','blade')],poles):
                    A,J,C=(g.loc[part+k] for part in labels)
                    line=unit(C-A)
                    side=lambda d:unit(d-line*(line@d))
                    pole_alignment.append(side(J-A)@side(pole))
                nameF='foot'+k
                toe=point(g,P,nameF,bones[nameF][1]+V(s*37,234,-84))
                heel=point(g,P,nameF,bones[nameF][1]+V(-s*3,-82,-84))
                sole=np.array([toe,heel])+Y*run(name,t)
                contact=IK[name][5+(k=='R')](t)[2]<=1.e-7
                if contact:
                    if feet[k] is None:feet[k]=sole
                    drift=max(drift,norm(sole-feet[k],axis=1).max())
                else:feet[k]=None
                if min(toe[2],heel[2])<1:
                    if near[k] is None:near[k]=sole
                    drift_near=max(drift_near,norm(sole-near[k],axis=1).max())
                else:near[k]=None
                if name=='plane' and 28.5<=t<=35.4 or name=='scrape2' and k=='L' and 18.7<=t<=33:
                    zmin=min(zmin,edge(g,P,k)[2]);zmax=max(zmax,edge(g,P,k)[2])
        assert root<.001
        a=np.array(angles)
        print(name,'slip',round(drift,3),'near',round(drift_near,3),'floor',round(under,3),'flex',a.min(0).round(2),a.max(0).round(2),'hits',[(k,len(ts),min(ts),max(ts)) for k,ts in bad.items()],'zedge',zmin,zmax,flush=True)
        stats[name]=(drift,under,a.min(0),a.max(0),sum(len(v) for v in bad.values()),len(seq))
    print('handoff',max(starts),'loop',max(returns),'bone error',err)
    return stats,max(starts),max(returns),err,min(pole_alignment)
def strikes():
    _,g=read_asset()
    records=[]
    for name,k in [('scrape','R'),('scrape2','L'),('plane','L'),('plane','R'),('puff','R')]:
        times=np.arange(0,lengths[name]+.0001,.025)
        p=np.array([edge(g,g.pose(name,t),k) for t in times])
        world=p+np.array([run(name,t)for t in times])[:,None]*Y
        speeds=norm(np.diff(world,axis=0),axis=1)*1.2
        q=np.argmax(speeds)
        peak=times[q+1]/30
        f={'scrape':17.805,'scrape2':16.145,'plane':28.5,'puff':15.9}[name]
        tgt=edge(g,g.pose(name,f),k)
        inside=norm(np.diff(p,axis=0),axis=1)
        print(name,k,'velocity',peak,round(speeds[q],2),'in place',times[inside.argmax()+1]/30,'edge',tgt.round(),'max reach',p[:,1].max().round())
        records.append((name,k,peak,speeds[q],tgt))
    return records
if __name__=='__main__':
    summary()
    strikes()
