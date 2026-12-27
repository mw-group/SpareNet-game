"""Refine the weight field behind the knee without moving the bind surface."""
from measure import *
from strain import relax

def improve(b,l,M):
 # Fit across the pose library. Only edit bottom rear wedges, leaving pocket
 # supports, side seams and the binding at the hip in their existing positions.
 skirt=b.f[np.isin(b.tags,['skirtL','skirtR','liningL','liningR']) & (b.p[b.f,1].mean(1)<886) & (b.p[b.f,2].mean(1)<-20)]
 I=np.unique(skirt)
 p=b.p;V=I[(p[I,1]<815)&(p[I,2]<-50)]
 J=b.j;W=b.v.copy().astype(float);W0=W.copy()
 L=deform(l,M)
 cloth=deform(b,M)
 A=np.zeros_like(W);A[V]=(J[V]>0)
 E=np.unique(np.sort(np.column_stack([skirt.ravel(),np.roll(skirt,-1,axis=1).ravel()]),1),axis=0)
 E=E[np.isin(E,V).any(1)]
 const=np.linalg.norm(p[E[:,0]]-p[E[:,1]],axis=1)
 poses=np.arange(len(M))
 def clamp_w(w):
    w=np.maximum(0,w)
    return w/w.sum(1)[:,None]
 def update():
    b.v=W.astype('f')
    b.w=[{hero.joints[int(j)]:float(v) for j,v in zip(a,c) if v>1e-7} for a,c in zip(J,W)]
 def operator(ids,t):
    # Jacobian of the contact normal in the plane of normalised skin weights
    D=(M[t[:,None],J[ids],:3]@np.c_[p[ids],np.ones(len(ids))][:,None,:,None])[:,:,:,0]
    D-=np.sum(A[ids,:,None]*D,1)[:,None,:]/np.maximum(1,A[ids].sum(1))[:,None,None]
    return D*A[ids,:,None]
 # Directions of the four possible displacements at each cloth vertex.
 # Reuse across iterations. During a local step project binding constraints
 # on the extreme poses of each edge, refreshing them after the step.
 xyz=np.c_[p[I],np.ones(len(I))]
 directions=np.stack([np.einsum('ntij,nj->nti',M[:,J[I,c],:3,:].transpose(1,0,2,3),xyz) for c in range(4)],axis=2).astype('f')
 lookup=np.zeros(len(W),int);lookup[I]=np.arange(len(I))
 def compute():
    cloth[:,I]=np.einsum('nk,ntkj->tnj',W[I].astype('f'),directions,optimize=False)
 def control(N=6):
    nonlocal W
    compute()
    a,c=E.T
    delta=cloth[:,a]-cloth[:,c];lens=np.einsum('tij,tij->it',delta,delta)
    idx=np.flatnonzero(lens.max(1)>(const*1.956)**2)
    if len(idx):
        a,c=a[idx],c[idx]
        t=lens[idx].argmax(1)
        P=directions[lookup[a],t].astype(float)
        Q=directions[lookup[c],t].astype(float)
        for _ in range(N):
            d=np.einsum('ik,ikj->ij',W[a],P)-np.einsum('ik,ikj->ij',W[c],Q)
            mag=np.linalg.norm(d,axis=1)
            F=np.einsum('nij,nj->ni',P,d/mag[:,None]);G=np.einsum('nij,nj->ni',Q,-d/mag[:,None])
            for U,ids in [(F,a),(G,c)]:
                U-=np.sum(U*A[ids],1)[:,None]/np.maximum(1,A[ids].sum(1))[:,None]
                U*=A[ids]
            step=np.maximum(0,mag-const[idx]*1.953)/((F*F+G*G).sum(1)+800)
            grad=np.zeros_like(W)
            np.add.at(grad,a,F*step[:,None]);np.add.at(grad,c,G*step[:,None])
            W=clamp_w(W-grad*.6)
        compute()
 best=None;Q=[]
 # Identical lower-body motions on different weapon sets need a single
 # weight adjustment. The independent audit still checks every pose.
 local=np.linalg.inv(M[:,1])[:,None]@M[:,[19,20,23,24,31]]
 poses=np.sort(np.unique(local.round(4).reshape(len(M),-1),axis=0,return_index=True)[1])
 library=poses.copy()
 targets={}
 fleg=l.f[l.p[l.f,1].mean(1)>160]
 def target(t):
    if t not in targets:targets[t]=bvh(L[t],fleg)
    return targets[t]
 start=time.monotonic()
 for turn in range(36):
    points=[];picked=[]
    for t in poses:
        tree=target(t)
        hits=bvh(cloth[t],skirt).overlap(tree)
        if not hits:
            targets.pop(t,None)
            continue
        picked.append(t)
        tri=skirt[np.unique([i for i,j in hits])]
        # Every vertex and triangle centre on the contact boundary.
        verts=np.unique(tri)
        ids=np.concatenate([tri,verts[:,None].repeat(3,1)])
        samples=cloth[t,ids].mean(1)
        for pt,ids0 in zip(samples,ids):
            v=Vector(pt);co,no,_,dist=tree.find_nearest(v)
            pen=(co-v).dot(no)
            if pen>-.5:points.append([t,*ids0,pen+2,*no])
    if not points:break
    data=np.asarray(points);q=data[:,4];d=data[:,5:];t=data[:,0].astype(int)
    if turn%5==0:
        seen=set()
        for idx in np.argsort(-q):
            vs=tuple(data[idx,1:4].astype(int))
            if vs in seen:continue
            seen.add(vs)
            print('Touch',t[idx],round(q[idx],1),list(map(int,vs)),p[list(vs)].mean(0).round().astype(int).tolist(),flush=True)
            if len(seen)>4:break
    Q.append((q.max(),(q>22).sum(),len(picked)))
    print('Knee pass',turn,Q[-1],flush=True)
    priority=np.where((t>=8)&(t<16),(14. if turn<14 else 26.),np.where(t<8*47,1.9,1.))
    score=(priority*q**2).sum()+60*len(picked)+400*(np.maximum(0,q-36)**2).sum()+17000*max(0,q.max()-40)**2
    if best is None or score<best[0]:best=(score,W.copy(),turn)
    if turn==35 or time.monotonic()-start>95:break
    a=data[:,1:4].astype(int)
    deriv=np.stack([(operator(a[:,j],t)*d[:,None,:]).sum(2) for j in range(3)],1)
    div=(deriv**2).sum((1,2))/3+95**2
    step=q/div
    q=q*priority*(.45+np.minimum(11,(q/27)**5))
    grad=np.zeros_like(W);count=np.zeros(len(W))
    np.add.at(grad,a,deriv*(q*step)[:,None,None])
    np.add.at(count,a,q[:,None])
    grad/=np.maximum(15,count[:,None])
    # Couple the update across the warp and weft.
    out=np.zeros_like(grad);num=np.zeros(len(out))
    for x,y in [E.T,E.T[::-1]]:
        np.add.at(out,x,grad[y]);np.add.at(num,x,1)
    diff=grad*.76+out*.24/np.maximum(1,num[:,None])
    rate=np.interp(turn,[0,12,22,33],[.87,.63,.37,.11])
    W=clamp_w(W+rate*(diff*A+.025*(W0-W)))
    control()
    if turn%5!=4:poses=picked
    else:poses=library
 if best is None:return
 W=best[1];update()
 print('Picked',best[-1],flush=True)
 relax(b,M)
