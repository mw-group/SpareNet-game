"""Polish tangencies locally by shifting smooth patches of the bind pose."""
from rig import *
from contacts import contacts
def polish(P,F,tags,weights,crosscheck):
    selection={'run':range(16),'walk':range(25),'sad-2':range(42,69),'glad':[4,5,6,7,16,17,18,19,28,29,30,40,41,42,52,53,54],'dizzy':[6,7,8,9,10,14,15,16,17,18,19,25,26,27,38,39,54,55,56],'knead':range(5,17),'sad':[17,18,19,20,21,22,23,24,25,60,65,70],'up':range(10,17),'dodge':range(4,15),'hit':[8,9],'glad-2':[23,24,25]}
    keys=[(a,f) for a,ff in selection.items() for f in ff]
    T={k:i for i,k in enumerate(keys)}
    mats=np.array([pose(*k)@inv for k in keys])[:,:,:3,:]
    mats[:,:,:,3]*=1000
    orig=P.copy()
    joints=np.zeros((len(P),4),int);wt=np.zeros(joints.shape)
    for i,dd in enumerate(weights):
        for j,(k,v) in enumerate(dd.items()):joints[i,j]=names.index(k);wt[i,j]=v
    lobes=np.unique(np.sort(np.concatenate([F[:,[i,i-1]] for i in range(3)]),axis=1),axis=0).T
    a,b=lobes
    length=np.linalg.norm(P[a]-P[b],axis=1)
    smooth=(35/np.maximum(length,13))**1.8
    delta=np.zeros_like(P)
    def spread(v,u):
        return np.stack([np.bincount(v,k,minlength=len(P)) for k in u.T],axis=1)
    limit=np.full(len(P),11.)
    limit[np.unique(F[np.isin(tags,['nose','lip','inside','head','rim','tongue'])])]=16
    limit[np.unique(F[np.isin(tags,['eye','orbit','horn','pom','hat'])])]=0
    for iteration in range(7):
        rec=contacts(P,F,tags,weights,crosscheck,True,set(keys))
        rec=[r for r in rec if 12<r[4]<53]
        if not rec:break
        idx=np.asarray([r[:4] for r in rec])
        fr=np.asarray([T[(r[5],r[6])] for r in rec]);depth=np.array([r[4] for r in rec])
        loc=np.array([r[8] for r in rec]);normal=np.array([r[7] for r in rec])
        M=np.einsum('fvbij,fvb->fvij',mats[fr[:,None,None],joints[idx]],wt[idx])
        posed=np.einsum('fvij,fvj->fvi',M[:,:,:,:3],P[idx])+M[:,:,:,3]
        dr=posed[:,1:]-loc[:,None,:]
        B=np.maximum(np.linalg.norm(dr,axis=2),2)**-2
        B/=B.sum(1)[:,None]
        coeff=np.column_stack([np.ones(len(rec)),-B])
        grad=np.einsum('fvij,fi->fvj',M[:,:,:,:3],normal)*coeff[:,:,None]
        init=delta.copy()
        # stiffness of a smooth felt surface, plus contact constraints
        vel=0;vv=0
        for i in range(110):
            res=np.minimum(0,12.-depth+np.einsum('fvi,fvi->f',(delta-init)[idx],grad))
            force=spread(idx.ravel(),(grad*res[:,None,None]).reshape(-1,3))
            d=(delta[a]-delta[b])*smooth[:,None]
            force+=.40*(spread(a,d)-spread(b,d))+.035*delta
            vel=.88*vel+.12*force;vv=.94*vv+.06*force**2
            delta-=(.6-.005*i)*vel/(np.sqrt(vv)+.19)
            delta*=np.minimum(1,limit/np.maximum(.01,np.linalg.norm(delta,axis=1)))[:,None]
            delta[orig[:,2]<19,2]=0
        while len(crosscheck(orig+delta)) and np.max(abs(delta-init))>.01:delta=(delta+init)/2
        if len(crosscheck(orig+delta)):delta=init
        P[:]=orig+delta
    # Last millimetres of clearance on the local contact normals.
    for k in range(5):
        issues=[r for r in contacts(P,F,tags,weights,crosscheck,True,set(keys)) if r[4]>18.4]
        if not issues:break
        corr=np.zeros_like(P)
        count=np.zeros(len(P))
        for v,i,j,h,depth,act,frame,n,loc in issues:
            tri=[i,j,h]
            r=[v]+tri
            transforms=(mats[T[(act,frame)]][joints[r]]*wt[r,:,None,None]).sum(1)
            posed=np.einsum('ijk,ik->ij',transforms,np.column_stack([P[r],np.ones(4)]))
            factor=1/np.maximum(np.linalg.norm(posed[1:]-loc,axis=1),3)**2
            factors=np.r_[1.,-factor/factor.sum()]
            grad=np.einsum('vij,i->vj',transforms[:,:,:3],n)
            corr[r]+=grad*factors[:,None]*min(depth-17.2,5)
            count[r]+=abs(factors)
        corr/=np.maximum(1,count[:,None])
        blend=(spread(a,corr[b])+spread(b,corr[a]))/np.bincount(np.r_[a,b])[:,None]
        d=.73*corr+.27*blend
        d[orig[:,2]<18,2]=0
        if crosscheck(P+d):break
        P+=d
