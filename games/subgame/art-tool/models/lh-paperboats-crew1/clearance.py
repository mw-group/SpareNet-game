"""Clearance between disjoint triangles in the rest mesh, in millimetres."""
import numpy as np
def dot(a,b):
    return np.sum(a*b,axis=-1)
def length(a):
    return np.linalg.norm(a,axis=-1)
def vertex_face(p,a,b,c):
    u,v,w=p-a,p-b,p-c
    n=np.cross(b-a,c-a)
    d=np.abs(dot(n,u))/length(n)
    inside=(dot(n,np.cross(b-a,u))>=0)&(dot(n,np.cross(c-b,v))>=0)&(dot(n,np.cross(a-c,w))>=0)
    return np.where(inside,d,np.inf)
def edges(a,b,p,q):
    ab=b-a
    pq=q-p
    ap=p-a
    n=np.cross(ab,pq)
    sq=dot(n,n)
    with np.errstate(invalid='ignore'):
        x=dot(n,np.cross(ap,pq))/sq
        y=dot(n,np.cross(ap,ab))/sq
        h=abs(dot(n,ap))/np.sqrt(sq)
    d=length(ap-ab*np.clip(dot(ap,ab)/dot(ab,ab),0,1)[:,None])
    return np.minimum(d,np.where((x>=0)&(x<=1)&(y>=0)&(y<=1),h,np.inf))
def minimum(p,indices,limit=8):
    v=p[indices].astype('float64')*1000
    l=v.min(1)
    h=v.max(1)
    pairs=[]
    sets=list(map(set,indices))
    for i in range(len(l)):
        hit=((l[i]-limit<=h[i+1:])&(l[i+1:]-limit<=h[i])).all(axis=1)
        for j in i+1+np.flatnonzero(hit):
            if sets[i].isdisjoint(sets[j]):pairs.append([i,j])
    if not pairs:return limit
    i,j=np.array(pairs).T
    A,B=v[i],v[j]
    tests=[vertex_face(t[:,k],*f.transpose(1,0,2)) for t,f in [(A,B),(B,A)] for k in range(3)]
    tests.extend(edges(t[:,i],t[:,i-1],f[:,j],f[:,j-1]) for t,f in [(A,B),(B,A)] for i in range(3) for j in range(3))
    return min(np.min(tests),limit)
