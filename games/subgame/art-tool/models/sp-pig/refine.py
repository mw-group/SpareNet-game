# Final, conservative projection for isolated over-limit contacts on fast
# keys. Only a small adjustment to the previously fitted skin is permitted.
def refine(P,W,finish=False,trim=False):
    from mathutils.geometry import barycentric_transform
    bones=list(rig.pose.bones);names=[b.name for b in bones]
    data=[];samples=[]
    rows=[list(w) for w in W]
    for a in bpy.data.actions:
        for f in range(int(a.frame_range[1])+1):
            pose(a.name,f)
            ma=np.array([np.array(b.matrix@b.bone.matrix_local.inverted())[:3,:] for b in bones])
            ma[:,:,3]*=1000
            data.append(ma)
            samples.append((a.name,f))
    pose()
    M=np.array(data)
    n=len(P)
    order=np.zeros((n,4),int);w0=np.zeros((n,4));wlim=np.ones((n,4))*.085;plim=np.ones(n)*5
    for i,r in enumerate(rows):
        x,y,z=P[i]
        if z>900 and abs(x)<260 or 753<z<880 and abs(x)<132 and y<0:plim[i]=0
        if z<90:wlim[i]*=.43
        for k in nbr[i]:
            for j in rows[k]:
                if j not in r and len(r)<4 and j in W[k] and W[k][j]>.02:r.append(j)
        for l,j in enumerate(r):
            order[i,l]=names.index(j);w0[i,l]=W[i].get(j,0)
        wlim[i,len(r):]=0
    low=np.maximum(0,w0-wlim);hi=np.minimum(1,w0+wlim)
    w=w0.copy();p=P.copy()
    focus=set()
    finalscore=1.e9;best=None
    for epoch in range(25 if finish else 15):
        full=epoch in ((0,6,12,18,24) if finish else (0,7,14))
        check=range(len(M)) if full else sorted(focus)
        pp=np.column_stack((p,np.ones(n)))
        hits=[];count=defaultdict(int)
        for t in check:
            mat=M[t]
            q=np.einsum('vk,vkij,vj->vi',w,mat[order],pp)
            pairs,found=contacts(q)
            for v,b,d,l in found:
                if l<(16.0 if finish else 15.3):continue
                if l>19.8:count[samples[t][0]]+=1
                focus.add(t)
                inds=tri[b];bc=barycentric_transform(Vector(q[v]+d),*map(Vector,q[inds]),Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)))
                if not np.isfinite(np.array(bc)).all():continue
                bc=np.maximum(0.,np.array(bc));bc/=bc.sum()
                hits.append((l,t,[v,*inds],np.array([1,*-bc]),np.array(d)/l))
        hits.sort(key=lambda k:-k[0])
        if hits:
            l,t,i,h,d=hits[0];print('limit',epoch,len(check),len(hits),round(l,1),dict(count),samples[t],i,flush=True)
        if trim and full:
            print('remaining',[(samples[t],round(l,2),ii) for l,t,ii,b,d in hits if l>=19.8],flush=True)
        if full:
            score=sum((max(l-19.85,0))**2 for l,*_ in hits)
            if score<finalscore:finalscore=score;best=p.copy(),w.copy()
            if score<.0001:break
        if epoch==(24 if finish else 14):break
        dt=np.zeros((n,4));dp=np.zeros_like(P);use=np.zeros(n)
        for l,t,ii,b,d in hits:
            if l<(19.65 if trim else 18.65 if finish else 16.5):continue
            if trim:b=b*np.array([1,.45,.45,.45])
            a=np.array(ii)
            ma=M[t,order[a]]
            proj=np.einsum('vkij,vj,i->vk',ma,pp[a],d)
            grad=b[:,None]*proj
            ok=hi[a]>low[a]
            for loop in range(4):
                dg=(grad-(grad*ok).sum(1,keepdims=True)/np.maximum(1,ok.sum(1,keepdims=True)))*ok
                ok&=((w[a]>low[a]+.00001)|(dg>0))&((w[a]<hi[a]-.00001)|(dg<0))
            g=np.einsum('vkiq,vk,i,v->vq',ma[:,:,:,:3],w[a],d,b)
            g[plim[a]==0]=0;g[P[a,2]<.1,2]=0
            u=dg/(105 if trim else 145)
            mag=(g*g).sum()+(u*u).sum()
            step=min(5 if trim else 7,max(0,l-(17.7 if trim else 14.5))/max(.05,mag))
            intensity=np.abs(b)*np.maximum(.1,l-16)
            dp[a]+=g*step*intensity[:,None]
            dt[a]+=u*step/(105 if trim else 145)*intensity[:,None]
            use[a]+=intensity
        seen=np.nonzero(use>0)[0]
        dp/=np.maximum(.1,use[:,None]);dt/=np.maximum(.1,use[:,None])
        spread=np.zeros_like(dp);ds=np.zeros_like(use)
        for i in seen:
            spread[nbr[i]]+=dp[i];ds[nbr[i]]+=1
        dp+=(0. if trim else .25)*spread/np.maximum(1,ds[:,None])
        p+=dp*(.58 if trim else .42 if finish else .82)
        p=P+(p-P)*np.minimum(1,plim/(np.linalg.norm(p-P,axis=1)+.00001))[:,None]
        p[:,2]=np.maximum(0,p[:,2]);p[P[:,2]<.05,2]=0
        w=np.clip(w+dt*(.81 if trim else .58 if finish else .96),low,hi)
        for _ in range(5):
            residue=1-w.sum(1,keepdims=True)
            free=np.where(residue>0,w<hi,w>low)
            w=np.clip(w+free*residue/np.maximum(1,free.sum(1,keepdims=True)),low,hi)
    p,w=best
    return p,[wt(dict(zip(r,ww))) for r,ww in zip(rows,w)]
