"""Fit the flexible seams. Project overstrained edges onto length bounds across the actual poses."""
from strain import edges,samples
from core import *
def refit(m,iterations=215,log=False):
 T=samples()[:,:,:3];p=m.p.copy();w=m.w.copy()
 e=edges(m);a,b=e.T;N=len(p)
 lead=['bib','breast','belly','hip','hem','slab','sleeve','elbow','shell','shin','knee']
 f=m.f[[x.rstrip('LR-1') in lead for x in m.label]]
 # convert edges to sortable keys
 z=np.sort(np.vstack([f[:,[k,(k+1)%3]] for k in range(3)]),axis=1)
 rigid=np.isin(a*N+b,z[:,0]*N+z[:,1])
 target=np.where(rigid,1.061,1.905)
 wm=(w>0).astype(float);pr=np.zeros_like(p)
 if m.name=='plate-legs':
    for i,(x,y,z) in enumerate(p):
        k='L' if x>0 else 'R';leg='leg'+k;shin='shin'+k
        side=i>=293;r=(i-41-side*252)//12
        if i<41:wm[i,[bones.index(t) for t in ('hips','legL','legR')]]=1
        elif r<=1:wm[i,[bones.index(t) for t in ('hips',leg)]]=1
        elif r<=7:wm[i,[bones.index(t) for t in (leg,shin)]]=1
        elif 11<=r<=14:wm[i,[bones.index(t) for t in (shin,'foot'+k)]]=1
        if i<41 or r<=3 or r in (12,13,14):pr[i]=1
        if i==40:pr[i]=3
 elif m.name=='plate-arms':
    for i,(x,y,z) in enumerate(p):
        k='L' if x>0 else 'R';r=(i%228-108)//12
        if r in (1,2,3,4,5,6):wm[i,[bones.index(t) for t in ('arm'+k,'fore'+k)]]=1
        if r in (1,5,8,9):pr[i]=1
        if r in (8,9):wm[i]=0;wm[i,[bones.index(t) for t in ('fore'+k,'hand'+k)]]=1;w[i]=0;w[i,bones.index('fore'+k)]=1
        if r<0:wm[i]=0
 else:
    for i,(B,r,j) in m.fields.items():
        if abs(B)==2:
            if r<3 or min(j,12-j)<3 or r in (5,6,9,10):pr[i]=.8
            if r>=11:pr[i]=0
        else:
            if r in (8,9,10,11,12,13,14,15,16):wm[i,[bones.index(t) for t in ('hips','chest','spine')]]=1
            if r in (9,12,13,14,15,16,17):pr[i]=.7
            if r==17 and B==1:
                if j<2 or j>18:wm[i,bones.index('skirtB')]=1
            if r==17 and B<0:wm[i,[bones.index('hips'),bones.index('skirtB')]]=1
            if B==-1 and r>=18:wm[i]=0
 mask=wm.sum(1)>1
 wm[~mask]=0
 col=np.where(wm.any(0))[0]
 wm=wm[:,col];L=wm.sum(1,keepdims=True).clip(1)
 w1=w[:,col];X0=w1.copy()
 # Each projection changes two endpoint weights in their local simplex.
 # Apply the weighted average of all incident corrections.
 Z=T[:,col]
 def deform():
    return (w@T.reshape(len(T),len(bones),12).transpose(1,0,2).reshape(len(bones),-1)).reshape(N,-1,3,4)@np.c_[p,np.ones(N)][:,None,:,None]
 E=np.where((wm.sum(1)[a]+wm.sum(1)[b]+pr[a,0]+pr[b,0])>0)[0]
 for it in range(iterations):
    if it%8==0:I=E
    if not len(I):continue
    D=deform()[:,:,:,0]
    U,V=e[I].T
    d=p[U]-p[V];l=np.linalg.norm(d,axis=1)
    q=D[U]-D[V]
    ll=np.einsum('ijk,ijk->ij',q,q)
    t=ll.argmax(1)
    mx=np.sqrt(ll[np.arange(len(t)),t])
    over=mx-l*target[I]
    if log and it in [0,16,40,80,iterations-1]:
        i=(mx/l-target[I]).argmax();print(it,round((mx/l-target[I])[i],4),sum(over>.1),e[I[i]])
    good=over>.00001
    I=I[good];t=t[good];err=over[good]
    if not len(I):continue
    Q=q[good,t]/mx[good,None];d0=d[good]/l[good,None]*target[I,None]
    J=np.einsum('ij,ibjk->ibk',Q,Z[t])
    jac=[];den=0
    # lengths in mm, weights scaled by 1/125
    for x in e[I].T:
        dw=(J[:,:,:3]*p[x,None,:]).sum(2)+J[:,:,3]
        A=wm[x]
        dw=A*(dw-(A*dw).sum(1,keepdims=True)/L[x])/128
        bad=(dw*(1 if not jac else -1)>0)&(w1[x]<.00001)
        if bad.any():
            A=A*~bad;dw=A*(dw-(dw*A).sum(1,keepdims=True)/np.maximum(1,A.sum(1,keepdims=True)))
        dp=(np.einsum('ij,ijk->ik',w[x],T[t,:,:,:3].transpose(0,1,2,3).reshape(len(x),len(bones),9)).reshape(-1,3,3).transpose(0,2,1)@Q[:,:,None])[:,:,0]-d0
        dp*=pr[x]*.50
        den+=np.square(dw).sum(1)+np.square(dp).sum(1)
        jac.append(np.c_[dp,dw])
    dx=np.zeros((N,3+len(col)));n=np.zeros(N)
    fac=err/np.maximum(.03,den)
    for x,A,sign in zip(e[I].T,jac,[-1,1]):
        np.add.at(dx,x,sign*A*fac[:,None]);np.add.at(n,x,1)
    sel=n>0
    dx=dx[sel]*(1.28/n[sel,None])
    p[sel]+=dx[:,:3]*pr[sel]*.50
    w1[sel]+=dx[:,3:]/128
    w1.clip(min=0,out=w1)
    w1[mask]/=np.maximum(.0001,w1[mask].sum(1,keepdims=True))
    w[:,col]=w1
 m.p=p;m.w=w
 if log:print('offset max',np.abs(X0-w1).max(),np.max((m.w>0).sum(1)))
