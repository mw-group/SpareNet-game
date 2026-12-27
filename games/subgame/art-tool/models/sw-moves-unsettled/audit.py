"""Replay the serialized export. Measure contacts on the deformed vertices, in metres."""
from diagnose import *
from readglb import read
destination='out/sw-moves-unsettled.glb'
export=File(destination)
unique=np.zeros(len(M.p),int);unique[r.ids]=np.arange(len(r.ids))
used=np.unique(r.ids)
unique[list(set(range(len(M.p)))-set(r.ids))]=unique[0]
def jid(n):return export.names.index(n)
def cliptime(n):return export.clips[n][0].astype(float)*30
def sample(n,t):
    ts,tracks=export.clips[n];i=int(np.searchsorted(cliptime(n),t))
    if i==0 or i==len(ts):return export.pose(n,min(i,len(ts)-1))
    # Linear positions, spherical rotation interpolation as specified by glTF.
    h=(t-ts[i-1]*30.)/((ts[i]-ts[i-1])*30.)
    d={}
    for key,x in tracks.items():
        a,b=x[i-1].astype(float),x[i].astype(float)
        if len(a)==4:
            th=np.arccos(np.clip(a@b,-1.,1.))
            if th>1.e-5:q=(a*np.sin((1-h)*th)+b*np.sin(h*th))/np.sin(th)
            else:q=blend(a,b,h)
            val=unit(q)
        else:val=blend(a,b,h)
        d[key]=[val]
    export.clips['inbetween']=([0.],d)
    out=export.pose('inbetween')
    del export.clips['inbetween']
    return out
def panel(n):
    return np.array([sample(n,t)[0] for t in np.linspace(0,actions[n][1],12)])
