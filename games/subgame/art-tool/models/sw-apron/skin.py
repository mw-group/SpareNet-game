from tailor import *
def edges(m):
    return np.unique(np.sort(np.vstack([m.f[:,[k,k-1]]for k in range(3)]),axis=1),axis=0)
def constrain(m,D):
    # upper bound on length for all edges over the full motion library
    p,w=m.p,m.w;E=edges(m)
    a,b=E.T
    lengths=np.linalg.norm(p[a]-p[b],axis=1)
    if m.name=='apron-head':
        ids=np.unique(m.f[np.isin(m.tags,['face','nape1','nape2'])])
        for i in ids:
            x,y,z=p[i]
            t=clamp((z-1480+max(-y,0)*.14)/94)
            w[i]*=0;w[i,5]=t;w[i,4]=1-t
    prior=w.copy()
    for iteration in range(850):
        if iteration%33==0:
            P=transform(D,p,w)
            r=np.linalg.norm(P[:,b]-P[:,a],axis=-1)/lengths
            if r.max()<1.98:break
            group=np.where(r.max(0)>1.85)[0]
            selected=np.unique(r[:,group].argmax(0))
            small=D[selected,:,:3,:]
            # this set is cheap to evaluate, then exhaustively re-check
        P=transform(small,p,w)
        delta=P[:,b]-P[:,a]
        r2=(delta*delta).sum(2)/lengths**2
        ix=np.flatnonzero(r2.max(0)>1.90**2)
        if len(ix)==0:continue
        f=r2[:,ix].argmax(0)
        x,y=a[ix],b[ix]
        q=delta[f,ix];base=w[y]-w[x]
        axes=small[f,:,:3,:3]@((p[x]+p[y])*.5)[:,None,:,None]
        axis=axes[:,:,:,0]+small[f,:,:3,3]
        u=(base[:,:,None]*axis).sum(1)
        step=((q*q).sum(1)-(lengths[ix]*1.86)**2)/np.maximum(1e-8,2*(q*u).sum(1))
        d=np.zeros_like(w)
        diff=np.clip(step*.60,.0,.48)[:,None]*base
        np.add.at(d,x,diff);np.add.at(d,y,-diff)
        w+=d/np.maximum(np.bincount(np.r_[x,y],minlength=len(w)),1)[:,None]
        np.put_along_axis(w,np.argsort(w,axis=1)[:,:-4],0,axis=1)
        w[:]=w/w.sum(1)[:,None]
    w[w<.00002]=0
    w[:]=w/w.sum(1)[:,None]
    P=transform(D,p,w)
    r=np.linalg.norm(P[:,b]-P[:,a],axis=-1)/lengths
    worst=r.max(1)
    print(m.name,'max stretch',worst.max(),'after',iteration,'worst',E[r.max(0).argmax()],'weights changed',np.sum(abs(w-prior).max(1)>.002))
    return P,worst
