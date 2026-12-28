"""Check non-neighbouring triangles, rejecting any same-facing pieces
that approach within a centimetre. AABB broad phase, then point/face,
point/edge and segment/segment tests."""
import numpy as np
def pairs(M):
    faces=np.array([list(t.vertices) for t in M.me.loop_triangles])
    P=np.asarray(M.verts,dtype=float)[faces]
    def dot(a,b):
        return np.sum(a*b,axis=-1)
    def unit(a):
        return a/np.linalg.norm(a,axis=-1,keepdims=True)
    N=unit(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]))
    lo=P.min(1);hi=P.max(1)
    ids=[]
    for a in range(len(faces)):
        c=(hi[a]+.01001>lo[a+1:]).all(1)&(lo[a]-.01001<hi[a+1:]).all(1)
        b=np.nonzero(c)[0]+a+1
        if not len(b):continue
        unique=~(faces[a,None,:,None]==faces[b,None,:]).any((1,2))
        ids.extend([(a,t) for t in b[unique & (N[b]@N[a]>.0)]])
    I,J=np.asarray(ids).T
    x=P[I];y=P[J]
    dist=np.full(len(x),1.)
    def test(mask,d):
        np.minimum(dist,np.where(mask,d,2),out=dist)
    for a,b,n in [(x,y,N[J]),(y,x,N[I])]:
        for i in range(3):
            p=a[:,i]
            inside=True
            for j in range(3):
                q=b[:,j];e=b[:,(j+1)%3]-q
                r=p-q
                t=np.clip(dot(r,e)/dot(e,e),0,1)
                test(True,np.linalg.norm(r-t[:,None]*e,axis=1))
                inside=inside & (dot(n,np.cross(e,r))>=0)
            test(inside,np.abs(dot(r,n)))
    for i in range(3):
        u=x[:,(i+1)%3]-x[:,i]
        for j in range(3):
            v=y[:,(j+1)%3]-y[:,j]
            w=y[:,j]-x[:,i]
            n=np.cross(u,v)
            d=np.maximum(dot(n,n),1.e-22)
            a=dot(np.cross(w,v),n)/d
            b=dot(np.cross(w,u),n)/d
            test((0<=a)&(a<=1)&(0<=b)&(b<=1),np.linalg.norm(a[:,None]*u-b[:,None]*v-w,axis=-1))
    close=np.nonzero(dist<.01)[0]
    print(M.name,'clearance flags',len(close))
    for k in close[:4]:print(I[k],J[k],dist[k],x[k],y[k])
    return len(close)
