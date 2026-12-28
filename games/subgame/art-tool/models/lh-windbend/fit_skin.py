"""Fit blend weight falloffs to the animated joints in a set of source poses."""
import numpy as np
from surface import V,W,F

def fit(rig,pose):
    count=next(i for i,w in enumerate(W) if 'frame' in w)
    faces=np.array([idx for k,idx,uv,l in F if max(idx)<count])
    bones=[b for b in rig.pose.bones if b.name not in ['hubF','hubR','frame','fork']]
    names=[b.name for b in bones]
    rest=np.array(V[:count],float)
    base=np.array([[w.get(n,0.) for n in names] for w in W[:count]])
    samples=[('lean',.5),('lean',.0),('lean',1.),('stunt',.5),('stunt',.27),('stunt',.5),('cheer',.4),('fall',.56),('fall',.19),('fall',.90),('wait',.12)]
    mat=[]
    for name,t in samples:
        pose(name,t)
        mat.append([np.array(b.matrix@b.bone.matrix_local.inverted())[:3] for b in bones])
    rig.data.pose_position='REST'
    mat=np.array(mat)
    a=np.vstack([faces[:,i] for i in range(3)])
    b=np.vstack([faces[:,(i+1)%3] for i in range(3)])
    edges=np.unique(np.sort(np.column_stack([a.ravel(),b.ravel()]),axis=1),axis=0)
    i,j=edges.T
    allowed=base>0
    support=allowed.copy()
    np.logical_or.at(allowed,i,support[j])
    np.logical_or.at(allowed,j,support[i])
    allowed[:,names.index('head')]=support[:,names.index('head')]
    allowed[base[:,names.index('head')]>0]=support[base[:,names.index('head')]>0]
    allowed[allowed.sum(axis=1)>4]=support[allowed.sum(axis=1)>4]
    adjustable=(allowed.sum(axis=1)>=2)&(base[:,names.index('head')]==0)
    take=adjustable[i]|adjustable[j]
    i=i[take];j=j[take]
    edge=rest[i]-rest[j]
    lengths=np.linalg.norm(edge,axis=1).clip(.025,.11)
    duals=(base[i]+base[j])*.5
    r=np.einsum('ek,tkxy->texy',duals,mat[:,:,:,:3])
    u,s,vh=np.linalg.svd(r)
    rot=u@vh
    goal=np.einsum('teij,ej->tei',rot,edge)
    # Keep motion close to the bone at the centre of each rigid region.
    A=np.einsum('tkij,vj->tvik',mat,np.column_stack([rest,np.ones(count)]))
    A-=np.einsum('tvik,vk->tvi',A,base)[:,:,:,None]
    A*=allowed[None,:,None,:]
    A=np.ascontiguousarray(A)
    posed=np.einsum('tkij,vj,vk->tvi',mat,np.column_stack([rest,np.ones(count)]),base)
    p=base.copy()
    old=0;var=0
    for t in range(105):
        delta=np.einsum('tvik,vk->tvi',A,p-base)
        x=posed+delta
        err=x[:,i]-x[:,j]-goal
        weight=(1./lengths**2)[None,:,None]
        # Penalize reversals more strongly than longitudinal stretch.
        fraction=np.sum(err*goal,axis=2)/(lengths[None,:]**2)
        err+=np.minimum(0.,fraction+.44)[:,:,None]*goal*3.
        g=err*weight
        gx=delta*240
        np.add.at(gx.transpose(1,0,2),i,g.transpose(1,0,2))
        np.add.at(gx.transpose(1,0,2),j,-g.transpose(1,0,2))
        grad=np.einsum('tvik,tvi->vk',A,gx)/len(mat)+2*(p-base)
        grad-=((grad*allowed).sum(axis=1)/allowed.sum(axis=1))[:,None]
        grad*=allowed&adjustable[:,None]
        old=.85*old+.15*grad
        var=.97*var+.03*grad**2
        p-=.031*(1-t/111)*old/(np.sqrt(var)+1e-6)
        p=np.clip(p,np.maximum(base-.24,0.),np.minimum(base+.24,1.))
        p/=p.sum(axis=1,keepdims=True)
    p[p<.0025]=0.
    p/=p.sum(axis=1,keepdims=True)
    for i,v in enumerate(p):
        W[i]={n:float(w) for n,w in zip(names,v) if w>0}
