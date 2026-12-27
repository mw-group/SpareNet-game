# Tailor the fold to the actual animation library. This solves only static
# weights, no secondary animation is added. Keep a little ease at each edge.
def drape():
    head,m,arm,leg=parts
    vv=np.where((m.p[:,1]<1110)&(m.p[:,2]>-1))[0]
    mask=np.zeros(len(m.p),bool);mask[vv]=1
    ff=m.f[(m.tag=='quilt')&np.any(mask[m.f],1)]
    sub=leg.f[leg.p[leg.f,1].max(1)>648].tolist()
    E=m.edges[mask[m.edges].any(1)]
    Z=np.linalg.norm(m.p[E[:,0]]-m.p[E[:,1]],axis=1)
    W=m.W.copy()
    start=W.copy()
    q=np.c_[m.p,np.ones(len(m.p))]
    # Preserve the local four-influence palette of each vertex.
    palette=np.argsort(-W,axis=1)[:,:4]
    for j in vv:
        n='legL' if m.p[j,0]>0 else 'legR'
        palette[j]=[rig.index(k) for k in ['hips',n,'skirtF','spine']]
    allowed=np.zeros_like(W);np.put_along_axis(allowed,palette,1,axis=1)
    W[vv]*=allowed[vv]
    W[vv]/=W[vv].sum(1)[:,None]
    R=leg.pose(D)
    fixed=m.pose(D)
    def deform():
        bs=[1,2,rig.index('legL'),rig.index('legR'),rig.index('skirtF')]
        fixed[:,vv]=np.einsum('tbik,vbk->tvi',D[:,bs],W[vv][:,bs,None]*q[vv,None,:],optimize=True)
        return fixed
    def stretch(P):
        diff=P[:,E[:,0]]-P[:,E[:,1]]
        sq=np.einsum('ijk,ijk->ij',diff,diff)
        I=sq.argmax(0)
        ratio=np.sqrt(sq[I,np.arange(len(I))])/Z
        g=ratio>1.954
        x,y=E[g].T
        dx=W[x]-W[y]
        w=mask[x].astype(float)+mask[y]
        delta=dx*((ratio[g]-1.954)/(ratio[g]-.98)/w)[:,None]
        mv=np.zeros_like(W);ct=np.zeros(len(W))
        np.add.at(mv,x,-delta);np.add.at(mv,y,delta)
        np.add.at(ct,x,1);np.add.at(ct,y,1)
        W[vv]+=mv[vv]/np.maximum(1,ct[vv,None])
        W[vv]*=allowed[vv]
        W[vv]/=W[vv].sum(1)[:,None]
        return ratio.max()
    tree=lambda p,f:BVHTree.FromPolygons(p.tolist(),f,all_triangles=True)
    trees={}
    active=list(range(len(D)))
    fb=ff.tolist()
    for it in range(20):
        P=deform()
        worst=0;contacts=[];next_ids=[]
        if it in [8,17]:active=list(range(len(D)))
        for i in active:
            t=trees.get(i)
            if t is None:t=tree(R[i],sub)
            T=tree(P[i],fb);over=T.overlap(t)
            if not over:continue
            trees[i]=t;next_ids.append(i)
            cand=ff[np.unique(np.array(over)[:,0])]
            # Evaluate vertices and halfway samples on the incident edges.
            points=np.unique(np.sort(np.vstack([cand[:,[0,0]],cand[:,[1,1]],cand[:,[2,2]],cand[:,[0,1]],cand[:,[1,2]],cand[:,[2,0]]]),1),axis=0)
            for r,ab in zip(P[i,points].mean(1),points):
                co,no,j,d=t.find_nearest(r)
                if d<11:continue
                dep=sum((co[k]-r[k])*no[k] for k in range(3))
                if dep>12:
                    worst=max(worst,dep)
                    for v in np.unique(ab):
                        if mask[v]:contacts.append((v,i,np.array(no),dep-10))
        active=next_ids
        O=np.zeros_like(W);ct=np.zeros(len(W))
        for j,i,no,dep in contacts:
            indices=palette[j]
            grad=D[i,indices]@q[j]@no
            # Choose a feasible tangent of the unit weight simplex
            keep=np.ones(4,bool)
            for _ in range(3):
                g=(grad-np.mean(grad[keep]))*keep
                keep&=(g>=0)|(W[j,indices]>.003)
            norm=g@g
            if norm<5:continue
            diff=dep*g/(norm+600)
            cost=min(40,dep)**2
            O[j,indices]+=diff*cost;ct[j]+=cost
        update=np.clip(O[vv]/np.maximum(ct[vv,None],1),-.094,.094)
        W[vv]=np.maximum(W[vv]+.96*update,0)
        W[vv]/=W[vv].sum(1)[:,None]
        for _ in range(5):long=stretch(deform())
        print('gusset',it,len(active),len(contacts),round(worst,2),round(long,3))
    for it in range(110):
        if stretch(deform())<1.982:break
    m.W=W
    m.w=[{rig[j]:t for j,t in enumerate(w) if t>0} for w in W]
    print('max weight change',abs(start-W).max())
drape()
