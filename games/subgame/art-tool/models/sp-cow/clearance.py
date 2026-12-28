"""Soft contact constraints for the more extreme motions.
Compare supporting planes on cross sections of neighbouring limbs."""
from rig import *
def refine(P,F,tags,weights,crosscheck):
    mlist=[(n,t) for n,a in acts.items() if n!='carry-run' for t in range(0,frames(a),max(2,frames(a)//8))]
    for s,k in [('up',[11,12,13,14]),('sad',[16,17,20,21,22,23,58,65,70,71]),('run',[1,3,6,11,13]),('sad-2',[26,27,49,57,63]),('dodge',[7,9,10,11]),('glad',[6,18,29,41]),('knead',[7,9,11,14]),('walk',[4,7,8,17,19,20])]:
        mlist.extend((s,i) for i in k)
    sel=list(dict.fromkeys(mlist))
    sel+= [p for p in [('sad-2',i) for i in range(45,68,2)]+[('dizzy',i) for i in [6,7,18,19,25,26,39,43,54]]+[('run',i) for i in range(16)]+[('hit',9),('glad',17),('glad',30),('glad',53),('up',0),('throw',3),('sad',42),('sad',46)] if p not in sel]
    sel+= [p for p in [('knead',i) for i in range(6,16)]+[('sad-2',i) for i in range(43,69)]+[('up',i) for i in range(10,17)]+[('glad',i) for i in [5,16,19,29,40,41,43,54]]+[('dodge',i) for i in range(4,14)]+[('dizzy',i) for i in [15,24,28,55,56]]+[('sad',24),('sad',69),('glad-2',25)] if p not in sel]
    m=(np.array([pose(k,i) for k,i in sel])@inv)[:,:,:3,:]
    m[:,:,:,3]*=1000
    def ids(*ts):return np.unique(F[np.isin(tags,ts)])
    def pick(v,sel):return v[sel[v]]
    x,y,z=P.T;ax=abs(x);verts=ids('arm','leg','sole','thumb','palm','finger','coat','tail','scarf','keeper','end')
    active=set(verts);arm=set(ids('arm','thumb','palm','finger'));leg=set(ids('leg','sole'))
    p=P
    bones=np.zeros((len(P),4),int)
    start=np.zeros(bones.shape,float)
    limit=np.zeros(len(P))
    for i,d in enumerate(weights):
        s='.L' if x[i]>0 else '.R'
        extras=[]
        if i in leg:
            extras=['leg1'+s,'leg2'+s,'foot'+s,'hips']
            limit[i]=.4 if z[i]>80 else (.24 if z[i]>32 else .105)
            if ax[i]<15:limit[i]=0
        elif i in arm:
            extras=['arm2'+s,'hand'+s,'arm1'+s,'shoulder'+s] if ax[i]>225 else ['shoulder'+s,'arm1'+s,'chest','neck']
            limit[i]=.29 if ax[i]>300 else .12 if ax[i]>175 else .15
        elif 'tail1' in d:extras=['hips','spine'];limit[i]=.56
        elif i in active and z[i]<400:
            extras=['hips','spine','leg1'+s];limit[i]=.2
        for j,k in enumerate(dict.fromkeys(list(d.keys())+extras)):
            if j>=4:break
            bones[i,j]=names.index(k);start[i,j]=d.get(k,0.)
    ptran=np.einsum('fvbij,vj->fvbi',m[:,bones],np.column_stack([p,np.ones(len(p))]))
    base=np.einsum('fvbi,vb->fvi',ptran,start)
    ptran-=base[:,:,None,:]
    mid=ids('head','ear','lip','nose','rim','orbit')
    chest=ids('coat')
    neck=ids('scarf','end')
    ta=ids('tail')
    sets={}
    for side in [-1,1]:
        arm_ids=pick(ids('arm','thumb','palm','finger'),x*side>0)
        q=.667*(ax-356)-.174*(y+32)-.725*(z-360)
        arms=[pick(arm_ids,(q>=lo)&(q<hi)) for lo,hi in [(-181,-100),(-100,-35),(-35,18),(18,74),(74,150)]]
        leg_ids=pick(ids('leg','sole'),x*side>0)
        legs=[pick(leg_ids,(z<106)&(y>=lo)&(y<hi)) for lo,hi in [(-200,-106),(-106,-31),(-31,130)]]
        legs+=[pick(leg_ids,(z>=106)&(z<184))]
        sets[side]=arms,legs
    constraints=[]
    def support(g,h,d1,d2,target=11):
        # normals between moving local centers
        a,b=base[:,g],base[:,h]
        ctr=a.mean(1)-b.mean(1)
        dist=np.linalg.norm(ctr,axis=1)
        ii=np.flatnonzero(dist<d1+d2+15)
        if not len(ii):return
        n=ctr[ii]/dist[ii,None]
        ma=np.einsum('fvj,fj->fv',a[ii],n)
        mb=np.einsum('fvj,fj->fv',b[ii],n)
        high=mb.argmax(1);low=ma.argmin(1)
        
        jj,kk=np.where((mb.max(1)[:,None]-ma)>target)
        v,w=g[kk],h[high[jj]]
        jj2,kk2=np.where((mb-ma.min(1)[:,None])>target)
        v=np.r_[v,g[low[jj2]]];w=np.r_[w,h[kk2]]
        jj=np.r_[jj,jj2]
        s=(np.linalg.norm(P[v]-P[w],axis=1)>90)&((limit[v]+limit[w])>0)
        if np.any(s):constraints.append((ii[jj[s]],v[s],w[s],n[jj[s]],np.full(s.sum(),target)))
    for s,(arms,legs) in sets.items():
        for i,g in enumerate(arms):
            for h in legs:support(g,h,92,129,11)
            if i>0:
                support(g,pick(mid,(ax>276)&(x*s>0)),98,152)
                support(g,pick(mid,(z<900)&(y<-205)),95,226)
                support(g,pick(mid,(ax>182)&(ax<310)&(z<974)&(x*s>0)),95,237)
            if i<=2:
                support(g,pick(neck,(z>552)&(s*x>80)),85,161,12)
                support(g,pick(chest,(z<446)&(z>=298)&(s*x>73)),79,176,11)
        for g in legs[:3]:
            support(g,pick(ta,z<242),117,127)
            support(g,pick(chest,(s*x>=0)&(z>=328)&(z<445)),119,196,26)
    for g,h in zip(sets[1][1],sets[-1][1]):support(g,h,121,121,10)
    fr,va,vb,n,bias=[np.concatenate(q) for q in zip(*constraints)]
    gap=np.einsum('ki,ki->k',base[fr,va]-base[fr,vb],n)+bias
    print('clearance constraints',len(gap),gap.min())
    # Reduce leverage for distorted support pairs
    coeff=np.minimum(1,48/np.maximum(-gap,1.))
    da=np.einsum('kbi,ki->kb',ptran[fr,va],n)
    db=np.einsum('kbi,ki->kb',ptran[fr,vb],n)
    tris=F[np.isin(tags,['leg','sole','arm','thumb','palm','finger','coat','tail','scarf','keeper'])]
    a,b=np.unique(np.sort(np.concatenate([tris[:,[i,i-1]] for i in range(3)]),axis=1),axis=0).T
    # differential regularizer using the pose-averaged edge displacement metric
    mw=len(sel)
    J=ptran.transpose(1,2,0,3).reshape(len(P),4,-1)/np.sqrt(mw)
    H=np.einsum('ikf,ilf->ikl',J,J)
    B=np.einsum('ikf,ilf->ikl',J[a],J[b])
    zeta=(39/np.maximum(19,np.linalg.norm(P[a]-P[b],axis=1)))**1.5
    A=H*(.083+np.bincount(np.r_[a,b],np.tile(zeta,2),minlength=len(P)))[:,None,None]
    B*=zeta[:,None,None]
    def scatter(ix,xx):
        return np.stack([np.bincount(ix,d,minlength=len(P)) for d in xx.T],axis=1)
    w=start.copy();vel=0;vv=0
    def simplex(w):
        seq=np.sort(w,axis=1)[:,::-1]
        delta=(np.cumsum(seq,axis=1)-1)/np.arange(1,5)
        return np.maximum(w-delta.max(1)[:,None],0)
    for it in range(92):
        d=w-start
        residual=np.minimum(0,gap+(d[va]*da-d[vb]*db).sum(1))
        g=coeff*residual*.29
        out=scatter(va,g[:,None]*da)-scatter(vb,g[:,None]*db)
        out+=np.einsum('ijk,ik->ij',A,d)-scatter(a,np.einsum('ijk,ik->ij',B,d[b]))-scatter(b,np.einsum('ikj,ik->ij',B,d[a]))+140*d
        out-=(w*out).sum(1)[:,None]
        vel=.83*vel+.17*out;vv=.94*vv+.06*out*out
        w=simplex(w-(.012-.00011*it)*vel/(np.sqrt(vv)+13))
        d=w-start;w=start+d*np.minimum(1,limit/np.maximum(abs(d).max(1),1e-6))[:,None]
    print('clearance RMS',np.sqrt((gap**2).mean()),np.sqrt((residual**2).mean()))
    for i in np.flatnonzero(limit>0):
        w[i,w[i]<.003]=0;w[i]/=w[i].sum()
        weights[i]={names[j]:k for j,k in zip(bones[i],w[i]) if k>0}

    # Re-evaluate the volumes and relax the remaining contacts in pose space.
    from contacts import contacts
    Frames={key:i for i,key in enumerate(sel)}
    anchor=w.copy()
    for step in range(4):
        records=contacts(P,F,tags,weights,crosscheck,True,set(sel))
        records=[r for r in records if r[4]>11]
        if not records:break
        fr=np.array([Frames[a,f] for *_,a,f,n,l in records])
        va,vb,vc,vd=np.array([r[:4] for r in records]).T
        n=np.array([r[7] for r in records])
        depth=np.array([r[4] for r in records])
        loc=np.array([r[8] for r in records])
        initial=w.copy()
        ids=np.stack([va,vb,vc,vd],1)
        shifted=base[fr[:,None],ids]+np.einsum('vlji,vlj->vli',ptran[fr[:,None],ids],initial[ids])
        targ=shifted[:,1:]-loc[:,None]
        lengths=np.maximum(np.linalg.norm(targ,axis=2),3)
        factor=1/lengths**2
        co=np.column_stack([np.ones(len(n)),-factor/factor.sum(1,keepdims=True)])
        vel=0;vv=0
        dc=np.einsum('kvbi,ki->kvb',ptran[fr[:,None],ids],n)*co[:,:,None]
        for it in range(80):
            d=w-anchor
            gap=np.einsum('kvb,kvb->k',(w-initial)[ids],dc)-np.minimum(depth,46)+10
            g=np.minimum(0,gap)*5.3
            out=scatter(ids.ravel(),(g[:,None,None]*dc).reshape(-1,4))
            out+=np.einsum('ijk,ik->ij',A,d)-scatter(a,np.einsum('ijk,ik->ij',B,d[b]))-scatter(b,np.einsum('ikj,ik->ij',B,d[a]))+115*d
            out-=(w*out).sum(1)[:,None]
            vel=.84*vel+.16*out;vv=.93*vv+.07*out*out
            w=simplex(w-(.008-.000094*it)*vel/(np.sqrt(vv)+9))
            d=w-anchor;w=anchor+d*np.minimum(1,limit*1.28/np.maximum(abs(d).max(1),1e-6))[:,None]
        for i in np.flatnonzero(limit>0):
            w[i,w[i]<.003]=0;w[i]/=w[i].sum()
            weights[i]={names[j]:k for j,k in zip(bones[i],w[i]) if k>0}
    # Fair the envelope in bind space. This is a final adjustment to the
    # sculpt itself, so adjacent hands, hooves and cheeks have clearance.
    orig=P.copy()
    ia,ib=np.unique(np.sort(np.concatenate([F[:,[i,i-1]] for i in range(3)]),axis=1),axis=0).T
    dl=np.linalg.norm(P[ia]-P[ib],axis=1)
    smooth=(35/np.maximum(dl,16))**1.6
    movable=np.zeros(len(P))
    for label,cap in [('arm',13),('ear',18),('palm',14),('finger',11),('thumb',12),('tail',18),('leg',13),('sole',12),('coat',10),('scarf',6),('head',7)]:
        movable[np.unique(F[tags==label])]=cap
    movable[np.unique(F[np.isin(tags,['orbit','rim','lip','horn'])])]=0
    movable[P[:,2]<4]=2
    def spread(v,vals):
        return np.stack([np.bincount(v,d,minlength=len(P)) for d in vals.T],axis=1)
    for step in range(4):
        records=contacts(P,F,tags,weights,crosscheck,True,set(sel))
        records=[r for r in records if 10<r[4]<65]
        if not records:break
        fr=np.array([Frames[a,f] for *_,a,f,n,l in records])
        ids=np.array([r[:4] for r in records])
        normal=np.array([r[7] for r in records])
        depth=np.array([r[4] for r in records])
        loc=np.array([r[8] for r in records])
        M=np.einsum('kvbij,kvb->kvij',m[fr[:,None,None],bones[ids]],w[ids])
        posed=np.einsum('kvij,kvj->kvi',M[:,:,:,:3],P[ids])+M[:,:,:,3]
        lengths=np.maximum(np.linalg.norm(posed[:,1:]-loc[:,None],axis=2),3)
        factor=1/lengths**2
        co=np.column_stack([np.ones(len(normal)),-factor/factor.sum(1,keepdims=True)])
        dc=np.einsum('kvij,ki->kvj',M[:,:,:,:3],normal)*co[:,:,None]
        shift=P-orig
        start=shift.copy();vel=0;vv=0
        for it in range(100):
            gap=np.einsum('kvb,kvb->k',(shift-start)[ids],dc)-depth+9
            out=spread(ids.ravel(),(np.minimum(gap,0)[:,None,None]*dc).reshape(-1,3))
            diff=(shift[ia]-shift[ib])*smooth[:,None]
            out+=1.65*(spread(ia,diff)-spread(ib,diff))+.16*shift
            vel=.81*vel+.19*out;vv=.94*vv+.06*out*out
            shift-=(.95-.009*it)*vel/(np.sqrt(vv)+1.5)
            shift*=np.minimum(1,movable/np.maximum(np.linalg.norm(shift,axis=1),.01))[:,None]
            shift[orig[:,2]<=18,2]=0
        P[:]=orig+shift
