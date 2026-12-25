"""Fit weights of padded sleeves to the existing shots.
Minimize changes of edge and chord lengths under linear skinning.
"""
import numpy as np,bpy
import rig
def fit(body,arm,names,s='L',decay=1):
    m=body.data
    kinds=[list(names)[t.value] for t in m.attributes['cloth'].data]
    group=['chest','arm'+s,'fore'+s,'hand'+s]
    ind=sorted(set(j for f,k in zip(m.polygons,kinds) if k in ('arm'+s,'thumb'+s) for j in f.vertices))
    ix={k:i for i,k in enumerate(ind)}
    p=np.array([m.vertices[i].co[:] for i in ind])
    w0=np.array([[sum(g.weight for g in m.vertices[i].groups if body.vertex_groups[g.group].name==n) for n in group] for i in ind])
    frozen=(w0[:,0]>.999)|(w0.sum(1)<.99)|(w0[:,3]>.997)
    w0[:,0]+=1-w0.sum(1)
    # progression from chest to upper arm to forearm to hand
    free=w0>.0001
    free[:,0]|=(w0[:,1]>.54)
    free[:,2]|=(w0[:,1]>.07)
    free[:,1]|=(w0[:,2]>.1)
    free[frozen,:]=False
    tf=[]
    for name,i in [('idle',22),('talk',1),('talk',8),('talk',20),('talk',42),('talk',55),('wave',1),('wave',8),('wave',23)]:
        rig.action(arm,name,i)
        tf.append([np.array(arm.pose.bones[b].matrix@arm.data.bones[b].matrix_local.inverted()) for b in group])
    rig.action(arm,None,1)
    tf=np.array(tf)
    positions=np.einsum('sgij,nj->sngi',tf[:,:,:3],np.column_stack((p,np.ones(len(p)))))
    def pose(w):return np.einsum('sngi,ng->sni',positions,w)
    base=pose(w0)
    d=positions-base[:,:,None,:]
    edges=np.array([(ix[e.vertices[0]],ix[e.vertices[1]]) for e in m.edges if set(e.vertices[:])<=ix.keys()])
    N=len(ind)
    adj=np.eye(N);adj[tuple(edges.T)]=1;adj[tuple(edges.T[::-1])]=1
    nxt=adj@adj>0; nxt2=nxt@adj>0
    a,b=np.where(np.triu(nxt2,1))
    length=np.linalg.norm(p[a]-p[b],axis=-1)
    coeff=(.18+.29*nxt[a,b]+.7*adj[a,b])[None,:]/(length[None,:]+.025)
    def objective(w):
        pt=pose(w)
        delta=pt[:,a]-pt[:,b]
        l=np.linalg.norm(delta,axis=2)
        dif=l-length
        grad=dif[:,:,None]*delta*(1+.66*(dif/length)**2)[:,:,None]*(coeff/l)[:,:,None]
        g=np.zeros_like(pt)
        for j in range(len(pt)):
            for i in range(3):
                g[j,:,i]=np.bincount(a,grad[j,:,i],N)-np.bincount(b,grad[j,:,i],N)
        g+=(pt-base)*3.6
        return np.einsum('sni,sngi->ng',g,d)+.20*(w-w0)
    def proj(w):
        q=np.where(free,w,-20.)
        h=np.sort(q,axis=1)[:,::-1]
        off=((h.cumsum(axis=1)-1)/np.arange(1,5)).max(axis=1,keepdims=True)
        return np.where(frozen[:,None],w0,np.maximum(q-off,0))
    w=w0.copy()
    for i in range(170):
        g=objective(w)
        w=proj(w-g*(.009 if i<50 else .005))
    w=w0+(w-w0)*decay
    # Keep loft volume on the inside and outside of the waving sleeve.
    if s=="L":
        import shape
        used=sorted(set(i for _,vi,_ in shape.F for i in vi))
        for j,r in enumerate(shape.left):
            if j not in (1,2,3,5):continue
            for k,idx in enumerate(r):
                f=np.sin(k*np.pi/5);h=ix[used.index(idx)]
                t=max(0,f)*[0,.065,.215,.17,0,.025][j]-max(0,-f)*[0,.093,.12,.084,0,.035][j]
                t=max(-w[h,1],min(t,w[h,0]))
                w[h,0]-=t;w[h,1]+=t
    pt=pose(w)
    print('change',s,np.max(abs(w-w0)),np.max(np.linalg.norm(pt-base,axis=2)),np.mean(np.linalg.norm(pt-base,axis=2)))
    for j,i in enumerate(ind):
        if frozen[j]:continue
        for h,bn in enumerate(group):
            body.vertex_groups[bn].add([i],float(w[j,h]),'REPLACE')
    rig.weights(body)
