# Ease the bound cloth around a raised thigh, with a small allowance for
# compression. No pose-specific displacement goes into the exported mesh.
def offsets(B,L):
    # Roll the facing into the left armpit. Leave room for a crossed arm.
    for j in [1055,928,1146]:B.p[j]+=vec(-1,2,-1)
    for j in [1167,1168,1191,1192,1143,1144]:B.p[j]+=vec(0,0,-3.8)
    for j in [1151,1152,1175,1176,1199,1200]:B.p[j]+=vec(0,0,1.8)
    # Pull in the top of the seat, under the belt attachment.
    L.p[[5,6,7,21,22,23],2]+=12
    L.p[[5,6,21,22],0]-=5
    L.p[[5,6,7],1]-=11
    for m in (B,L):
        m.len=np.linalg.norm(m.p[m.edges[:,0]]-m.p[m.edges[:,1]],axis=1)

def finish_fit():
    H,B,A,L=parts
    offsets(B,L)
    # Floating edge, coupled to the thigh. Use the nearest point on the
    # other panel as the tangent plane. Correct the rest influences together.
    FF=B.f[(B.tag=='quilt')&(B.p[B.f,1].min(1)<1060)]
    n=len(B.p);q=np.vstack([B.p,L.p])
    q=np.c_[q,np.ones(len(q))]
    W=np.vstack([B.W,L.W]);W0=W.copy()
    # Allowed changes on the underside of the jacket and upper leg.
    G=np.zeros_like(W)
    for j in range(1262,n):
        if q[j,2]>1:
            G[j,[1,2,30,23 if q[j,0]>0 else 19]]=1
    for v in range(49,len(L.p)):
        if L.p[v,1]>650 and L.p[v,1]<862:
            G[n+v,[1,23 if L.p[v,0]>0 else 19]]=1
    V=np.flatnonzero(G.sum(1)>0)
    E=np.vstack([B.edges,L.edges+n])
    length=np.linalg.norm(q[E[:,0],:3]-q[E[:,1],:3],axis=1)
    Z=np.where(np.isin(E,V).any(1))[0]
    E=E[Z];length=length[Z]
    allp=np.concatenate([B.pose(D),L.pose(D)],1)
    def move():
        bs=np.flatnonzero((W[V]+G[V]).sum(0))
        allp[:,V]=np.einsum('tbik,vbk->tvi',D[:,bs],W[V][:,bs,None]*q[V,None,:],optimize=True)
    active=np.arange(len(D))
    allowed=np.array([36.5 if 'roll' in k or 'fall' in k else 16.4 for k in names])
    low=np.maximum(W0-.14,0)
    high=np.minimum(W0+.14,1)
    pos=L.f.tolist();bot=FF.tolist()
    for it in range(17):
        move()
        cost=np.zeros(len(q));delta=np.zeros_like(W)
        next_ids=[];fail=[]
        if it in (8,15):active=np.arange(len(D))
        for i in active:
            p=allp[i]
            ts=BVHTree.FromPolygons(p[n:].tolist(),pos,all_triangles=True)
            skirt=BVHTree.FromPolygons(p[:n].tolist(),bot,all_triangles=True)
            hits=skirt.overlap(ts)
            if not hits:continue
            next_ids.append(i)
            faces=FF[np.unique(np.array(hits)[:,0])]
            uv=np.unique(np.vstack([faces[:,[0,0,0]],faces[:,[1,1,1]],faces[:,[2,2,2]],faces]),axis=0)
            e=np.unique(np.sort(np.vstack([faces[:,[0,1]],faces[:,[1,2]],faces[:,[0,2]]]),1),axis=0)
            worst=0
            for sel in [uv,e]:
                for y,a in zip(p[sel].mean(1),sel):
                    c,no,idx,d=ts.find_nearest(y)
                    if d<allowed[i]:continue
                    depth=sum((c[k]-y[k])*no[k] for k in range(3))
                    if depth<allowed[i]:continue
                    worst=max(worst,depth)
                    f=L.f[idx]+n
                    # Barycentric Jacobian for both surfaces
                    t=np.linalg.lstsq((p[f[:2]]-p[f[2]]).T,np.array(c)-p[f[2]],rcond=None)[0]
                    ids,bc=np.unique(a,return_counts=True)
                    ids=np.r_[ids,f];jac=np.r_[bc/len(a),-t,t.sum()-1]
                    grad=(q[ids]@(D[i].transpose(0,2,1)@np.array(no)).T)*jac[:,None]
                    free=G[ids].copy()
                    for step in range(4):
                        projected=(grad-(grad*free).sum(1,keepdims=True)/np.maximum(1,free.sum(1,keepdims=True)))*free
                        free*=~(((W[ids]<low[ids]+.0005)&(projected<0))|((W[ids]>high[ids]-.0005)&(projected>0)))
                    half=depth-allowed[i]+2.5
                    use=(projected**2).sum(1)>1
                    ww=half**2
                    delta[ids[use]]+=ww*projected[use]*half/(140+(projected**2).sum())
                    cost[ids[use]]+=ww
            if worst>0:fail.append((worst-allowed[i],i))
        active=next_ids
        w=np.clip(delta[V]/np.maximum(cost[V,None],1),-.046,.046)
        W[V]=np.clip(W[V]+w,low[V],high[V])
        W[V]/=W[V].sum(1)[:,None]
        # Project the influence changes back onto edge-length constraints.
        for it2 in range(6 if it<16 else 58):
            move()
            diff=allp[:,E[:,0]]-allp[:,E[:,1]]
            ds=np.einsum('ijk,ijk->ij',diff,diff)
            ii=np.argmax(ds,0)
            ratio=np.sqrt(ds[ii,np.arange(len(E))])/length
            if ratio.max()<1.989:break
            take=ratio>1.97
            a,b=E[take].T
            phi=D[ii[take]].transpose(0,1,3,2)@diff[ii[take],np.flatnonzero(take),:,None][:,None]
            grad=np.stack([-np.einsum('ijk,ik->ij',phi[:,:,:,0],q[a]),np.einsum('ijk,ik->ij',phi[:,:,:,0],q[b])],axis=1)
            ends=E[take]
            free=G[ends].copy()
            for _ in range(4):
                st=(grad-(grad*free).sum(2,keepdims=True)/np.maximum(1,free.sum(2,keepdims=True)))*free
                free*=~((W[ends]<.0001)&(st<0))
            gap=ratio[take]*(ratio[take]-1.964)*length[take]**2
            corr=st*(gap/(1+np.sum(st**2,(1,2))))[:,None,None]
            delta[:]=0;cost[:]=0
            np.add.at(delta,ends,corr);np.add.at(cost,ends,1)
            W[V]=np.maximum(0,W[V]+delta[V]/np.maximum(1,cost[V,None]))
            W[V]/=W[V].sum(1)[:,None]
        print('ease',it,len(fail),round(max(fail,default=(0,0))[0],2),round(ratio.max(),3),flush=True)
    for m,T in [(B,W[:n]),(L,W[n:])]:
        m.W=T
        m.w=[{rig[j]:v for j,v in enumerate(w) if v>0} for w in T]
        np.save('tmp/eased'+m.name+'.npy',T)
