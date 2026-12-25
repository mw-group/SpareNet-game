"""Relax the shoulder, wrist, and leg root weights against the actual range of the rig."""
import bpy, numpy as np, rig

def fit(obj,arm):
    m=obj.data
    W=np.zeros((len(m.vertices),len(obj.vertex_groups)))
    for v in m.vertices:
        for g in v.groups:W[v.index,g.group]=g.weight
    P=np.array([(*v.co,1) for v in m.vertices])
    E=np.array([e.vertices[:] for e in m.edges])
    a,b=E.T
    L=np.linalg.norm(P[a]-P[b],axis=1)
    d=1/(L+.02)**1.46
    denom=np.bincount(a,d,minlength=len(P))+np.bincount(b,d,minlength=len(P))
    def smooth(X):
        result=np.zeros_like(X)
        np.add.at(result,a,(X[b]-X[a])*d[:,None])
        np.add.at(result,b,(X[a]-X[b])*d[:,None])
        return X+.58*result/denom[:,None]
    base=W.copy()
    for i in range(4):W=smooth(W)
    W=.61*W+.39*base
    chosen=np.argsort(-W,axis=1)[:,:4]
    ix=np.arange(len(W))[:,None]
    w=W[ix,chosen]
    mov=w>.005
    w*=mov
    w/=w.sum(1)[:,None]
    orig=w.copy()
    matrices=[]
    poses=[('hide',1),('wind-sweep',25),('sweep',5),('sweep',8),('sweep',11),('rest',13),('rest',21),('walk',6),('notice',8),('notice',10),('notice',12),('hit',1),('hit',5),('dazed',13),('dazed',31),('dazed',45)]
    for act,num in poses:
        rig.action(arm,act,num)
        bones=[arm.pose.bones[vg.name] for vg in obj.vertex_groups]
        matrices.append([np.array(b.matrix@b.bone.matrix_local.inverted())[:3] for b in bones])
    rig.action(arm,None,1)
    sel=(np.sum(mov[a],1)>1)|(np.sum(mov[b],1)>1)
    a=a[sel];b=b[sel];L=L[sel]
    keep,idx=np.unique(np.r_[a,b],return_inverse=True)
    a,b=idx.reshape(2,-1)
    mats=np.array(matrices)[:,chosen[keep]]
    T=np.einsum('svkjp,vp->svkj',mats,P[keep])
    flex=mov[keep]
    y=w[keep]
    target=y.copy()
    U=(T-np.einsum('svkj,vk->svj',T,flex)[:,:,None,:]/flex.sum(1)[None,:,None,None])*flex[None,:,:,None]
    Lo=np.full((len(poses),1),.56);Lo[0]=.215
    Hi=np.full((len(poses),1),1.48);Hi[0]=1.68
    for iteration in range(95):
        p=np.einsum('svkj,vk->svj',T,y)
        delta=p[:,a]-p[:,b]
        span=np.maximum(.00001,np.linalg.norm(delta,axis=2))
        scale=span/L
        err=(scale-np.clip(scale,Lo,Hi))*L
        pose,edge=np.where(abs(err)>.0001)
        vec=delta[pose,edge]/span[pose,edge,None]
        ga=np.einsum('ekj,ej->ek',U[pose,a[edge]],vec)
        gb=np.einsum('ekj,ej->ek',U[pose,b[edge]],vec)
        amount=err[pose,edge]/(.006+(ga*ga+gb*gb).sum(1))
        dw=np.zeros_like(y)
        np.add.at(dw,a[edge],-ga*amount[:,None])
        np.add.at(dw,b[edge],gb*amount[:,None])
        count=np.bincount(np.r_[a[edge],b[edge]],minlength=len(y))
        y+=dw*.72/np.maximum(2,count)[:,None]+.004*(target-y)
        y=np.maximum(y,0)
        y/=y.sum(1,keepdims=True)
    w[keep]=y
    out=np.zeros_like(W);out[ix,chosen]=w
    for v in m.vertices:
        for i in [g.group for g in v.groups]:obj.vertex_groups[i].remove([v.index])
        for i in np.nonzero(out[v.index]>.002)[0]:obj.vertex_groups[int(i)].add([v.index],out[v.index,i],'REPLACE')
    rig.weights(obj)

def wrist(obj):
    # Keep some of the wrist's rotation through the heel of the fixed finger.
    for s in ('L','R'):
        arm=obj.vertex_groups['arm'+s];claw=obj.vertex_groups['claw'+s];jaw=obj.vertex_groups['jaw'+s]
        for v in obj.data.vertices:
            for g in list(v.groups):
                if g.group!=claw.index:continue
                amt=g.weight*.182
                arm.add([v.index],amt,'ADD')
                claw.add([v.index],amt,'SUBTRACT')
    rig.weights(obj)
