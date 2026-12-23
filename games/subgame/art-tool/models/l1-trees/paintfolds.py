"""Select patches of the existing leaf painting that meet across the folds.
The principal direction of each patch follows a hand painted light ramp.
Fit RGB values along the shared edges including the fixed flower swatches.
Run with python3 after editing the hedge. Save UVs as ordinary artist data.
"""
import numpy as np
from pathlib import Path
from PIL import Image
import sculpt
from cushion import hedge

def choose(s,v):
    rng=np.random.default_rng(231)
    t=np.array(s.p)[s.f]
    p0,p1,p2=t.transpose(1,0,2)
    A=np.cross(p1-p0,p2-p0)
    area=np.linalg.norm(A,axis=1)
    normal=A/area[:,None]
    grad=np.stack([p1-p0,p2-p0,normal],1)
    V=np.array([v[j] for j in range(len(s.p))])[s.f]
    # Recesses behind the low crests. Keep the rim of the leaf bright.
    V+=.11*np.maximum(0,-normal[:,2,None])
    V+=.027*normal[:,0,None]
    shadow=np.array([0 if max(f)<58 else 1 for f in s.f])[:,None]
    V+=.071*shadow*np.clip(.45-normal[:,2,None],0,1)
    M=len(t)
    K=640
    V2=V-V[:,:1]
    V2[:,0]=0
    g=np.linalg.solve(grad,np.roll(V2,-1,axis=1)[...,None])[...,0]
    length=np.linalg.norm(g,axis=1)
    B=g/np.maximum(length,.001)[:,None]
    B[length<.001]=grad[length<.001,0]/np.linalg.norm(grad[length<.001,0],axis=1)[:,None]
    C=np.cross(normal,B)
    d=t-t.mean(1)[:,None]
    dx=np.sum(C[:,None]*d,axis=-1)[:,None]
    dy=np.sum(B[:,None]*d,axis=-1)[:,None]
    shape=(M,K,1)
    a=np.clip(rng.normal(0,.151,shape),-.34,.34)
    sy=np.clip(length[:,None,None]*(1+rng.normal(0,.117,shape)),.485,1.31)
    sx=np.clip(sy*(1.+rng.normal(0,.23,shape)),.52,1.2)
    U=sx*(dx*np.cos(a)-dy*np.sin(a))
    U*=rng.choice([-1,1],shape)
    U-=U.min(2,keepdims=True)
    U+=rng.random(shape)*(.99-U.max(axis=2,keepdims=True))+.005
    Y=V.mean(1)[:,None,None]+sy*(dy*np.cos(a)+dx*np.sin(a))+rng.normal(0,.032,shape)
    Y+=np.maximum(0,.003-Y.min(2,keepdims=True))
    Y-=np.maximum(0,Y.max(2,keepdims=True)-.997)
    X=np.stack((5.5+285*U,441.5+257*Y),3)
    flower=np.array(s.tags)=='bloom'
    X[flower]=(np.array(s.uv)[flower,None]*[1024,-1024]+[0,1024])
    # Enforce painted density; prefer the original alignment at blossoms.
    costs=np.mean((Y-V[:,None])**2,2)*3850+.45*(a[...,0]/.15)**2+((sx-sy)/.25)[...,0]**2*.45
    costs[flower]=0
    atlas=np.array(Image.open('revision/set.jpg')).astype(np.float32)
    coeff=np.linspace(.025,.975,10)[None,None,None,:,None]
    xy=X[:,:,:,None,:]*(1-coeff)+np.roll(X,-1,axis=2)[:,:,:,None,:]*coeff
    ix,iy=(xy-.5).astype(int).transpose(4,0,1,2,3)
    fx,fy=(xy-.5-np.floor(xy-.5)).transpose(4,0,1,2,3)[...,None].astype('f')
    colour=((1-fx)*atlas[iy,ix]+fx*atlas[iy,ix+1])*(1-fy)+((1-fx)*atlas[iy+1,ix]+fx*atlas[iy+1,ix+1])*fy
    # The birch image has its strongest contrast in the red channel.
    val=(colour@np.array([.67,.74,.22],np.float32))
    graph={}
    for j,face in enumerate(s.f):
        for e,b in enumerate(face):
            graph[b,face[(e+1)%3]]=(j,e)
    neighbours=[[] for _ in range(M)]
    for (b,c),(j,e) in graph.items():
        if (c,b) not in graph: continue
        k,l=graph[c,b]
        w=.018*(1+.3*(normal[j]@normal[k]))*np.linalg.norm(np.array(s.p)[b]-s.p[c])/.3
        neighbours[j].append((e,k,l,w))
    bestloss=1.e20
    for start in range(9):
        selected=(costs+rng.random(costs.shape)*(start*3)).argmin(1)
        for epoch in range(12):
            total=0
            for j in rng.permutation(M):
                loss=costs[j].copy()
                for e,k,l,w in neighbours[j]:
                    err=val[j,:,e]-val[k,selected[k],l,::-1]
                    loss+=w*(err**2).mean(axis=-1)
                selected[j]=loss.argmin()
                total+=loss[selected[j]]
            if epoch and total==previous:break
            previous=total
        if total<bestloss:
            bestloss=total;pick=selected.copy()
    out=X[np.arange(M),pick]
    print('score',bestloss,'density',np.sqrt(np.abs(np.linalg.det(out[:,1:]-out[:,:1]))/area).min())
    return out

if __name__=='__main__':
    s=sculpt.Model('bush')
    v=hedge(s,False)
    uv=choose(s,v)
    np.savetxt('revision/leaf-uv.txt',uv.reshape(-1,6),fmt='%.4f',header='UV corners in atlas pixels, top left origin. Refit with python3 paintfolds.py')