def mask(k):return np.array(dan)==k
def audit():
    src,a=read('refs/sw-unsettled.glb');dst,b=read(destination)
    for field in src:
        if field not in ['animations','buffers','bufferViews','accessors']:assert dst[field]==src[field]
    assert src['bufferViews'][:8]==dst['bufferViews'][:8] and a[:533672]==b[:533672]
    assert src['accessors'][:7]==dst['accessors'][:7]
    assert set(actions)==set(export.clips)
    assert all(s['interpolation']=='LINEAR' for clip in dst['animations'] for s in clip['samplers'])
    edges=np.stack([F,np.roll(F,-1,axis=1)],axis=2).reshape(-1,2)
    assert (np.unique(np.sort(edges,1),axis=0,return_counts=True)[1]==2).all()
    adj=defaultdict(set)
    for a,b in edges:adj[a].add(b)
    seen={0};todo=[0]
    while todo:
        i=todo.pop()
        for j in adj[i]-seen:todo.append(j);seen.add(j)
    assert len(seen)==len(used)
    total=0;rows=[];links={};tests={};skinned={};max_turn=0.;min_floor=0.
    for n,(fn,d) in actions.items():
        ts,tracks=export.clips[n]
        assert set(tracks)=={(jid(n),'rotation') for n in bones}|{(jid('hips'),'translation')}
        assert abs(cliptime(n)[-1]-d)<.0001
        assert np.max(np.min(abs(cliptime(n)[:,None]-np.arange(0,d+.01)),axis=0))<.0001
        for (node,key),arr in tracks.items():
            if key=='rotation':assert np.min((arr[1:]*arr[:-1]).sum(1))>.65
        assert np.ptp(tracks[jid('root'),'rotation'],axis=0).max()==0
        angles=defaultdict(list);planes=defaultdict(list);hits=[];samples=[];err=0
        for i,t in enumerate(cliptime(n)):
            p,q=export.pose(n,i)
            assert np.max(abs(q[jid('root'),:3,3]))==0
            sk=p[unique];samples.append(sk)
            hit=intersect(sk)
            if len(hit):hits.append((float(t),contacts(sk)))
            if i in [0,len(ts)//2,len(ts)-1]:
                err=max(err,np.max(abs(sk-fn(round(float(t),3)).skin(M))[used]))
            def vec(k):return q[jid(k),:3,3]
            for k in side:
                for j,group in enumerate([['arm','fore','hand'],['leg','shin','foot']]):
                    u,v0,w=[vec(a+k) for a in group]
                    normal=unit(np.cross(v0-u,w-v0))
                    planes[j,k].append(unit(normal@q[jid(group[0]+k),:3,:3]))
                    angles[j].append(math.degrees(math.acos(np.clip(unit(v0-u)@unit(w-v0),-1,1))))
        # A knee or elbow flipping through straight would reverse the local bend plane.
        for plane in planes.values():
            dots=np.sum(np.array(plane[:-1])*plane[1:],axis=1)
            assert dots.min()>0
            max_turn=max(max_turn,np.degrees(np.arccos(np.clip(dots.min(),-1,1))))
        tt=cliptime(n)
        for time in (tt[1:]+tt[:-1])*.5:
            pts=sample(n,time)[0][unique]
            assert not len(intersect(pts))
            min_floor=min(min_floor,pts[:,2].min())
            assert min_floor>=-.015
        print(n,len(ts),'hits',hits[:8],'error',round(float(err),7),flush=True)
        assert err<.0001
        assert not hits
        x=np.array(samples)
        times=cliptime(n)
        links[n,0]=x[0];links[n,-1]=x[-1]
        total+=len(ts)
        if n=='hugs':
            for f in [12,34.5,51]:links['hugs',f]=x[np.argmin(abs(times-f))]
            skinned[n]=x
        if n in ['settled','again','notice','die']:skinned[n]=x
        slip=[]
        for k in side:
            ix=np.where(np.array([w.get('foot'+k,0)>.999 for w in M.w]))[0]
            feet=x[:,ix].copy()
            if n=='hugs':feet[:,:,1]-=np.clip((times-24)/18,0,.5)[:,None]
            contacts0=np.where(feet[:,:,2].min(axis=1)<=.010)[0]
            tracks0=np.split(contacts0,np.where(np.diff(contacts0)>1)[0]+1)
            for q in tracks0:
                if len(q)<2:continue
                delta=1000*np.linalg.norm(np.ptp(feet[q,:,:2],axis=0),axis=1).max()
                slip.append(delta)
                if n=='hugs':tests['slip'+k]=delta;print(k,times[q[0]],times[q[-1]],delta)
        low=x[:,:,2].min()*1000
        assert low>=-15 and max(slip or [0])<20
        def limits(a):
            assert min(a)>5 and max(a)<138
            return '%.1f–%.1f'%(min(a),max(a))
        rows.append('| %s | %s | %.1f | %s | %s | %s | 0 |'%(n,len(ts),abs(low) if abs(low)<.01 else low,'%.2f'%max(slip) if slip else '—',limits(angles[0]),limits(angles[1])))
    ref=g.pose('lies')[0][unique]
    errors=[]
    for a,b in [(('notice',0),None),(('notice',-1),None),(('hugs',0),None),(('hugs',-1),None),(('again',-1),None),
        (('hugs-hold',0),('hugs',34.5)),(('hugs-hold',-1),('hugs',51)),(('settles',-1),('settled',0)),
        (('open',-1),('killed',0)),(('killed',-1),('rise',0)),(('die',-1),('again',0)),
        *[((n,i),('hugs',12)) for n,i in [('hurt',0),('hurt',-1),('open',0),('settles',0),('rise',-1),('die',0)]]]:
        errors.append(1000*np.linalg.norm(links[a]-(ref if b is None else links[b]),axis=1).max())
    assert max(errors)<.05
    x=skinned['settled']
    seam=1000*np.max(np.linalg.norm(x[-1]-x[0],axis=1))
    vel=30000*np.max(np.linalg.norm(x[1]-x[0]-x[-1]+x[-2],axis=1))
    assert max(seam,vel)<.001
    x=skinned['hugs'];t=cliptime('hugs')/30
    speeds=[]
    for k in side:
        p=x[:,mask('hand'+k)].mean(1)
        for extra in (True,False):
            u=p.copy()
            if extra:u[:,1]-=np.clip((t-.8)/.6,0,.5)
            speed=np.linalg.norm(np.diff(u,axis=0),axis=1)/np.diff(t)
            i=speed.argmax()
            assert 1<=t[i] and t[i+1]<=1.2
            if extra:speeds.append('| %s | %.4f–%.4f | %.2f | %.3f |'%(k,t[i],t[i+1],speed[i],abs(p[i:i+2,1].mean())))
            print(k,'peak',extra,t[i],t[i+1],speed[i],p[i:i+2])
    def span(sec):
        p=x[np.argmin(abs(t-sec))]
        return np.linalg.norm(sum(s*p[mask('hand'+k)][-10:].mean(0) for k,s in side.items()))
    shoulder=np.ptp(skinned['notice'][:,mask('armR')][:,:10,2].mean(1))
    clearance=skinned['again'][:,:,2].min(1).max()
    start=skinned['die'][-1,:,2].min()
    return dict(mid=total-len(actions),turn=max_turn,midfloor=min_floor*1000,rows='\n'.join(rows),peaks='\n'.join(speeds),samples=total,seam=seam,vel=vel,joins=max(errors),span=span(.62),endspan=span(.94),lift=shoulder,air=clearance,die=start,**tests)
if __name__=='__main__':print(audit())
