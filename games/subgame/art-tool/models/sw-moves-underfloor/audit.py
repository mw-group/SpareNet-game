"""Read the published accessor data back. Measure the skin, not just the controls."""
from bake import *
from collections import defaultdict

def run(m,b,collisions):
    g,blob,acc=read(dest);refg,original,old=read(ref)
    for k in g.keys()-{'animations','buffers','accessors','bufferViews'}:
        assert g[k]==refg[k]
    assert g['accessors'][:13]==refg['accessors'][:13] and g['bufferViews'][:14]==refg['bufferViews'][:14]
    assert blob[:234956]==original[:234956]
    sk=g['skins'][0];joints=sk['joints']
    ordered=[g['nodes'][i]['name'] for i in joints]
    ids={n:i for i,n in enumerate(ordered)}
    bind=acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float)
    streams=[]
    for mdl in [m,b]:
        geom=next(x for x in g['meshes'] if x['name']==('body' if mdl is m else 'boards'))
        prim=geom['primitives'][0];d={k:acc(i) for k,i in prim['attributes'].items()}
        P=d['POSITION'][:,[0,2,1]]*[1,-1,1]
        choose=np.argmin(np.sum((P[None]-mdl.V[:,None])**2,2),1)
        assert abs(P[choose]-mdl.V).max()<1e-6
        W=np.zeros((len(choose),len(bones)))
        for w,j in zip(d['WEIGHTS_0'][choose].T,d['JOINTS_0'][choose].T):
            W[np.arange(len(choose)),j]+=w
        streams.append((W,np.column_stack([d['POSITION'][choose],np.ones(len(choose))])))
    assert [a['name'] for a in g['animations']]==list(lengths)
    reports={};samples={};total=0;err=0;issues=defaultdict(list)
    def eval_anim(a):
        nonlocal err,total
        n=a['name'];C={}
        for ch in a['channels']:
            s=a['samplers'][ch['sampler']]
            assert s['interpolation']=='LINEAR'
            t=acc(s['input']).ravel().astype(float)
            assert abs(t*30-keys(n)).max()<1.e-5
            key=ch['target']
            C[key['node'],key['path']]=acc(s['output']).astype(float)
        assert len(C)==68
        listen=refg['animations'][0]
        if n in ['notice','clutch','open']:
            for ch in listen['channels']:
                sm=listen['samplers'][ch['sampler']]
                target=ch['target']
                assert np.array_equal(old(sm['output'])[0],C[target['node'],target['path']][0])
        loc=np.array([C[i,'translation'] for i in joints])
        rot=np.array([C[i,'rotation'] for i in joints])
        assert np.isfinite(loc).all() and abs(np.linalg.norm(rot,axis=2)-1).max()<1e-6
        assert (rot[:,:-1]*rot[:,1:]).sum(2).min()>0
        assert abs(loc[0]).max()==0 and abs(rot[0]-rot[0,0]).max()==0
        t=np.array(keys(n),float)
        # Also exercise the player's spherical interpolation between keys.
        T=np.unique(np.r_[t,np.arange(0,t[-1],.125 if n=='notice' else .25),np.linspace(0,t[-1],12)])
        lo=np.clip(np.searchsorted(t,T)-1,0,len(t)-2);hi=lo+1
        u=(T-t[lo])/(t[hi]-t[lo])
        q0=rot[:,lo];q1=rot[:,hi]
        angle=np.arccos(np.clip(np.sum(q0*q1,2),-1,1)).clip(1e-8,None)
        q=(q0*np.sin((1-u)*angle)[:,:,None]+q1*np.sin(u*angle)[:,:,None])/np.sin(angle)[:,:,None]
        x,y,z,w=(q/np.linalg.norm(q,axis=2,keepdims=True)).transpose(2,0,1)
        mat=np.zeros((34,len(T),4,4));mat[:,:,3,3]=1
        mat[:,:,:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
         [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
         [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]).transpose(2,3,0,1)
        mat[:,:,:3,3]=loc[:,lo]+u[None,:,None]*(loc[:,hi]-loc[:,lo])
        for i,name in enumerate(ordered):
            node=g['nodes'][joints[i]]
            mat[i,:,:3,:3]*=node.get('scale',[1]*3)
            parent=bones[name][0]
            if parent:mat[i]=mat[ids[parent]]@mat[i]
        def point(n):return mat[ids[n],:,:3,3]
        flex=[]
        for k in sides:
            d=point('fore'+k)-point('arm'+k);e=point('hand'+k)-point('fore'+k)
            assert abs(np.linalg.norm(d,axis=1)+np.linalg.norm(e,axis=1)-1).max()<.00003
            flex.extend(np.degrees(np.arccos(np.clip((d*e).sum(1)/np.linalg.norm(d,axis=1)/np.linalg.norm(e,axis=1),-1,1))))
        motion=mat.transpose(1,0,2,3)@bind
        bodies=[];planks=[]
        for x,skin in zip(T,motion):
            total+=1
            def skin_mesh(W,V):
                M=(W@skin[:,:3].reshape(34,12)).reshape(-1,3,4)
                return np.einsum('ijk,ik->ij',M,V)[:,[0,2,1]]*[1,-1,1]
            P,Q=[skin_mesh(*s) for s in streams]
            bodies.append(P);planks.append(Q)
            if x in t:
                f=moves[n](x)
                err=max(err,abs(P-f.positions(m)).max(),abs(Q-f.positions(b)).max())
            for pair in collisions(P,Q):issues[(n,pair)].append(float(x))
        P=np.array(bodies);Q=np.array(planks)
        samples[n]=T,np.concatenate((P,Q),1)
        r=P[(P[:,:,1]<-.65)|(abs(P[:,:,0])>.86)]
        h=None if not len(r) else float(r[:,2].min())
        wrist_max=0
        for k in sides:
            fore=point('hand'+k)-point('fore'+k)
            axis=-motion[:,ids['hand'+k],:3,1]
            a=(axis*fore).sum(1)/(np.linalg.norm(axis,axis=1)*np.linalg.norm(fore,axis=1))
            wrist_max=max(wrist_max,np.degrees(np.arccos(a.clip(-1,1))).max())
        reports[n]=[len(t),len(T),min(flex),max(flex),h,wrist_max]
        print(n,reports[n])
        if n=='clutch':
            for k in sides:
                H=P[:,np.array(m.reg)=='hand'+k]
                tips=H[:,-80:].reshape(len(T),5,16,3)[:,:,-4:].mean(2)
                v=np.linalg.norm(np.diff(tips,axis=0),axis=2)*30/np.diff(T)[:,None]
                i,j=np.unravel_index(v.argmax(),v.shape)
                top=H.reshape(len(T),-1,3)
                vs=np.linalg.norm(np.diff(top,axis=0),axis=2)*30/np.diff(T)[:,None]
                l,r=np.unravel_index(vs.argmax(),vs.shape)
                grip=tips[T==25.5,2].ravel()
                print('tip',k,T[i],T[i+1],v.max(),'skin',T[l],vs.max(),'grip',grip)
                reports['strike'+k]=[T[i],T[i+1],v.max(),*grip,T[l],T[l+1],vs.max(),tips[T==23,2,0].item()]
            for x in [9,18,21,22.5,23,25.5,48,79.5]:
                R=Q[T==x][0]
                print(x,[(pl,round(float(R[np.array(b.reg)==pl,2].max()),4)) for pl in ('left','board','right')])
        if n in ('open','killed'):
            flat=T>=16.5 if n=='open' else T>=0
            reports['min'+n]=P[flat,:,2].min()
        if n=='killed':
            # Floor-parallel motion of each settled foot before & after the kick.
            slips=[]
            for k in sides:
                pts=P[:,['foot'+k in w for w in m.W],:2]
                for ts in [T<=17,T>=39]:
                    slips.append(np.linalg.norm(pts[ts]-pts[ts][0],axis=2).max())
            reports['slip']=max(slips)
        if n=='notice':
            hand=P[:,np.array(m.reg)=='handL']
            tips=hand[:,-80:].reshape(len(T),5,16,3)[:,1:,-4:,2].max(2)
            reports['tips']=[float(T[np.argmax(z<=0)]/30) for z in tips.T]
        if n=='clutch':
            reports['warning']=np.linalg.norm(Q[(T>=18)&(T<=21)]-Q[T==18],axis=2).max()
            reports['gripStill']=np.linalg.norm(P[(T>=25.5)&(T<=28.5)]-P[T==25.5],axis=2).max()
        if n=='die':
            print('die height',P[-1,:,2].max(),Q[-1,:,2].max())
    for a in g['animations']:eval_anim(a)
    def frame(n,x):
        T,P=samples[n];return P[T==x][0]
    pairs=[('notice',0,'notice',18),('notice',0,'clutch',0),('notice',0,'clutch',81),('clutch',25.5,'clutch-hold',0),
           ('clutch',48,'clutch-hold',30),('clutch',48,'hurt',0),('clutch',48,'die',0),('notice',0,'hurt',13.5),
           ('notice',0,'open',0),('open',66,'killed',0),('killed',48,'rise',0),('notice',0,'rise',30)]
    seam=max(np.linalg.norm(frame(n,x)-frame(o,y),axis=1).max() for n,x,o,y in pairs)
    stop=max(np.linalg.norm(P[i]-P[j],axis=1).max()/(T[1]-T[0])*30 for n,(T,P) in samples.items() if n in ('notice','clutch') for i,j in [(0,1),(-1,-2)])
    print('max skin error',err,'total',total,'max join delta',seam,'loop seam speed',stop)
    for k,t in issues.items():print('intersection',k,t[:35])
    np.savez("tmp/samples.npz",**{n:P[np.searchsorted(T,np.linspace(0,T[-1],12))] for n,(T,P) in samples.items()})
    reports.update(error=err,total=total,join=seam,seamspeed=stop,hits=sum(map(len,issues.values())))
    with open('tmp/report.json','w') as file:json.dump(reports,file,indent=2)
    assert err<.00003 and seam<.00001 and stop<.0001
    return reports
