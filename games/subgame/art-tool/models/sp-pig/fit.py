# Pose-space skin fitting on representative frames using linearised contact
# constraints. Rest edits and blends are regularised over the one-ring.
def fit(P,W,F,tags):
    from collections import defaultdict
    from mathutils import geometry
    B=list(rig.pose.bones);names=[b.name for b in B]
    m=len(B);n=len(P)
    ids=np.arange(n)
    labels=[set() for _ in P]
    for f,t in zip(F,tags):
        for i in f:labels[i].add(t.split('.')[0])
    # Allow only the adjacent anatomical influences
    choice=np.zeros((n,4),int);start=np.zeros((n,4))
    maxdp=np.zeros(n);lim=np.ones((n,1))*32
    for i,labs in enumerate(labels):
        x,y,z=P[i];s=key(x)
        cand=[]
        if 'leg' in labs:
            cand=['leg1'+s,'leg2'+s,'foot'+s,'hips'];maxdp[i]=11
            lim[i]=6+25*clamp((z-68)/60)
        elif 'digit' in labs or 'thumb' in labs or 'arm' in labs:
            cand=[k+s for k in (['arm2','hand','fingers','thumb'] if abs(x)>362 else ['arm1','arm2','shoulder','hand'])]
            maxdp[i]=17 if abs(x)<348 and z>348 else 6
            if abs(x)>375 or z<337:lim[i]=15
        elif 'ear' in labs:
            cand=['head','ear1'+s,'ear2'+s];maxdp[i]=17
        elif 'scarf' in labs or 'keeper' in labs or 'tab' in labs:
            cand=['neck','head','chest'];maxdp[i]=9
        elif 'coat' in labs:
            cand=['hips','spine','chest','leg1'+s] if z<430 else ['chest','neck','shoulder'+s,'spine']
            maxdp[i]=9
        elif 'face' in labs and z<869:
            if z<799:cand=['head','neck']
            maxdp[i]=min(20,max(0,(848-z)*.35))
            if abs(x)<138 and y<0:maxdp[i]=min(maxdp[i],max(0,765-z)*.35)
        elif 'curl' in labs:
            maxdp[i]=6
        row=list(W[i])
        if abs(x)<10:cand=[]
        row=(row+[k for k in cand if k not in row])[:4]
        for j,k in enumerate(row):
            choice[i,j]=names.index(k);start[i,j]=W[i].get(k,0)
        choice[i,len(row):]=choice[i,0]
    # include impacts and the extremal poses of each action
    M=[];frames=[]
    for a in bpy.data.actions:
        step=1 if a.name in ["glad","dodge","walk","hit","knead","up","run","dizzy","sad-2"] else 2 if a.name in ["dizzy","glad-2","sad-2"] else 5 if a.name in ['sad','sad-2','dizzy','glad','walk','idle','glad-2','carry'] else 4
        for f in sorted(set(range(0,int(a.frame_range[1])+1,step))|set({'sad-2':[47,52,62],'dodge':[8,10,12],'walk':[8,20],'glad':[12,28,45],'hit':[5,7],'knead':[14],'carry':[44],'idle':[48]}.get(a.name,[]))):
            pose(a.name,f)
            mat=np.array([np.array(b.matrix@b.bone.matrix_local.inverted())[:3,:] for b in B])
            mat[:,:,3]*=1000
            M.append(mat)
            frames.append((a.name,f))
    pose()
    M=np.array(M,dtype=np.float32)
    points=np.column_stack([P,np.ones(n)])
    def matpts(Q):
        return np.einsum('fnkij,nj->fnki',M[:,choice],Q)
    baseline=matpts(points)
    base=np.einsum('fnki,nk->fni',baseline,start)
    delta=baseline-base[:,:,None]
    scale=np.maximum(75,np.sqrt(np.sum(delta**2,axis=-1).mean(0)))
    sc=1/scale
    valid=choice!=choice[:,:1]
    valid[:,0]=True
    # One free parameter per non-primary bone, measured in mm
    X=np.zeros((n,6))
    src=np.array([v for v,r in enumerate(nbr) for _ in r])
    dest=np.array([j for r in nbr for j in r])
    coeff=1/(1+np.linalg.norm(P[dest]-P[src],axis=1)/23)
    def groupadd(val,index=src):
        return np.array([np.bincount(index,weights=a,minlength=n) for a in val.T]).T
    def smooth(D):
        return groupadd((D[dest]-D[src])*coeff[:,None])
    def wgt(x):
        w=start.copy();w[:,1:]+=x[:,3:]*sc[:,1:];w[:,0]=1.-w[:,1:].sum(1)
        return w
    def restrict(x):
        w1=np.clip(x[:,3:]*sc[:,1:]+start[:,1:],0,1)*valid[:,1:]
        w1/=np.maximum(1,w1.sum(1,keepdims=True))
        x[:,3:]=(w1-start[:,1:])*scale[:,1:]
        x[:,3:]=np.clip(x[:,3:],-lim,lim)
        x[:,:3]*=np.minimum(1,maxdp/(.001+np.linalg.norm(x[:,:3],axis=1)))[:,None]
        x[P[:,2]<.1,2]=0
        x[:,2]=np.maximum(x[:,2],-P[:,2])
        return x
    def evaluation(x):
        q=points.copy();q[:,:3]+=x[:,:3]
        return np.einsum('fnki,nk->fni',matpts(q),wgt(x))
    reg=np.array([.65,.65,.65,.82,.82,.82])
    constraints={}
    for epoch in range(10):
        pt=evaluation(X)
        distances=[]
        for t,verts in enumerate(pt):
            pairs,found=contacts(verts,refine=False)
            for v,f,d,l in found:
                if l<6 or l>104:continue
                distances.append(l)
                bv=tri[f]
                A,B1,D=verts[bv]
                bc=geometry.barycentric_transform(Vector(verts[v]+d),Vector(A),Vector(B1),Vector(D),Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)))
                b=np.maximum(np.array(bc),0)
                if np.isnan(b.sum()) or b.sum()<.9:continue
                b/=b.sum()
                constraints[t,v,f]=(t,[v,*bv],np.array([1,*(-b)]),np.array(d)/l,epoch)
        print('contact pass',epoch,len(distances),sum(l>20 for l in distances),round(sum(max(0,l-17)**2 for l in distances)),round(max(distances,default=0)),flush=True)
        if len(distances)==0:break
        T,I,H,U,stamp=map(np.array,zip(*constraints.values()))
        H=H[:,:,None]
        # first-order approximation of normal displacement from a weight change
        impact=baseline[T[:,None],I]
        val=np.einsum('qvi,qi->qv',base[T[:,None],I],U)
        target=-(val*H[:,:,0]).sum(1)-8
        ds=np.einsum('qvki,qi->qvk',impact[:,:,1:]-impact[:,:,:1],U)*sc[I,1:]
        rot=np.einsum('qvkij,qvk->qvij',M[T[:,None,None],choice[I],:,:3],start[I])
        dp=np.einsum('qvij,qi->qvj',rot,U)
        jac=np.concatenate([dp,ds],axis=2)*H
        jac[:,:,3:]*=valid[I,1:]
        ind=I.ravel()
        freq=np.maximum(1,np.bincount(ind,weights=H[:,:,0].ravel()**2,minlength=n))
        penalty=(8+min(56,epoch**2))*(.87**(epoch-stamp))/np.sqrt(freq[I[:,0]])
        penalty*=np.where(target>6,1.,.42)
        jacmag=(jac*jac).sum((1,2))
        bound=np.bincount(ind,weights=(jacmag[:,None]*H[:,:,0]**2*penalty[:,None]).ravel(),minlength=n)
        alpha=.75/(96+bound[:,None])
        vel=np.zeros_like(X)
        for iteration in range(82):
            err=target-np.sum(jac*X[I],axis=(1,2))
            grad=groupadd((jac*np.maximum(err*penalty,0)[:,None,None]).reshape(-1,6),ind)
            # Smooth displacement in all training poses using a low dimensional
            # sketch of the change in the skin, independent of palette order.
            if iteration==0:
                samp=np.arange(2,len(M),max(1,len(M)//8))[:8]
                rt=np.einsum('tnkij,nk->tnij',M[samp[:,None,None],choice,:,:3],start)
                dv=(baseline[samp,:,1:]-baseline[samp,:,:1])*sc[None,:,1:,None]
                jacpose=np.concatenate([rt,dv.transpose(0,1,3,2)],axis=3).transpose(1,0,2,3).reshape(n,-1,6)
            cur=np.einsum('nij,nj->ni',jacpose,X)
            grad+=np.einsum('nij,ni->nj',jacpose,smooth(cur))*1.65
            grad[:,:3]+=smooth(X[:,:3])*7
            grad-=X*reg
            vel=.61*vel+np.clip(grad*alpha,-1.9,1.9)
            new=restrict(X+vel)
            vel=new-X;X=new
    print('weight range',wgt(X).min(),np.abs(X).max(0))
    # Keep soft gradients on the bottom rim of the shoes
    return P+X[:,:3],[wt({names[b]:w for b,w in zip(row,ws) if w>1.e-5}) for row,ws in zip(choice,wgt(X))]
