"""Distance between triangles of two disjoint, nonintersecting surfaces."""
import numpy as np
def dot(a,b):return np.einsum('...i,...i->...',a,b)
def edges(t):return np.roll(t,-1,axis=1)-t
def edge_to_edge(t,u):
    a=t[:,None,:,None,:];b=u[None,:,None,:,:]
    x=edges(t)[:,None,:,None,:];y=edges(u)[None,:,None,:,:]
    z=a-b
    xx,xy,yy=dot(x,x),dot(x,y),dot(y,y)
    xz,yz=dot(x,z),dot(y,z)
    s=np.clip((xy*yz-yy*xz)/np.maximum(1.e-12,xx*yy-xy*xy),0,1)
    h=np.clip((yz+s*xy)/yy,0,1)
    s=np.clip((xy*h-xz)/xx,0,1)
    d=z+x*s[...,None]-y*h[...,None]
    return dot(d,d).min()
def onto(t,u):
    p=t.reshape(-1,1,3)
    a,b,c=u.transpose(1,0,2)
    v,w,z=b-a,c-a,p-a
    n=np.cross(v,w)
    d=dot(n,n)
    x,y=dot(np.cross(z,w),n),dot(np.cross(v,z),n)
    return np.where((x>=0)&(y>=0)&(x+y<=d),dot(z,n)**2/d,np.inf).min()
def closest(t,u):
    lo=t.min(1);hi=t.max(1)
    l=u.min(1);h=u.max(1)
    r=np.linalg.norm(lo[:,None]-l,axis=2).min()+np.max(np.linalg.norm(hi-lo,axis=1))+np.max(np.linalg.norm(h-l,axis=1))
    nearest=np.min(np.linalg.norm(t.reshape(-1,1,3)-u.reshape(1,-1,3),axis=-1))
    near=((lo[:,None]-nearest<=h)&(hi[:,None]+nearest>=l)).all(2)
    t=t[near.any(1)];u=u[near.any(0)]
    return np.sqrt(min(edge_to_edge(t,u),onto(t,u),onto(u,t)))
def distance(d,parts1,parts2):
    p,_,f,_,tags=d[0]
    return closest(*[p[f[np.isin(tags,x)]] for x in (parts1,parts2)])
if __name__=='__main__':
    import sys
    sys.path.insert(0,'refs')
    import asset
    a=asset.File()
    for t in range(74,82):
        w,d=a.play('idle',t)
        print('gap',t,distance(d,['handL'],['bell']))
