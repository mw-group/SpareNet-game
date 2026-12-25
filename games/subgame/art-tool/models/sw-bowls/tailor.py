"""Compute vertical constraint on the folded cloth over the bowl.
The lip is a planar annulus. Intersect the projections and interpolate depth."""
import numpy as np
from sculpt import *
from rig import curve
from acting import controls,cloth,correction
def touch(skins,D):
    correction.clear()
    F,T=D['body'][:2];G,L=D['table'][:2]
    corner=np.array(skins[0].V)[F[T=='corner']]
    china=np.array(skins[1].V)[G[L=='bowl']]
    top=china[(np.abs(china.mean(1)[:,0])<96)&(china[:,:,2].min(1)>432)]-B0
    def gap(tri):
        # candidates for minimum height in convex intersections of two triangles
        depths=[]
        def within(P,U,query):
            M=U[:,1:,:2]-U[:,:1,:2]
            safe=np.abs(np.linalg.det(M))>1e-6
            q=U[safe]
            bar=np.einsum('qki,qij->qkj',P[None,:,:2]-q[:,:1,:2],np.linalg.inv(M[safe]))
            w=np.dstack([1-bar.sum(2),bar])
            ok=(w>=-1e-7).all(2)
            heights=np.einsum('ijk,ik->ij',w,q[:,:,2]) if query else np.broadcast_to(P[None,:,2],ok.shape)
            if ok.any():depths.append(heights[ok].min())
        within(top.reshape(-1,3),tri,True);within(tri.reshape(-1,3),top,False)
        a,b=tri.reshape(-1,3),top.reshape(-1,3)
        u=np.roll(tri,-1,axis=1).reshape(-1,3)-a
        v0=np.roll(top,-1,axis=1).reshape(-1,3)-b
        d=b[None,:,:]-a[:,None,:]
        cross=lambda a,b:a[...,0]*b[...,1]-a[...,1]*b[...,0]
        den=cross(u[:,None,:],v0[None,:,:])
        mask=abs(den)>1e-8;den[~mask]=1.
        t=cross(d,v0[None,:,:])/den
        s=cross(d,u[:,None,:])/den
        mask&=(s>=0)&(s<=1)&(t>=0)&(t<=1)
        if mask.any():depths.append((a[:,2,None]+u[:,2,None]*t)[mask].min())
        return min(depths)-73 if depths else 0.
    offsets={}
    for t in range(31,91):
        bowl=controls('stay',t)[-1]
        p,R=cloth('stay',t,0,bowl)
        offsets[t]=(.8-gap(corner@R.T+p-bowl)) if 41<=t<=79 else max(0,3-gap(corner@R.T+p-bowl))
    for t in offsets:
        offsets[t]+=12*(max(0,1-abs(t-37.5)/3.5)+max(0,1-abs(t-82.5)/3.5))
        # Ease over the far and near facets as the hand changes direction.
        offsets[t]+=3.5*max(0,1-abs(t-59.25)/2.5)+3.5*max(0,1-abs(t-72.75)/2.5)
    correction.update(offsets)
    print('cloth travel',np.round(list(offsets.values()),1))

