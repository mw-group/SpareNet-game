"""Relax the large charts against the actual triangle lengths."""
import numpy as np

def relax(m):
    for key in ('leaf','gorse','heather-a','heather-b'):
        a=m.region==key
        if key=='leaf':
            for b in [a&(m.uv[:,:,0].mean(1)<256),a&(m.uv[:,:,0].mean(1)>256)]:
                if b.any(): fit(m,b)
        elif a.any():fit(m,a)
    return m

def fit(m,mask):
    old,ids=np.unique(m.uv[mask].reshape(-1,2),axis=0,return_inverse=True)
    ids=ids.reshape(-1,3)
    pos=m.v[m.f[mask]]
    low,high=old.min(0),old.max(0)
    a=pos[:,1]-pos[:,0]
    b=pos[:,2]-pos[:,0]
    L=np.linalg.norm(a,axis=1)
    T=(a*b).sum(1)/L
    H=np.sqrt((b*b).sum(1)-T*T)
    signed=np.linalg.det(old[ids[:,1:]]-old[ids[:,:1]])
    sign=np.sign(np.sum(signed))
    area=L*H
    weight=area.copy()
    weight/=np.mean(weight)
    scale=np.sqrt(abs(signed.sum())/area.sum())
    # Reduce density only on the hidden portion at the root.
    d=np.where(pos[:,:,2].min(1)<0,.81,1.)
    if m.name=='m2-heather-b':d=np.ones_like(L)
    basis=np.stack([np.stack([L,L*0],1),np.stack([T,sign*H],1)],1)
    J=np.linalg.inv(basis)@np.array([[-1.,1,0],[-1,0,1]])
    M=np.zeros((len(ids),2,len(old)))
    for t in range(3):
        M[np.arange(len(ids)),:,ids[:,t]]=J[:,:,t]
    M=(M/scale).reshape(-1,len(old))
    weight=np.repeat(weight,2)
    lap=M.T@(weight[:,None]*M)
    pin=np.full(len(old),np.trace(lap)/len(old)*.115)
    P=np.linalg.inv(lap+np.diag(pin))
    get=P@(M.T*weight)
    fixed=P@(old*pin[:,None])
    q=old.copy()
    for step in range(45):
        F=(M@q).reshape(-1,2,2)
        u=F[:,0,0]+F[:,1,1]
        v=F[:,0,1]-F[:,1,0]
        norm=np.hypot(u,v)
        rot=np.stack([u,v,-v,u],axis=-1).reshape(-1,2,2)/norm[:,None,None]
        # Permit gradual density variations but resist a crease in UV space.
        newscale=.78*d+.25*np.clip(norm*.5,.68,1.36)
        q=fixed+get@(rot*newscale[:,None,None]).reshape(-1,2)
        q=np.clip(q,low,high)
    q=low+(q-q.min(0))/np.ptp(q,axis=0)*(high-low)
    assert np.all(sign*np.linalg.det(q[ids[:,1:]]-q[ids[:,:1]])>0)
    m.uv[mask]=q[ids]
