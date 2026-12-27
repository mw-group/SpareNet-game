"""Fit the loose span to a folded-back roll with the four existing payout frames."""
from rig import *
sticks=('gripR','gripL','back','belt','root')
idx=[names.index(n) for n in sticks]
span=coil.p[304:460].reshape(26,6,3)
cent=span.mean(1)
size=norm(np.diff(cent,axis=0),axis=1)
basis=(start@ib)[idx]
offset=coil.rest[304:460].reshape(26,6,4)
w=coil.w[304:460][:,idx].reshape(26,6,5)
arms=(np.einsum('kmn,ijn->ijkm',basis[:,:3],offset)@per)*1e3
piv=np.array([arms[i,:,k].mean(0) for k,i in enumerate([2,7,15,21,25])])
rels=arms-piv
def skew(p):
    x,y,z=np.moveaxis(p,-1,0)
    a=np.zeros_like(x)
    return np.stack((a,-z,y,z,a,-x,-y,x,a),-1).reshape((*p.shape,3))
def fit(goal,r,t,steps=130,extra=None,report=False):
    cols=24
    for loop in range(steps):
        vec=np.einsum('klm,ijkm->ijkl',r,rels)
        p=(w[...,None]*(vec+t)).sum(2)
        jr=np.concatenate((np.broadcast_to(I,vec[:,:,:4].shape+(3,)),-skew(vec[:,:,:4])*.007),axis=-1)
        jac=(w[:,:,:4,None,None]*jr).transpose(0,1,3,2,4).reshape(26,6,3,cols)
        c=p.mean(1);jc=jac.mean(1)
        q=p-c[:,None];jq=jac-jc[:,None]
        J=[];D=[]
        def add(a,target,weight):
            J.append((a*weight[...,None] if isinstance(weight,np.ndarray) else a*weight).reshape(-1,cols))
            D.append((target*weight).ravel())
        def length(d,j,l,k):
            val=norm(d,axis=-1)
            add(np.einsum('...i,...ij->...j',d/val[...,None],j),l-val,k)
        seg=np.diff(c,axis=0);js=np.diff(jc,axis=0)
        length(seg,js,size,(50/size)**.75*min(5.55,loop*.13+.25))
        add(jc,goal-c,np.array([.94]+[.27]*4+[.95]+[.31]*8+[.29]*4+[.17]*8)[:,None])
        # Keep each ring round and the tips of the turns open.
        length(q,jq,norm(span-cent[:,None],axis=2),.53)
        # Preserve orientation of the cross sections with respect to the centreline.
        sm=(np.roll(seg,1,0)+seg)
        for step in (0,1):
            u=q[step:25+step]; ju=jq[step:25+step]
            base=span[step:25+step]-cent[step:25+step,None]
            dot=np.einsum('ij,ikj->ik',seg,u)
            dt=np.einsum('ij,ikj->ik',np.diff(cent,axis=0),base)
            jd=np.einsum('ij,ikjl->ikl',seg,ju)+np.einsum('ijl,ikj->ikl',js,u)
            add(jd,dt-dot,.23/size[:,None])
        # Penalise backtracking across a section plane.
        nn=np.cross(q[:,1],q[:,0])
        jn=skew(q[:,1])@jq[:,0]-skew(q[:,0])@jq[:,1]
        rad=np.mean(norm(span-cent[:,None],axis=2),axis=1)
        for sl in [slice(1,None),slice(None,-1)]:
            dot=np.einsum('ij,ij->i',nn[sl],seg)/rad[sl]**2
            jd=(np.einsum('ij,ijl->il',seg,jn[sl])+np.einsum('ij,ijl->il',nn[sl],js))/rad[sl,None]**2
            add(jd,.41*size-dot,(dot<.41*size)*1.28)
        low=p[:,:,2]<1.0
        add(jac[:,:,2],1-p[:,:,2],low*5.)
        if extra:extra(p,jac,add)
        J=np.vstack(J);D=np.concatenate(D)
        d=np.linalg.solve(J.T@J+I24*.035,J.T@D).reshape(4,6)
        d*=min(.7,32/max(abs(d).max(),1e-8))
        t[:4]+=d[:,:3]
        for i,x in enumerate(d):
            if norm(x[3:])>1e-10:r[i]=rot(x[3:],norm(x[3:])*.007*180/pi)@r[i]
    if report:
        print('length',np.round(norm(seg,axis=1)/size,2))
        for i in range(26): print(i,*c[i].round().astype(int),'  low',round(min(p[i,:,2]),1),'  radius',np.round([norm(q[i],axis=1).min(),norm(q[i],axis=1).max()],1))
    return r,t,c
I24=np.eye(24)
goal=np.array([[-154,338,271],[-98,305,279],[-45,287,282],[21,268,281],[99,249,279],[130,260,277],
[155,319,268],[149,340,268],[134,352,270],[106,357,267],[80,353,259],[56,349,256],[29,339,251],
[-8,330,243],[-88,321,237],[-197,326,221],[-256,349,186],[-248,371,100],[-256,399,74],
[-246,425,45],[-207,459,29],[-141,514,26],[-77,576,20],[-27,587,20],[-9,594,20],[0,600,20]],float)
def solve(report=False):
    def limit(p,jac,add):
        dep=np.array([212,210,177,129,62])
        z=p[14:19,:,2]
        add(jac[14:19,:,2],dep[:,None]-z,2.5*(z<dep[:,None]))
        y=p[14:18,:,1]
        add(jac[14:18,:,1],308-y,1.2*(y<308))
        c=p.mean(1)
        J=jac.mean(1)
        add(J[21:24,2],21-c[21:24,2],1.6)
        add(J[[14,15]],np.array([[-87,323,232],[-198,327,222]])-c[[14,15]],.86)
        add(J[[7,10,12]],goal[[7,10,12]]-c[[7,10,12]],.52)
        add(J[6,0]-J[4,0],39-(c[6,0]-c[4,0]),1.3)
        add(J[6,1]-J[4,1],61-(c[6,1]-c[4,1]),.82)
        add(J[6,2]-J[4,2],-21-(c[6,2]-c[4,2]),1.18)
        add(J[0],goal[0]-c[0],1.2)
        add(J[0,2]-J[14,2],46-c[0,2]+c[14,2],1.5)
        add(J[2,2]-J[13,2],43-c[2,2]+c[13,2],1.4)
    r,t,c=fit(goal,np.array([lean(-45),yaw(-13),pitch(33),I,I]),np.r_[goal[[2,7,15,21]],piv[-1:]],report=report,extra=limit)
    return {n:pas(b,a,d) for n,a,b,d in zip(sticks[:-1],r,t,piv)},c
if __name__=='__main__':solve(True)
