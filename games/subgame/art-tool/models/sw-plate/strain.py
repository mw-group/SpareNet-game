from core import *
from functools import lru_cache
@lru_cache(None)
def samples():
 return np.array([pose(n,t) for n in clips for t in np.linspace(0,duration(n),8)])
def edges(m):
 return np.unique(np.sort(np.concatenate([m.f[:,[j,(j+1)%3]] for j in range(3)]),1),axis=0)
def factors(p,w,e,T):
 T=T[:,:,:3].reshape(len(T),len(bones),12)
 x=np.einsum('pbi,nb->pni',T,w,optimize=True).reshape(len(T),len(w),3,4)@np.c_[p,np.ones(len(p))][None,:,:,None]
 return np.linalg.norm((x[:,e[:,0]]-x[:,e[:,1]])[:,:,:,0],axis=-1)/np.linalg.norm(p[e[:,0]]-p[e[:,1]],axis=1)
