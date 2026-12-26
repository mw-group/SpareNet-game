"""Contact solve for the cloth between the ankle and the underside of the cabin.
The original foot has four separate low patches. Its local Z can compress while
all the other components of its sole remain exactly where the animator put them.
"""
from ledger import Player,src,feetlist
import numpy as np
def geometry():
    g=Player(src)
    data={}
    for n in feetlist:
        chunks=[];masks=[]
        for k in (['legsB'] if n[3]=='B' else [n,'stub'+n[3:]]):
            p,faces,uv,w,j=g.ob[k]
            use=(p[:,0]*(-1 if n[-1]=='1' else 1)>.001)
            weights=np.stack([np.sum(w*(j==g.id[n+l]),1) for l in 'abc'],1)
            use&=weights.sum(1)>0
            chunks.append(np.column_stack((p[use],weights[use])))
        d=np.unique(np.vstack(chunks),axis=0)
        data[n]=d[:,:3],d[:,3:]
    return data
patterns=geometry()
def contain(n,B,T,H,K,A,hip,k,ank,u,v,w,ca,cb):
    # Decompose into the five unknowns: two offsets, two cloth scales and sole thickness.
    p,wt=patterns[n]
    a,b,c=wt.T
    loc=ank-.157*w[:,2]
    x=(p-H)@u.T
    y=(p-K)@v.T
    z=(p-A+[0,0,.157])@w.T
    rest=1-wt.sum(1)
    base=rest[:,None]*((p-[0,0,1.3])@T.T+B)+a[:,None]*hip+b[:,None]*k+c[:,None]*(loc+z-p[:,2,None]*w[:,2])
    change=np.column_stack((a,b,a*x[:,2],b*y[:,2],c*p[:,2]*w[2,2]))
    vals=np.array([0.,0.,ca,cb,1.])
    # Use low supporting planes of the belly fan and the outside bevel.
    # Iterate because varying a link's scale also changes the horizontal projection.
    def ceiling():
        pts=base+a[:,None]*x*vals[2]+b[:,None]*y*vals[3]+(c*p[:,2]*vals[4])[:,None]*w[:,2]
        pts[:,2]=0
        q=(pts-B)@T
        h=q[:,2]+1.3
        q+=(-h[:,None]+.98)*T[2,:]/T[2,2]
        X=np.abs(q[:,0]);Y=np.abs(q[:,1])
        deck=np.maximum(.916+.047*X,.92+.013*Y)
        cap=np.maximum.reduce((deck,1.004+.48*(X-2.198),.941+.82*(Y-1.831)))
        cap+=np.clip((np.maximum(X-2.52,Y-2.13))*2,0,2)
        return (cap-h)/T[2,2]-base[:,2]
    floor=.002-base[:,2]
    floor[c>.99]=-.003-base[c>.99,2]
    cost=np.array([.095,.15,.25,.32,.56])**2
    minimum=np.array([-.55,-.64,.085,.07,.045]);maximum=np.array([.45,.45,ca,cb,1.])
    step=change*cost
    norm=(step*change).sum(1)
    for it in range(2):
        hi=ceiling()
        for j in range(16):
            zz=change@vals
            err=np.maximum(zz-hi,floor-zz)
            i=err.argmax()
            if err[i]<.001:break
            off=hi[i]-zz[i] if zz[i]>hi[i] else floor[i]-zz[i]
            mask=((vals<=minimum+.00001)&(off*step[i]<0))|((vals>=maximum-.00001)&(off*step[i]>0))
            direction=step[i].copy();direction[mask]=0
            det=direction@change[i]
            if det<.0000001:break
            vals=np.clip(vals+direction*(off/det),minimum,maximum)
        if j==0:break
    # In a full fold the rag can flatten, but the ground is an absolute stop.
    residual=floor-change@vals
    if residual.max()>.0005:
        shift=((residual/(a+b+1e-10))[a+b>.02]).max()
        vals[:2]+=max(shift,0)
    return vals
