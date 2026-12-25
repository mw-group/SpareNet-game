"""Balance the weight gradients on the bends, testing extreme poses.
A damped projection step seeks to keep the length of each mesh edge
in its rest neighbourhood. Rigid regions and the beak tip are pinned."""
import numpy as np
import sculpture as S
from rig import action

def relax(arm):
    p=np.array(S.P)
    names=['body','head','mouth','wingR','wingL','handR','handL','legR','legL','tail']
    initial=np.array([[w.get(b,0.) for b in names] for w in S.W])
    initial=initial/initial.sum(1,keepdims=True)
    movable=initial>1e-7
    active=movable.sum(1)>1
    # Preserve the designed camber on both sides of the wing.
    active&=~movable[:,3:7].any(1)
    movable[~active]=False
    poses=[]
    for clip,frames in [('idle',[1,24,73]),('wind-dive',[8,19]),('wind-throw',[21]),('dive',[8]),('fly',[7,20]),('hit',[1,5,10,12]),('dazed',[1,14,28,41]),('walk',[5,14]),('throw',[4,8]),('notice',[8,13]),('rest',[15])]:
        for frame in frames:
            action(arm,clip,frame)
            def mat(b):
                return arm.pose.bones[b].matrix@arm.data.bones[b].matrix_local.inverted()
            inv=mat('body').inverted()
            poses.append([np.array(inv@mat(b))[:3] for b in names])
    action(arm,None,1)
    edges=sorted({tuple(sorted([f[i-1],f[i]])) for f in S.F for i in range(3) if active[f[i]] or active[f[i-1]]})
    a,b=np.array(edges).T
    l=np.linalg.norm(p[a]-p[b],axis=1)
    pts=np.einsum('pijk,sk->psij',np.array(poses),np.c_[p,np.ones(len(p))])
    grad=(pts-(pts*movable[None,:,:,None]).sum(2,keepdims=True)/np.maximum(1,movable.sum(1))[None,:,None,None])*movable[None,:,:,None]
    weight=initial.copy()
    for it in range(38):
        q=np.einsum('psij,si->psj',pts,weight)
        d=q[:,b]-q[:,a]
        size=np.linalg.norm(d,axis=2)
        frame,edge=np.where((size>1.66*l)|(size<.52*l))
        i=a[edge];j=b[edge]
        direction=d[frame,edge]/size[frame,edge,None]
        delta=size[frame,edge]-np.clip(size[frame,edge],l[edge]*.52,l[edge]*1.66)
        dax=np.einsum('nij,nj->ni',grad[frame,i],direction)
        dbx=np.einsum('nij,nj->ni',grad[frame,j],direction)
        speed=delta/((dax**2+dbx**2).sum(1)+.00016)
        up=np.zeros_like(weight)
        np.add.at(up,i,dax*speed[:,None])
        np.add.at(up,j,-dbx*speed[:,None])
        scale=1/np.maximum(1,np.bincount(np.r_[i,j],minlength=len(up)))
        w=.98*weight+.02*initial+.61*up*scale[:,None]
        w=np.clip(w,np.maximum(initial-.065,0),initial+.065)
        weight=w/w.sum(1,keepdims=True)
    for i in np.flatnonzero(active):
        S.W[i]=dict((name,value) for name,value in zip(names,weight[i]) if value>0)
