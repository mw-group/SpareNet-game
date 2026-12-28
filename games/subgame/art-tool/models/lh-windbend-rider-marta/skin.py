"""Refine the hand painted joint ramps against the sampled action extremes.
Protect oriented triangle area and local edge lengths under linear skinning."""
from form import *
from pose import pose
def fit():
    m=len(verts)
    p=np.c_[np.asarray(verts),np.ones(m)*1000]
    a=np.asarray([t[0] for t in faces])
    # one variable per influenced vertex
    ids=np.array([i for i,b in enumerate(weights) if len(b)==2])
    index=np.full(m,-1)
    index[ids]=np.arange(len(ids))
    a=a[np.any(index[a]!=-1,axis=1)]
    tri=p[a,:3]
    cross=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    A=np.linalg.norm(cross,axis=-1)
    L=np.maximum(19.,np.linalg.norm(tri-np.roll(tri,1,axis=1),axis=-1))
    clips=[('stunt',6),('stunt',13),('lean',1),('lean',31),('air',2),('cheer',9),('wait',30),('fall',10),('fall',44)]
    Q=[];D=[];N=[]
    original=np.array([list(weights[i].values())[1] for i in ids])
    for name,fr in clips:
        mats=pose(name,fr)
        R=np.asarray([sum(w*mats[b] for b,w in ws.items()) for ws in weights])
        Q.append(np.einsum('ijk,ik->ij',R[:,:3],p))
        d=np.zeros_like(Q[-1])
        d[ids]=np.array([((mats[list(weights[i])[1]]-mats[list(weights[i])[0]])@p[i])[:3] for i in ids])
        D.append(d)
        ref=np.einsum('ijk,ik->ij',R[a,:3,:3].mean(1),cross)
        N.append(ref/np.maximum(.001,np.linalg.norm(ref,axis=-1)[:,None])/A[:,None])
    Q=np.asarray(Q);D=np.asarray(D);N=np.asarray(N)
    var=np.zeros(m)
    V=0;B=0
    for i in range(82):
        t=(Q+D*var[None,:,None])[:,a]
        ab=t[:,:,1]-t[:,:,0];ac=t[:,:,2]-t[:,:,0]
        det=np.sum(np.cross(ab,ac)*N,axis=-1)
        delta=np.clip(det-.43,-.78,0.)
        g1=np.cross(ac,N)*delta[:,:,None]
        g2=np.cross(N,ab)*delta[:,:,None]
        grad=np.stack((-g1-g2,g1,g2),axis=2)
        edge=t-np.roll(t,1,axis=2)
        dist=np.maximum(.1,np.linalg.norm(edge,axis=3))
        dg=(dist-np.clip(dist,L*.76,L*1.31))/(L*L*dist)
        de=edge*dg[:,:,:,None]
        grad+=.38*(de-np.roll(de,-1,axis=2))
        partial=np.einsum('nfij,nfij->fi',grad,D[:,a])
        g=np.bincount(a.ravel(),weights=partial.ravel(),minlength=m)[ids]+1.75*var[ids]
        V=.84*V+.16*g
        B=.965*B+.035*g*g
        var[ids]=np.clip(var[ids]-(.03-.027*i/82)*V/(np.sqrt(B)+1e-5),np.maximum(-.24,.01-original),np.minimum(.24,.99-original))
        if i==0 or i==81:print('area flips',np.sum(det<0,axis=1))
    if __name__=='__main__':
        for face,u in zip(a[det[1]<0],det[1,det[1]<0]):
            if verts[face[0]][0]>=0:print('collapsed',face,u.round(2),p[face,:3].T.round().astype(int),var[face].round(2))
    for i,o in zip(ids,original):
        b1,b2=weights[i].keys()
        weights[i]={b2:o+var[i],b1:1-(o+var[i])}

if __name__=='__main__':rider();fit()
