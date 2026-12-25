"""Regularize linear skin weights against a small set of extreme poses.
Use a spring on each edge outside a tolerable stretch range. Only the
artist-selected joint influences are available to the solver."""
import numpy as np
from rig import action
def relax(m,arm):
    # precompute skin matrices for the full reach of each limb
    names=[b.name for b in arm.data.bones]
    maps=[]
    for act,frames in [('walk',(4,9,14,19)),('wind-sweep',(13,25)),('sweep',(6,9)),('wind-stomp',(9,13,31)),('stomp',(3,6)),('hit',(1,)),('dazed',(1,27)),('notice',(9,)),('idle',(15,))]:
        for f in frames:
            action(arm,act,f)
            maps.append([np.array(arm.pose.bones[n].matrix@arm.data.bones[n].matrix_local.inverted())[:3] for n in names])
    action(arm,None,1)
    p=np.array(m.p);n=len(p)
    joints=np.zeros((n,4),int);W=np.zeros((n,4))
    for i,d in enumerate(m.w):
        for j,(b,w) in enumerate(d.items()):
            joints[i,j]=names.index(b);W[i,j]=w
    ids=np.unique(np.sort(np.array([(f[i-1],f[i]) for f in m.f for i in range(3)]),1),axis=0)
    ids=ids[np.any(W[ids,1]>0,axis=1)]
    # displacements from the dominant local rigid transform
    a,b=ids.T
    P=np.asarray(maps)[:,joints]
    rigid=np.einsum('anijk,ni->anjk',P[...,:3],W)
    R=np.einsum('aeij,ej->aei',.5*(rigid[:,a]+rigid[:,b]),p[a]-p[b])
    resist=np.where(p[a,1]<-1.25,.28,np.where(p[a,1]<-.6,.113,.022))
    P=np.einsum('anijk,nk->anij',P,np.column_stack([p,np.ones(n)]))
    active=(W>0).astype(float)
    D=(P-P[:,:,:1])*active[None,:,:,None]
    a,b=ids.T
    l=np.linalg.norm(p[a]-p[b],axis=1)
    target=W.copy();m1=0;m2=0
    for i in range(95):
        T=np.einsum('anij,ni->anj',P,W)
        E=T[:,a]-T[:,b]
        length=np.linalg.norm(E,axis=2)
        f=length/l
        error=(f-np.clip(f,.67,1.46))+.031*(f-1)
        err=error/np.maximum(length*l,.00001)
        de=np.einsum('aej,ae->aej',E,err)
        de+=(E-R)*(resist/l**2)[None,:,None]
        ga=np.einsum('aej,aeij->ei',de,D[:,a])
        gb=-np.einsum('aej,aeij->ei',de,D[:,b])
        grad=6*(W-target)
        np.add.at(grad,a,ga);np.add.at(grad,b,gb)
        grad=(grad-(grad*active).sum(1,keepdims=True)/active.sum(1,keepdims=True))*active
        m1=.88*m1+.12*grad
        m2=.96*m2+.04*grad**2
        W-=.013*(1-.86*i/95)*m1/np.sqrt(m2+.0001)
        W=np.maximum(W,0);W/=W.sum(1,keepdims=True)
    for i in range(n):
        m.w[i]={names[j]:w for j,w in zip(joints[i],W[i]) if w>.0001}
