"""Match eight painted silhouettes by adjusting the hand-laid proxy cages.

Fit in projection space. Closest points pull each low contour toward the
corresponding high contour and vice versa. Retain a rest-pose penalty to avoid
collapsing the stem and constrain the adjustments below the ground plane.
"""
import numpy as np
from math import pi,cos,sin
def edges(f):
    adj={}
    for i,face in enumerate(f):
        for a,b in zip(face,(face[1],face[2],face[0])):
            adj.setdefault(tuple(sorted((a,b))),[]).append(i)
    return np.array(list(adj)),np.array([(i[0],i[-1]) for i in adj.values()])

def visible(p,f,e,j):
    a,b,c=(p[f[:,i]] for i in range(3))
    forward=np.cross(b-a,c-a)[:,2]>0
    lines=e[forward[j[:,0]]!=forward[j[:,1]]]
    s,t=p[lines].transpose(1,0,2)
    n=np.ceil(np.linalg.norm(s[:,:2]-t[:,:2],axis=1)*10).astype(int).clip(1,45)
    i=np.repeat(np.arange(len(n)),n)
    x=((np.arange(len(i))-np.repeat(np.cumsum(n)-n,n)+.5)/n[i])[:,None]
    pts=s[i]*(1-x)+t[i]*x
    # reject occluded edges
    z=pts[:,2]
    a,b,c=a[forward],b[forward],c[forward]
    D=b-a;E=c-a
    det=D[:,0]*E[:,1]-D[:,1]*E[:,0]
    dx=pts[:,0,None]-a[:,0];dy=pts[:,1,None]-a[:,1]
    u=(E[:,1]*dx-E[:,0]*dy)/det;v=(D[:,0]*dy-D[:,1]*dx)/det
    occl=(u>0)&(v>0)&(u+v<1)&(a[:,2]+D[:,2]*u+E[:,2]*v>z[:,None]+1.e-4)
    keep=(~occl.any(1))&(pts[:,1]>-.36)
    return pts[keep,:2],lines[i[keep]],x[keep]

def improve(hi,lo,stiff=1.7,amount=.85,niter=6):
    f=np.array([i for i,u in hi.tri()]);g=np.array([i for i,u in lo.tri()])
    e,j=edges(f);h,k=edges(g)
    v=np.array(hi.v)
    start=np.array(lo.v);q=start.copy()
    views=[]
    for angle in np.arange(8)*pi/8:
        M=np.array([[cos(angle),sin(angle),0],[0,0,1],[sin(angle),-cos(angle),0]]).T
        pts,_,_=visible(v@M,f,e,j);views.append((M,pts))
    # hold the subgrade vertices and keep the fitted vertices in the envelope
    damp=(1+20*(start[:,2]<-.2)).repeat(3)*stiff
    size=len(q)
    for _ in range(niter):
        H=np.diag(damp);rhs=(start-q).ravel()*damp
        for M,pts in views:
            p,ed,t=visible(q@M,g,h,k)
            dist=(pts[:,0,None]-p[:,0])**2+(pts[:,1,None]-p[:,1])**2
            ai=dist.argmin(1)
            pairs=np.r_[ai,np.arange(len(p))]
            target=np.vstack([pts,pts[dist.argmin(0)]])
            error=target-p[pairs]
            b=np.zeros((len(pairs),size));i=np.arange(len(pairs))
            b[i,ed[pairs,0]]=1-t[pairs,0];b[i,ed[pairs,1]]=t[pairs,0]
            A=(b[:,None,:,None]*M.T[None,:2,None,:]).reshape(-1,3*size)
            H+=A.T@A;rhs+=A.T@error.ravel()
        d=np.linalg.solve(H,rhs).reshape(-1,3)
        q=np.clip(q+amount*d,start.min(0),start.max(0))
    lo.v=list(q)
    lo.fit([start.min(0),start.max(0)])
