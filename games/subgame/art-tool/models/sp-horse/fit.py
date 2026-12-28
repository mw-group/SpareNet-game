# Model space contact relaxation on representative action frames.
# Keep topology, UVs and every key. Relax blend weights within the existing influences.
def fit():
    global P
    poses={'sad-2':[47,48,49,50,52,64,65,66],'idle':[19,33,51,52],
        'glad':[2,3,4,5,14,15,16,18,67],'run':[4,5,6,12,13],'knead':[10,11,12,13,14],
        'walk':[6,7,8,18,19,20],'sad':[21,29,30,31,72],
        'up':[11,12,13,14,15],'carry':[21,25,28,31,33,36],
        'dizzy':[13,16,17,19,45,48,49,52],'dodge':[8,10,11,12],
        'glad-2':[42,43,44,45],'slide':[25],'carry-run':[5,12]}
    wm=np.array([[ws.get(b.name,0) for b in rig.data.bones] for ws in W])
    mats=[]; original=wm.copy()
    active=(wm>0.00001)
    bones_by_point=[np.flatnonzero(r) for r in active]
    for a,L in poses.items():
        for f in L:
            pose(a,f);D=bones()
            b=np.array([D[b.name] for b in rig.data.bones])
            M=(wm@b.reshape(len(b),16)).reshape(-1,4,4)[:,:3]
            mats.append((a,f,b))
    pose()
    init=P.copy()
    i,j=np.array(list(edges)).T
    idx=np.r_[i,j];other=np.r_[j,i]
    avgwt=np.bincount(idx,minlength=len(P)).clip(1)[:,None]
    def avg(arr):
        vals=arr[other]
        return np.stack([np.bincount(idx,weights=v,minlength=len(P)) for v in vals.T],1)/avgwt
    # softness of the padded regions
    soft=np.ones(len(P))
    for name,f,t in F:
        k=patches[name][2]
        val={'face':.26,'smile':.24,'bang':.16,'scarf':.7,'tail':1.35,'mane':1.24,'hoof':.83,'digit':.84,'arm':1.10,'coat':.88}.get(k,1)
        soft[list(f)]=val
    for it in range(22):
        if it==14:
            base=P.copy()
            from mathutils.kdtree import KDTree
            pool=KDTree(len(base))
            for i,p in enumerate(base):pool.insert(p,i)
            pool.balance()
            pairs=[(k,j,math.exp(-(d/39)**2)) for k,p in enumerate(base) for _,j,d in pool.find_range(p,88)]
            v0,v1,gauss=np.array(pairs).T
            v0=v0.astype(int);v1=v1.astype(int)
            mats=[(name,fr,mat) for name,fr,mat in mats if name in ['knead','sad-2','glad','run','dizzy','carry','walk','up','sad']]
        failures={}
        weightstep=np.zeros_like(wm)
        move=np.zeros_like(P);weight=np.zeros((len(P),1))
        ds=[]
        for name,fr,mat in mats:
            M=(wm@mat.reshape(len(mat),16)).reshape(-1,4,4)[:,:3]
            rot=M[:,:,:3];off=M[:,:,3]*1000
            X=np.einsum('ijk,ik->ij',rot,P)+off
            tree,hits=inter(X)
            for a,b,k,tr,d,n,h in contacts(X,hits,tree):
                if d<=9 or d>=59:continue
                if a=='belly' and b.startswith('leg') and d>=32:continue
                if it>=14:
                    if d<13 or d>42:continue
                    if not ('hand' in a or 'hand' in b):continue
                if d>19:failures[(name,a,b)]=max(failures.get((name,a,b),0),int(d))
                ds.append(d)
                # closest barycentric point on the opposing surface
                from mathutils.geometry import barycentric_transform
                bc=barycentric_transform(h,*map(Vector,X[tr]),Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)))
                amount=min(19,d-8)*.96
                # smooth the displacement over both contact patches
                fac=(d/16)**3
                if it>=14:
                    amount=(d-13)*1.3
                    fac=(d/18)**4
                norm=np.array(n)
                for idx0,factor in [(k,1),*zip(tr,[-(v+.08) for v in bc])]:
                    w=fac*abs(factor)
                    move[idx0]+=(rot[idx0].T@norm)*(w*amount*(1 if factor>0 else -1))
                    weight[idx0]+=w
                    if 1<it<14 and d>13:
                        ids=bones_by_point[idx0]
                        if len(ids)<2:continue
                        block=mat[ids,:3]
                        grad=(block[:,:,:3]@P[idx0]+block[:,:,3]*1000)@norm
                        grad-=grad.mean()
                        weightstep[idx0,ids]+=(1 if factor>0 else -1)*grad*(w*amount/(92**2+grad@grad))
        val=np.column_stack([move,weight])
        for j in range(3):val=.51*val+.49*avg(val)
        if 1<it<14:
            update=weightstep/(weight+1.)
            change=.94*(wm-original)+.54*update
            change=.62*change+.38*avg(change)
            change=np.clip(change,-.089,.089)*active
            wm=np.maximum(0,original+change)
            wm/=np.maximum(1e-8,wm.sum(axis=1,keepdims=True))
        if it>=14:
            q=np.stack([np.bincount(v0,weights=t*gauss,minlength=len(P)) for t in val[v1].T],1)
            delta=.95*(P-base)+q[:,:3]/(q[:,3:]+.12)*.58
            delta=.65*delta+.35*avg(delta)
            delta*=np.minimum(1,12.5/np.maximum(1,np.linalg.norm(delta,axis=1)[:,None]))
            delta[:,2]*=np.clip((init[:,2]-43)/71,0,1)
            P=base+delta
            print('refined',it,len(ds),sum(d>20 for d in ds),failures)
            continue
        delta=(P-init)*.97+val[:,:3]/(val[:,3:]+.31)*soft[:,None]*.74
        delta=.75*delta+.25*avg(delta)
        if it>=3:
            # Limit compression and shear of the arm and leg cross sections.
            for _ in range(1):
                e0=init[idx]-init[other]
                ed=e0+delta[idx]-delta[other]
                ratio=np.linalg.norm(e0,axis=1)/np.maximum(1,np.linalg.norm(ed,axis=1))
                force=ed*(ratio-ratio.clip(.9,1.15))[:,None]
                delta+=np.stack([np.bincount(idx,weights=v,minlength=len(P)) for v in force.T],1)*.53/avgwt
        # Flat soles and symmetrical muzzle.
        delta[init[:,2]<1,2]=0
        delta*=np.minimum(1,27*soft[:,None]/np.maximum(1,np.linalg.norm(delta,axis=1)[:,None]))
        # Keep the two sole rings parallel at the tread.
        delta[init[:,2]<55,2]=0
        delta[init[:,2]<52,:2]*=.97
        P=init+delta
        print('fit',it,len(ds),int(max(ds,default=0)),int(sum(x>20 for x in ds)))
    # Preserve separation of neighboring fingers, and the hoof bevel.
    factor=np.ones(len(base))
    for _ in range(10):
        trial=base+(P-base)*factor[:,None]
        _,conflicts=inter(trial)
        if not conflicts:break
        for a,b in conflicts:
            factor[I[a]]*=.6
            factor[I[b]]*=.6
        factor=np.minimum(factor,avg(factor[:,None])[:,0])
    P=trial
    V[:]=[tuple(p) for p in P]
    names=[b.name for b in rig.data.bones]
    for k,r in enumerate(wm):W[k]={names[i]:r[i] for i in np.flatnonzero(r)}
fit()
