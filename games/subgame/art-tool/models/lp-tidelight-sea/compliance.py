import numpy as np
def dot(a,b):return np.sum(a*b,axis=-1)
def edge(p,q,u,v):
    a=dot(u,u);c=dot(v,v);b=dot(u,v)
    d=dot(u,p-q);e=dot(v,p-q)
    gap=a*c-b*b
    with np.errstate(divide='ignore',invalid='ignore'):
        s=np.clip(np.where(gap>1e-22,(b*e-c*d)/gap,0),0,1)
    t=np.clip((b*s+e)/c,0,1)
    s=np.clip((b*t-d)/a,0,1)
    return np.linalg.norm(p-q+u*s[:,None]-v*t[:,None],axis=-1)
def vf(p,B,n):
    d=p-B[:,0]
    h=dot(d,n)
    for j in range(3):
        a=B[:,j-1];b=B[:,j]
        h=np.where(dot(n,np.cross(b-a,p-a))>=0,h,np.inf)
    return abs(h)
def clearances(t,f):
    norm=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    norm/=np.linalg.norm(norm,axis=1,keepdims=True)
    lo=t.min(1);hi=t.max(1)+.005
    # broad phase, followed by exact distances between disjoint triangles
    ij=[]
    for start in range(0,len(t),160):
        end=min(start+160,len(t))
        p=np.arange(start,end)
        k=(np.arange(len(t))>p[:,None])
        for j in [2,1,0]:
            k&=lo[p,j,None]<=hi[:,j]
            k&=hi[p,j,None]>=lo[:,j]
        i,b=np.where(k)
        ij.extend(zip(p[i],b))
    i,j=np.array(ij).T
    k=(~(f[i,:,None]==f[j,None,:]).any(axis=(1,2)))&(dot(norm[i],norm[j])>.5)
    i=i[k];j=j[k]
    A=t[i];B=t[j]
    D=np.full(len(i),np.inf)
    for a in range(3):
        D=np.minimum(D,vf(A[:,a],B,norm[j]))
        D=np.minimum(D,vf(B[:,a],A,norm[i]))
        for b in range(3):D=np.minimum(D,edge(A[:,a],B[:,b],A[:,a-1]-A[:,a],B[:,b-1]-B[:,b]))
    print('close facing',np.sum(D<.005),'closest',np.min(D,initial=1))
    for z in np.nonzero(D<.005)[0][:3]:print(i[z],j[z],D[z],dot(norm[i[z]],norm[j[z]]),np.vstack((A[z],B[z])).round(4).tolist())
    return (D<.005).sum()
