"""Bake game colour into Blender's locked UVs. No lighting at run time."""
import numpy as np
from math import sin,cos,pi
from pigment import tone,ramp

def paint(m,ids,F,N,S,UV,img,faces,river):
    size=1024
    canvas=np.zeros((size,size,3))
    source=np.full((size,size),-1,dtype=int)
    # Draw in vector batches so continuity is evaluated at full resolution
    pixels=[];weights=[];indices=[]
    for j,(a,b,c) in enumerate(UV*size-.5):
        s,t=np.array([a,b,c]).min(0),np.array([a,b,c]).max(0)
        if np.prod(t-s)<1.e-8:continue
        y,x=np.mgrid[int(np.ceil(s[1])):int(t[1])+1,int(np.ceil(s[0])):int(t[0])+1].reshape(2,-1)
        if not len(x):continue
        M=np.stack((a-c,b-c),1)
        if abs(np.linalg.det(M))<1.e-10:continue
        w=np.linalg.inv(M)@(np.stack([x,y])-c[:,None])
        w=np.stack([*w,1-w.sum(0)],1);use=w.min(1)>=-1.e-7
        if use.any():
            pixels.append(np.stack([y[use],x[use]],1));weights.append(w[use]);indices.append(np.full(sum(use),j))
    y,x=np.concatenate(pixels).T
    J=np.concatenate(indices);W=np.concatenate(weights)
    source[y,x]=J
    err=J!=source[y,x]
    # The only permitted ties are samples on the exact edge of adjacent triangles.
    assert (W[err].min(1)<1.e-6).all(), "UVs overlap"
    # The underside and bevel are part of the same skin. Follow the
    # registered hinge so the shading does not move under animation.
    curl=np.zeros(len(m.p))
    for _,_,(a,b,c,d,e,f,g) in m.lift:
        curl[[e,f,g]]=[1,1,.38]
    for region in np.unique(S):
        indices=np.where(S[J]==region)[0]
        sel=F[J[indices]]
        inter=lambda a:np.einsum('ij,ijk->ik',W[indices],a[sel])
        p=inter(m.p[ids]);no=inter(N)
        no/=np.maximum(np.linalg.norm(no,axis=1)[:,None],1.e-8)
        par=m.param[ids].copy()
        if region.startswith(('arm','leg')):
            opening=[f[0] for tag,f in zip(m.tag,m.face) if tag and tag[:2]==(region,0)]
            for j,a in enumerate(opening):
                if region.startswith('arm'):par[ids==a]=[-cos((j-1)*pi/5),-6,-sin((j-1)*pi/5),-1]
                else:par[ids==a]=[sin((j-2)*pi/6),0,cos((j-2)*pi/6),-1]
        if region=='grass':
            par[ids<300]=[0,0,0,0]
        color=tone(faces if region=='head' else img,region,p,no,inter(par),river,faces)
        if region!='under':
            turn=W[indices]*curl[ids][sel]
            q=turn.sum(1)
            # Dull light on the turned lip, a broken dark edge under it.
            q+=.021*np.sin(p[:,0]*274+p[:,1]*154+p[:,2]*175)
            shade=38*ramp(.31,.84,q)-63*ramp(.85,1.,q)
            shade+=(ramp(.15,.45,q)*(1-ramp(.74,1,q)))*(9+6*np.sin(125*p[:,1]+119*p[:,2]))
            color+=shade[:,None]
        canvas[y[indices],x[indices]]=color
    mask=source!=-1
    for i in range(8):
        old=mask.copy()
        for axis in (1,0):
            for sign in (-1,1):
                use=~mask&np.roll(old,sign,axis)
                canvas[use]=np.roll(canvas,sign,axis)[use]
                mask[use]=True
    canvas[~mask]=[116,113,109]
    return canvas
