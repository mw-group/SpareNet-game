import numpy as np
from sculpt import body,beam
from controls import *
from collections import Counter
def meshdata(m):
    f=[];uv=[];keys=[]
    P=np.array(m.verts)
    for h,k,t in m.faces:
        if len(h)==4 and norm(P[h[1]]-P[h[3]])<norm(P[h[0]]-P[h[2]]):
            h=h[1:]+h[:1];t=t[1:]+t[:1]
        for j in range(1,len(h)-1):
            f.append((h[0],h[j],h[j+1]));keys.append(k);uv.append([t[0],t[j],t[j+1]])
    w=np.array([[s.get(n,0) for n in bones] for s in m.weights])
    return P,np.array(f),np.array(uv),np.array(keys),w
def joints(P,W,p):
    return np.einsum('ijk,ik->ij',(W@p.palette().reshape(len(bones),12)).reshape(-1,3,4),np.c_[P,np.ones(len(P))])
def check(P,f,keys,verbose=False):
    T=P[f];A=T.min(1);B=T.max(1)
    test=np.ones((len(f),len(f)),bool)
    for a,b in zip(A.T,B.T):test&=(a[:,None]<b)
    i,j=np.where(np.triu(test&test.T,1))
    q=~(f[i,:,None]==f[j,None,:]).any((1,2))
    i=i[q];j=j[q]
    def hit(t,u):
        dot=lambda a,b:(a*b).sum(-1)
        p,e,r=u[:,0],u[:,1]-u[:,0],u[:,2]-u[:,0]
        n=np.cross(e,r)
        x=t-p[:,None,:];d=dot(x,n[:,None,:]);d1=np.roll(d,-1,axis=1)
        q=d*d1<0
        y=x+(np.roll(x,-1,axis=1)-x)*(d/(d-d1+1e-18))[:,:,None]
        a=dot(y,np.cross(r,n)[:,None,:]);b=dot(y,np.cross(n,e)[:,None,:])
        return (q&(a>=0)&(b>=0)&(a+b<=dot(n,n)[:,None])).any(1)
    h=hit(T[i],T[j])|hit(T[j],T[i])
    print('hits',h.sum(),Counter(zip(keys[i[h]],keys[j[h]])))
    if verbose:
        for a,b in zip(i[h],j[h]): print(a,b,keys[a],keys[b],np.round((T[a].mean(0)+T[b].mean(0))*500).astype(int))
def merge(maps):
    pts=[];tri=[];keys=[]
    for p,f,uv,k,w in maps:
        tri.append(f+sum(map(len,pts)));pts.append(p);keys.append(k)
    return np.vstack(pts),np.vstack(tri),np.hstack(keys)
if __name__=='__main__':
    meshes=[body(),beam()]
    D=[meshdata(m) for m in meshes]
    check(*merge(D),True)
