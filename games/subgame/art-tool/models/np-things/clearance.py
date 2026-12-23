import numpy as np
from verify import glb,mesh_limits
from pathlib import Path
# Project triangle centres and three inset samples onto nearby, similarly oriented faces.
for name in mesh_limits:
    _,t,*_=glb(Path('out','np-'+name+'.glb'))
    a,b,c=t.transpose(1,0,2)
    n=np.cross(b-a,c-a)
    n/=np.maximum(1e-8,np.linalg.norm(n,axis=1))[:,None]
    i,j=np.where((n@n.T>.90)&(((t.max(axis=1)[:,None]+2)>t.min(axis=1)).all(-1))&(((t.min(axis=1)[:,None]-2)<t.max(axis=1)).all(-1)))
    mask=~np.any(np.all(t[i,:,None]==t[j,None,:],axis=-1),axis=(1,2))
    i=i[mask];j=j[mask]
    def dot(a,b):return np.einsum('ij,ij->i',a,b)
    prints=0
    for w in [np.array([1,1,1])/3,[.8,.1,.1],[.1,.8,.1],[.1,.1,.8]]:
        origin=np.einsum('ijk,j->ik',t[i],w)
        gap=dot(origin-t[j,0],n[j])
        inside=(abs(gap)<1.99999)
        for k in range(3):
            inside&=dot(np.cross(t[j,k]-t[j,k-1],origin-t[j,k-1]),n[j])>0
        if inside.any() and prints<2:
            print(name,len(i[inside]),'pairs',np.round(gap[inside][:4],2))
            ix=i[inside][0];jx=j[inside][0]
            print(np.round(t[[ix,jx]],1));prints+=1
