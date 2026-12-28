"""Fit smooth linear-skin weights to representative bends of the actual rig."""
import numpy as np
import package,inspect_mesh
def samples(g,b):
    def get(i):return package.acc(g,b,i)
    joints=g['skins'][0]['joints'];par={c:i for i,n in enumerate(g['nodes']) for c in n.get('children',[])}
    rest=get(6).reshape(-1,4,4).transpose(0,2,1)
    for action in g['animations']:
        data={}
        ts=np.unique(np.hstack([get(sam['input']).ravel() for sam in action['samplers']]))
        for c in action['channels']:
            target=c['target'];sam=action['samplers'][c['sampler']]
            out=np.stack([np.interp(ts,get(sam['input']).ravel(),ch) for ch in get(sam['output']).T],1)
            if target['path']=='rotation':out/=np.linalg.norm(out,axis=1)[:,None]
            data[target['node'],target['path']]=out
        def pose(k):
            world={17:np.eye(4)}
            for i in reversed(range(16)):
                world[i]=world[par[i]]@inspect_mesh.matrix(*(data[i,x][k] for x in ('translation','rotation','scale')))
            return (np.stack([world[i] for i in joints])@rest)[:,:3]
        yield action['name'],len(ts),pose
def fit(m,W):
    g,b=package.read(package.ref)
    names=[g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
    frames={'cheer':[1,3,6,8,9],'throw':[10,14,16,18,20,21,24],'sad':[19],'glad':[3,4,8],'ready':[0],'clap':[0,3]}
    bones=np.stack([pose(i) for a,_,pose in samples(g,b) for i in frames.get(a,[])])
    q=np.array([(v.co.x,v.co.z,-v.co.y,1) for v in m.vertices])
    m.calc_loop_triangles()
    f=np.array([t.vertices[:] for t in m.loop_triangles])
    edges=np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1),axis=0)
    # Determine active influences in the joint neighbourhood
    A,B=edges.T
    prior=np.array([[v.get(name,0.) for name in names] for v in W])
    weights=prior.copy()
    for k in range(11):
        tmp=np.zeros_like(weights)
        np.add.at(tmp,A,weights[B]);np.add.at(tmp,B,weights[A])
        weights=.47*weights+.53*tmp/np.maximum(tmp.sum(1)[:,None],1)
    ids=np.argsort(-(prior+weights),axis=1)[:,:4]
    valid=np.take_along_axis(prior+weights,ids,axis=1)>.007
    # Keep the paw grip and facial features rigid away from the roots.
    movable=np.sum(valid,axis=1)>1
    ids[~valid]=np.repeat(ids[:,:1],4,axis=1)[~valid]
    use=np.where(movable[A]|movable[B])[0]
    A=A[use];B=B[use]
    source=prior*.16+weights*.84
    orig=np.take_along_axis(source,ids,axis=1)*valid
    orig/=orig.sum(1)[:,None]
    X=orig.copy()
    pos=np.einsum('skbij,kj->skbi',bones[:,ids],q)
    offset=pos-pos[:,:,:1]
    diff=q[A,:3]-q[B,:3]
    length=np.linalg.norm(diff,axis=1)
    edge_weight=1/(.019+length)**1.5
    # Take the rotational part of the average transform as an undeformed
    # local target. It avoids rewarding shrinkage at the elbow or shoulder.
    avg=(source[A]+source[B])*.5
    tr=(avg@bones.transpose(1,0,2,3).reshape(len(names),-1)).reshape(len(A),-1,3,4).transpose(1,0,2,3)
    l,_,r=np.linalg.svd(tr[:,:,:,:3])
    target=np.einsum('seij,ej->sei',l@r,diff)
    mask=valid[:,1:].astype(float)
    coeff=offset[:,:,1:]
    diag=np.bincount(np.r_[A,B],np.tile(edge_weight,2),minlength=len(q))
    lam=.00008*diag.mean()*len(bones)
    gram=np.einsum('svki,svli->vkl',coeff,coeff)
    inv=np.linalg.inv(gram*diag[:,None,None]+np.eye(3)[None,:,:]*lam)
    for it in range(150):
        pp=pos[:,:,0]+np.einsum('svki,vk->svi',coeff,X[:,1:])
        resid=(pp[:,A]-pp[:,B]-target)*edge_weight[None,:,None]
        grad=np.zeros_like(pp)
        for axis in range(3):
            for s in range(len(bones)):
                grad[s,:,axis]=np.bincount(A,resid[s,:,axis],minlength=len(q))-np.bincount(B,resid[s,:,axis],minlength=len(q))
        G=np.einsum('svi,svki->vk',grad,coeff)+lam*(X[:,1:]-orig[:,1:])
        step=np.einsum('vkl,vl->vk',inv,G)
        y=np.clip(X[:,1:]-.75*step,0,1)*mask
        y/=np.maximum(1,y.sum(1)[:,None])
        X[:,1:]=y;X[:,0]=1-y.sum(1)
    # Preserve area at the base of each sleeve. The straight blend of the
    # two transforms loses volume near a half-turn. Resist flipped triangles
    # first, while keeping the earlier least-squares result as the prior.
    centers=q[f].mean(1)
    region=(np.abs(centers[:,0])>.128)&(centers[:,1]>.658)&(centers[:,1]<.968)
    g=f[region]
    a,b,c=g.T
    base=np.cross(q[b,:3]-q[a,:3],q[c,:3]-q[a,:3])
    ar=np.linalg.norm(base,axis=1)
    nor=base/ar[:,None]
    avg=source[g].mean(1)
    tr=(avg@bones.transpose(1,0,2,3).reshape(len(names),-1)).reshape(len(g),-1,3,4).transpose(1,0,2,3)
    l,_,r=np.linalg.svd(tr[:,:,:,:3])
    n=np.einsum('seij,ej->sei',l@r,nor)
    # Smooth the desired orientation through the transition from sleeve to
    # shoulder so it does not jump as the dominant bone changes.
    smooth=tr[:,:,:,:3]@nor[None,:,:,None]
    smooth=smooth[:,:,:,0]
    n=np.where((centers[region,0]>0)[None,:,None],8.,.08)*n+smooth/np.maximum(np.linalg.norm(smooth,axis=2,keepdims=True),1.e-5)
    n/=np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1.e-5)
    def gradients(X):
        pp=pos[:,:,0]+np.einsum('svki,vk->svi',coeff,X[:,1:])
        e=pp[:,b]-pp[:,a];h=pp[:,c]-pp[:,a]
        dep=np.einsum('fvi,fvi->fv',np.cross(e,h),n)/ar[None,:]
        fr,tr=np.where(dep<.152)
        rn=n[fr,tr]
        mb=np.cross(h[fr,tr],rn)
        mc=np.cross(rn,e[fr,tr])
        ids=np.stack((a[tr],b[tr],c[tr]),1)
        grad=np.einsum('nvi,nvki->nvk',np.stack((-mb-mc,mb,mc),1),coeff[fr[:,None],ids])/ar[tr,None,None]
        return tr,fr,dep,ids,grad
    relax=X.copy()
    speed=np.zeros_like(X[:,1:])
    for k in range(450):
        tr,fr,dep,indices,grad=gradients(X)
        if k in (0,449):print('shape',k,len(tr),dep.min(),np.sum(dep<0))
        edit=(grad>0)&(X[indices,:1]>.0001)|(grad<0)&(X[indices,1:]>.0001)
        grad=grad*edit
        correction=grad*((.16-dep[fr,tr])/(np.sum(grad**2,axis=(1,2))+1.))[:,None,None]
        accum=np.zeros_like(X[:,1:])
        np.add.at(accum,indices,np.clip(correction,-.05,.05))
        speed=.7*speed+.35*accum/np.maximum(1,np.bincount(indices.ravel(),minlength=len(q))[:,None])**.9
        y=X[:,1:]+speed
        y=np.clip(y+.00008*(relax[:,1:]-y),0,1)*mask
        y/=np.maximum(1,y.sum(1)[:,None])
        X[:,1:]=y;X[:,0]=1-y.sum(1)
    for i in np.where(movable)[0]:
        use=X[i]>.0005
        W[i]={names[id]:float(w) for id,w in zip(ids[i,use],X[i,use]/X[i,use].sum())}
    # Adjust the front of the throwing sleeve to roll over the shoulder.
    for i,(x,z,y,_) in enumerate(q):
        if x<0 and y>0 and 'chest' in W[i] and 'armL' in W[i]:
            delta=.065*np.exp(-((x+.255)/.067)**2-((z-.875)/.022)**2-((y-.073)/.038)**2)
            delta=min(delta,W[i]['chest']*.6)
            W[i]['armL']+=delta
            W[i]['chest']-=delta
