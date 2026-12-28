"""Refine 2-way joint blends using deformed surface area and edge strain."""
import numpy as np
def refine(V,W,unit,bones,ms,tri,tags):
    bios=np.array([[w.get(b,0) for b in bones] for w in W])
    p=np.array(V)*[1,1,-1]+[0,0,862]
    xyz=p*unit
    eps=1.e-7
    delta=np.zeros_like(bios)
    # Allow a transfer across shoulder or hip, holding distal joints fixed
    b=bones.index
    for i,(x,y,t) in enumerate(V):
        for left,right in [('chest','armR'),('chest','armL')]:
            if bios[i,b(right)]>0 and bios[i,b(left)]>0 and t<428:
                delta[i,b(left)]=-1;delta[i,b(right)]=1
        if 391<t<648:
            h=bios[i,b('hips')]+bios[i,b('spine')]
            k=bios[i,b('legR')]+bios[i,b('legL')]
            if h+k>.18 and k>0 and h>0:
                for q in ['hips','spine']:delta[i,b(q)]=-bios[i,b(q)]/h
                for q in ['legR','legL']:delta[i,b(q)]=bios[i,b(q)]/k
            if k>0 and h==0 and bios[i,b('shinR')]+bios[i,b('shinL')]>0:
                for sd in ['R','L']:
                    if bios[i,b('shin'+sd)] and bios[i,b('leg'+sd)]:
                        delta[i,b('shin'+sd)]=1;delta[i,b('leg'+sd)]=-1
    msk=np.abs(delta).sum(axis=1)>0
    low=np.maximum(-.16, np.where(delta>eps,-bios/np.maximum(delta,eps),-1).max(axis=1))
    high=np.minimum(.16, np.where(delta<-eps,bios/np.maximum(-delta,eps),1).min(axis=1))
    low[xyz[:,2]>unit*440]=-.06;high[xyz[:,2]>unit*440]=.06
    tri=tri[msk[tri].any(axis=1)]
    idx,inv=np.unique(tri,return_inverse=True);tri=inv.reshape(tri.shape)
    w=bios[idx];dd=delta[idx];Pos=xyz[idx];low=low[idx];high=high[idx]
    def forward(weights):
        return np.einsum('vb,abij,vj->avi',weights,ms[:,:,:3,:],np.column_stack([Pos,np.ones(len(idx))]),optimize=True)
    ref=forward(w)
    D=forward(dd)
    def norm(x):return np.sqrt(np.sum(x*x,axis=-1))
    ix,iy,iz=tri.T
    n=np.cross(Pos[iy]-Pos[ix],Pos[iz]-Pos[ix])
    area=norm(n)
    # local reference orientation at each sampled pose
    r=np.einsum('vb,abij->avij',w[tri].mean(axis=1),ms[:,:,:3,:3],optimize=True)
    U,S,H=np.linalg.svd(r)
    R=U@H
    target=np.einsum('avij,vj->avi',R,n/(area**2)[:,None])
    # dArea for each corner
    edges=np.concatenate([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]])
    i,j=np.unique(np.sort(edges,axis=1),axis=0).T
    span=norm(Pos[i]-Pos[j])
    def add(v,g):return np.bincount(v,weights=g.sum(0),minlength=len(idx))
    def dot(a,b):return np.sum(a*b,axis=-1)
    shift=np.zeros(len(idx));mo=0;va=0
    for step in range(125):
        co=ref+D*shift[:,None]
        x,y,z=co[:,ix],co[:,iy],co[:,iz]
        factor=dot(target,np.cross(y-x,z-x))
        # penalize folding and stretching
        p=np.minimum(0,factor-.23)+.015*np.maximum(0,factor-1.6)
        grad=11*shift
        for indices,vec in [(ix,y-z),(iy,z-x),(iz,x-y)]:
            grad+=add(indices,p*dot(np.cross(vec,target),D[:,indices]))
        e=co[:,i]-co[:,j]
        L=norm(e)/span
        a=(np.minimum(0,L-.60)+np.maximum(0,L-1.56)+.05*(L-1))/(L*span**2)
        grad+=.15*(add(i,a*dot(D[:,i],e))-add(j,a*dot(D[:,j],e)))
        mo=mo*.84+.16*grad;va=va*.95+.05*grad*grad
        shift=np.clip(shift-(.006*(1-step/125)**.75+.00004)*mo/(np.sqrt(va)+1.e-8),low,high)
        if step in [0,124]: print('skin fit',len(tri),step,(factor<0).sum(),factor.min(),np.abs(shift).max())
    result=w+dd*shift[:,None]
    for k,a in enumerate(idx):
        active={b:float(v) for b,v in zip(bones,result[k]) if v>1.e-5}
        total=sum(active.values())
        W[a]={b:q/total for b,q in active.items()}
