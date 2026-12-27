# Pinch adjustments at the underarms. The adjustments are in mm in bind
# space and in fractions of the arm influence. Preserve the sewn edges.
def settle(m,D):
    shift={1060:.032,1061:.031,1077:.021,1078:.012,1076:.009,997:.027,986:.014,1002:.018,990:.015,1091:.021,1103:.037,1129:.016}
    for k in [1162,1186,1187]:m.p[k,0]+=4.4
    for k in [1199,1175,1174,1149]:m.p[k,0]-=4.3
    for k in [1171,1195,1196]:m.p[k,0]-=5
    m.p[[984,996,997]]+=[3.7,-.6,4.1]
    m.p[[1071,1072,1083]]+=[-2.,-.4,1.7]
    m.p[990]+=[0,-3.1,1.8]
    m.p[[1185,1186]]+=[2,0,-1]
    m.p[1103,2]+=1.2
    m.p[1002,2]+=3
    m.p[1129,1]+=1.5
    m.p[1091,2]+=2
    V=np.arange(921,1238)
    delta=np.zeros(len(m.p));delta[list(shift)]=list(shift.values())
    arm=np.where(m.p[:,0]>0,rig.index('armL'),rig.index('armR'))
    cap=m.W[np.arange(len(m.p)),arm]
    cost=np.zeros(len(m.p))
    cost[V]=1.;cost[list(shift)]=.067
    cost[cap<=0]=0
    p=m.pose(D)
    X=np.c_[m.p,np.ones(len(m.p))]
    E=m.edges[np.any(cost[m.edges]>0,1)]
    length=np.linalg.norm(m.p[E[:,0]]-m.p[E[:,1]],axis=1)
    H=np.zeros_like(p)
    for b in np.unique(arm):
        take=np.where(arm==b)[0]
        H[:,take]=np.einsum('tij,vj->tvi',D[:,3]-D[:,b],X[take],optimize=True)
    for step in range(100):
        a,c=E.T
        # Only revisit edges with an influence change.
        if step==0:active=np.arange(len(E))
        a,c=E[active].T
        dif=p[:,a]-p[:,c]+H[:,a]*delta[a,None]-H[:,c]*delta[c,None]
        r2=np.einsum('ijk,ijk->ij',dif,dif)
        t=np.argmax(r2,0)
        lens=np.sqrt(r2[t,np.arange(len(t))])
        r=lens/length[active]
        if np.max(r)<1.995:break
        J=np.flatnonzero(r>1.982)
        t=t[J];a=a[J];c=c[J]
        normals=dif[t,J]/lens[J,None]
        g1=(normals*H[t,a]).sum(1);g2=-(normals*H[t,c]).sum(1)
        d1=g1*cost[a];d2=g2*cost[c]
        d1[(d1>0)&(delta[a]<=-m.W[a,3]+.0001)]=0
        d2[(d2>0)&(delta[c]<=-m.W[c,3]+.0001)]=0
        frac=(lens[J]-1.98*length[active[J]])/(g1*d1+g2*d2+.1)
        count=np.zeros_like(delta);corr=count.copy()
        np.add.at(corr,a,-d1*frac);np.add.at(corr,c,-d2*frac)
        np.add.at(count,a,1);np.add.at(count,c,1)
        delta=np.clip(delta+corr/np.maximum(count,1),-m.W[:,3],cap)
        active=np.flatnonzero(np.any(count[E]>0,1))
    m.W[:,3]+=delta
    m.W[np.arange(len(m.p)),arm]-=delta
    m.len=np.linalg.norm(m.p[m.edges[:,0]]-m.p[m.edges[:,1]],axis=1)
    print('tuck',step,[(k,round(float(t),5)) for k,t in enumerate(delta) if abs(t)>.002])
settle(parts[1],D)
# Ease the turned hem over the original trouser seat and outer thigh.
parts[1].p[1344]+=[.28,0,-.76]
parts[1].p[1460]+=[.97,.26,0]
