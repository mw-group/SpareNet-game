"""Fit the body-to-root falloff in the authored poses.

The little feet must stay planted during a very large squash and stretch.
For each triangle, constrain changes along all three of its altitudes in
the joint frames. Fit a smooth bounded scalar blend using projected descent.
"""
import numpy as np
import sprig as m
import rig
def smooth(x):
    t=np.clip(x,0,1)
    return t*t*(3-2*t)
def fit(arm):
    P=m.P/1000
    n=len(P)
    x,y,z=P.T
    foot=np.array([key.startswith('foot') for key in m.parts])
    q=smooth((.198-z)/.166)
    side=smooth((abs(x)-.014)/.086)
    side[foot]=1
    fixed=np.where(x<0,'L','R')
    low=np.zeros((n,5))
    low[:,0]=1-side
    low[:,1]=side*(x<0)*(1-q)
    low[:,2]=side*(x<0)*q
    low[:,3]=side*(x>=0)*(1-q)
    low[:,4]=side*(x>=0)*q
    selected=(z<.426)&(np.array([s=='seed' or s.startswith('foot') for s in m.parts]))
    tri=m.faces[selected[m.faces].any(1)]
    order=np.concatenate([np.roll(tri,k,axis=1) for k in range(3)])
    i,j,k=order.T
    v=P[k]-P[j]
    r=np.sum((P[i]-P[j])*v,axis=1)/np.sum(v*v,axis=1)
    w=np.stack([np.ones(len(r)),r-1,-r],axis=1)
    alt=np.sum(P[order]*w[:,:,None],axis=1)
    length=np.linalg.norm(alt,axis=1)
    unit=alt/length[:,None]
    # Preserve soles, cheeks and the arc beneath the mouth.
    pref=smooth((z-.037)/.33)
    pref=np.maximum(pref,(1-side)*.45)
    pref[~selected]=1
    ceiling=np.where(foot,np.clip((z-.033)*6.5,0,1),1)
    floor=np.where(selected,np.maximum(smooth((z-.24)/.173),np.where(foot,0,.13)),1)
    bones=['root','legL','footL','legR','footR']
    rows=[];contacts=[]
    for name,f in [('notice',9),('rest',1),('rest',6),('run',4),('run',9),('wind',19),('wind',10),('leap',9),('hit',1),('dazed',22),('dazed',1),('walk',6),('walk',15)]:
        rig.action(arm,name,f)
        def trans(name):
            b=arm.pose.bones[name]
            return np.array(b.matrix@b.bone.matrix_local.inverted())[:3]
        hi=trans('body')
        lo=np.einsum('ij,jkl->ikl',low,np.array([trans(b) for b in bones]))
        bottom=np.einsum('ijk,ik->ij',lo,np.c_[P,np.ones(n)])
        top=P@hi[:,:3].T+hi[:,3]
        blend=lo[:,:,:3]*(1-pref[:,None,None])+hi[:,:3]*pref[:,None,None]
        aim=np.einsum('ijk,ik->ij',blend[order].mean(1),unit)
        aim/=np.linalg.norm(aim,axis=1)[:,None]
        # Projection of the deformed triangle height onto the intended direction.
        const=np.sum(bottom[order]*w[:,:,None],axis=1)/length[:,None]
        coeff=(top-bottom)[order]*(w/length[:,None])[:,:,None]
        D=(aim[:,None,:]*coeff).sum(2)
        b0=(const*aim).sum(1)
        rows.append((D,b0,const,coeff,aim))
        if name in ('rest','wind') and f in (1,19):
            # Keep the root bundles outside the chin in both directions.
            u=np.flatnonzero(foot&(z>.012)&(z<.11)&(y<-.092))
            v=np.flatnonzero((~foot)&(z<.360)&(y<-.133))
            a,b=np.meshgrid(u,v)
            ok=abs(x[a]-x[b])<.071
            a=a[ok];b=b[ok]
            inds=np.stack((a,b,a),axis=1)
            d=np.array([0,.38,.925]) if name=='wind' else np.array([0,-.05,1])
            hgt=.078
            linear=(top-bottom)@d/hgt
            val=bottom@d/hgt
            gap=.017-abs(x[b]-x[a])*.17
            contacts.append((inds,linear[inds]*[-1,1,0],val[b]-val[a]-gap/hgt))
    rig.action(arm,None,1)
    D,base,U,V,T=[np.vstack([row[l] if l!=1 else row[l][:,None] for row in rows]) for l in range(5)]
    base=base.ravel()
    ix=np.tile(order,(len(rows),1))
    I=ix.ravel()
    V=V.reshape(-1,3,3)
    ci,cd,cb=[np.concatenate(r) for r in zip(*contacts)]
    def axpy(a,b):return np.bincount(I,(a*b[:,None]).ravel(),minlength=n)
    diag=np.bincount(I,(V*V).sum(2).ravel(),minlength=n)
    diag+=np.bincount(ci.ravel(),(cd*cd).ravel(),minlength=n)
    A=np.clip(pref.copy(),floor,ceiling)
    start=A.copy()
    vel=0
    for it in range(320):
        # Smooth gradients, then raise the price of inversion.
        g=[.3,.1,.025,.004][min(3,it//80)]
        a=A+vel*.78
        vals=a[ix]
        disp=U+np.einsum('ijk,ij->ik',V,vals)
        proj=np.einsum('ij,ij->i',T,disp)
        loss=np.minimum(proj-.23,0)+.14*np.maximum(proj-2.,0)
        grad=axpy(D,loss)+g*(np.bincount(I,np.einsum('ijk,ik->ij',V,disp-T).ravel(),minlength=n)+30*(a-pref))
        penalty=np.minimum(cb+(cd*a[ci]).sum(1),0)
        grad+=np.bincount(ci.ravel(),(cd*penalty[:,None]).ravel(),minlength=n)
        old=A
        A=np.clip(a-.53*grad/(diag*(.65+g)+g*30),floor,ceiling)
        vel=A-old
    print('penalty',penalty.min())
    print('min projected stretch',round(float(proj.min()),3),'violations',np.sum(proj<0))
    for j in np.flatnonzero(selected):
        m.weights[j]={'body':A[j],**{bone:ww*(1-A[j]) for bone,ww in zip(bones,low[j]) if ww>0}}
    # Let the face ride a little higher in the large forward squash.
    for i in np.flatnonzero((np.array(m.parts)=='seed')|(np.array(m.parts)=='eye')):
        a=.162*smooth((-y[i]-.157)/.095)*smooth((.25-abs(x[i]))/.084)*smooth((.829-z[i])/.21)*smooth((z[i]-.217)/.18)
        if a:
            w=m.weights[i]
            w['body']-=a
            w['root']=w.get('root',0)+a
