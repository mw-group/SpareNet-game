"""Refine the painted joint gradients with an edge-strain fit to the source actions."""
import numpy as np
from model import verts,weights,faces
import preview
def refine(rig):
    samples=dict(air=[1],cheer=[3,15,21],lean=range(1,32,2),wait=[3,31],fall=range(1,52,2),stunt=[3,5,13])
    transforms=[]
    bones=[b.name for b in rig.data.bones]
    for name,times in samples.items():
        for t in times:
            preview.pose(rig,name,t)
            transforms.append([rig.pose.bones[b].matrix@rig.data.bones[b].matrix_local.inverted() for b in bones])
    preview.pose(rig,None,0)
    n=next(i for i,w in enumerate(weights) if 'frame' in w)
    W=np.array([[w.get(b,0) for b in bones] for w in weights[:n]])
    P=np.array(verts[:n])
    T=[f[0] for f in faces if max(f[0])<n]
    # one and two ring edge lengths, with extra restraints across bent joints
    adj=[set() for i in P]
    for t in T:
        for i in t:adj[i].update(t)
    mask=W>0
    for i,s in enumerate(adj):
        if not s:continue
        if len(weights[i])==1 and 'head' not in weights[i]:
            here=set(k for j in s for k in weights[j] if weights[j][k]>.08)
            if len(here)==2:
                for k in here:mask[i,bones.index(k)]=True
    bi=np.argsort(~mask,axis=1)[:,:2]
    valid=np.sum(mask,axis=1)>1
    bi[~valid,1]=bi[~valid,0]
    K=np.arange(n);w0=W[K,bi[:,1]]*valid
    A=np.einsum('sbjk,ik->sibj',np.array(transforms)[:,:,:3,:],np.column_stack([P,np.ones(n)]))
    base=A[:,K,bi[:,0],:]
    delta=A[:,K,bi[:,1],:]-base
    links=[]
    for i,s in enumerate(adj):
        for j in sorted(set(k for m in s for k in adj[m])):
            if j>i and (valid[i] or valid[j]) and np.linalg.norm(P[i]-P[j])>.006:
                links.append((i,j,1 if j in s else .28))
    U,V,prior=np.array(links).T
    U=U.astype(int);V=V.astype(int)
    length=np.linalg.norm(P[U]-P[V],axis=1)
    B=base[:,U]-base[:,V]
    L=delta[:,U];R=delta[:,V]
    w=w0.copy();m=0;r=0
    # keep cross-sectional area at tight bends including the rapidly rolling fall
    I,J,H=np.array([tri for tri in T if valid[list(tri)].any()]).T
    area=np.linalg.norm(np.cross(P[J]-P[I],P[H]-P[I]),axis=1)
    def barrier(w):
        pts=base+delta*w[:,None]
        AB=pts[:,J]-pts[:,I];AC=pts[:,H]-pts[:,I]
        N=np.cross(AB,AC)
        sq=(N*N).sum(2)
        t,k=np.nonzero(sq<(.39*area)**2)
        if not len(k):return 0
        normal=N[t,k]
        d=np.sqrt(sq[t,k])
        f=normal*((d/area[k]-.39)/(d*area[k]*np.maximum(.24,d/area[k])))[:,None]
        b=np.cross(AC[t,k],f);c=np.cross(f,AB[t,k])
        g=0
        for i,v in ((I,-b-c),(J,b),(H,c)):
            g+=np.bincount(i[k],(delta[t,i[k]]*v).sum(axis=1),n)
        return g

    for step in range(110):
        D=B+L*w[U,None]-R*w[V,None]
        d=np.sqrt((D**2).sum(axis=2)+1.e-9)
        strain=d/length-1
        err=prior*(strain+.54*strain**3)/(d*length)
        C=D*err[:,:,None]
        reduction=np.bincount(U,np.sum(C*L,axis=(0,2)),n)-np.bincount(V,np.sum(C*R,axis=(0,2)),n)
        grad=reduction/len(transforms)*2.8+4*(w-w0)+barrier(w)*.52
        m=m*.83+.17*grad;r=r*.95+.05*grad**2
        w-=.024*(1-step/117)*m/(np.sqrt(r)+1.e-5)
        w=np.clip(w,np.maximum(0,w0-.30),np.minimum(1,w0+.30))
    # Resolve nearly collinear corners where an elbow rotates through 180 degrees.
    # Test small changes only on vertices of the most compressed triangles.
    sub=np.array([I,J,H]).T
    for turn in range(52):
        pts=base+delta*w[:,None]
        quality=np.linalg.norm(np.cross(pts[:,J]-pts[:,I],pts[:,H]-pts[:,I]),axis=2)/area
        limit=quality.min()
        if limit>.24:break
        worst=np.where(quality.min(axis=0)<.24)[0]
        if turn==0: skip=set()
        ii=sorted([i for i in worst if i not in skip],key=lambda k:quality[:,k].min())
        if not ii:break
        i=ii[0]
        best=0;choice=None
        for k in sub[i]:
            if not valid[k]:continue
            row=np.where((sub==k).any(axis=1))[0]
            tr=sub[row]
            p=pts[:,tr]
            q=np.unique(np.clip(w[k]+np.linspace(-.33,.33,33),max(w0[k]-.365,0),min(w0[k]+.365,1)))
            q=np.r_[w[k],q]
            d=p[None,:,:,:,:]+(q-w[k])[:,None,None,None,None]*delta[:,k][None,:,None,None,:]*(tr==k)[None,None,:,:,None]
            ar=np.linalg.norm(np.cross(d[:,:,:,1]-d[:,:,:,0],d[:,:,:,2]-d[:,:,:,0]),axis=3)/area[row]
            score=.66*ar.min(axis=(1,2))-.5*np.square(np.maximum(.24-ar,0)).sum(axis=(1,2))-.14*(q-w0[k])**2-.11*(q-w[k])**2-.08*np.maximum(0,ar.max(axis=(1,2))-2.35)**2
            gain=score.max()-score[0]
            if gain>best:best=gain;choice=(k,q[score.argmax()])
        if not choice:skip.add(i)
        else:w[choice[0]]=choice[1]
    print('fit minimum area',limit)
    for i in np.where(valid)[0]:
        a,b=[bones[j] for j in bi[i]]
        weights[i]={k:v for k,v in [(a,float(1-w[i])),(b,float(w[i]))] if v>0}
    print('fitted',len(links),'edge distances over',len(A),'poses')
