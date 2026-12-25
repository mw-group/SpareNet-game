"""Fit joint falloff to a set of extremes of the actual actions."""
import numpy as np
from pose import names,getposes
import sculpt as S
def smooth(x):
    a=np.clip(x,0,1)
    return a*a*(3-2*a)
def solve(obj,orig,tags):
    rest=np.array(S.verts)
    allw=np.zeros((len(rest),len(names)))
    for i,w in enumerate(S.weights):
        for bone,v in w.items():allw[i,names.index(bone)]=v
    def setval(i,**kw):
        allw[i]=0.
        for b,v in kw.items():allw[i,names.index(b)]=v
    # Blend into the pelvis from the thighs
    vary=np.zeros_like(allw,bool)
    for j in range(len(rest)):
        x,y,z=rest[j]
        if j<144 or 168<=j<503 or 503<=j<563:
            if z<605:
                fore=y<52
                dist=abs(y-(-165 if fore else 283))
                q='fore' if fore else 'hind'
                s=S.lr(1 if x>=0 else -1)
                if 176<=j<=337 or 341<=j<=502:
                    upper=q+s;lower=q+'low'+s
                    if allw[j,names.index(upper)]+allw[j,names.index(lower)]>.01:
                        pct=allw[j,names.index(lower)]
                        w=.11 if z<=270 else np.interp(z,[270,330,380,430],[.11,.16,.36,.59])
                        setval(j,body=w,**{upper:(1-w)*(1-pct),lower:(1-w)*pct})
                        if z>=290:
                            vary[j,[1,names.index(upper)]]=True
                        continue
                mag=.51*smooth((574-z)/175)*smooth((220-dist)/113)
                if abs(x)<.1:
                    setval(j,body=1-mag,**{q+'R':mag/2,q+'L':mag/2})
                    vary[j,[1,names.index(q+'R'),names.index(q+'L')]]=True
                else:
                    setval(j,body=1-mag,**{q+s:mag})
                    vary[j,[1,names.index(q+s)]]=True
        if 880<=j<=920:
            v=np.interp((j-880)//8,[0,1,2,3,4,5],[.12,.33,.47,.52,.53,.53])
            setval(j,head=1-v,earR=v)
    for k,row in enumerate(S.B):
        for h,i in enumerate(row):
            j=min(h,len(row)-h)
            if j>5:continue
            if k>=3 or j<3:
                w=[.03,.11,.22,.38,.55,.71,.80][k]*np.interp(j,[0,1,2,3,4,5],[1,.89,.7,.52,.26,.01])
                q=allw[i]*(1-w)
                q[2]=w*.62;q[3]=w*.38
                allw[i]=q/q.sum()
                vary[i,1:4]=True
                if vary[i].sum()>4:vary[i,2]=False;allw[i,1]+=allw[i,2];allw[i,2]=0
    for k,row in enumerate(S.N):
        for j,i in enumerate(row):
            h=min(j,len(row)-j)
            n=np.interp(h,[0,2,4,6,8],[[.61,.48,.27,.17,.16],[.67,.61,.43,.26,.26],[.65,.62,.47,.28,.27],
                [.61,.65,.60,.50,.48],[.57,.58,.57,.49,.49],[.38,.38,.43,.45,.47],[.13,.15,.21,.23,.26]][k])
            b=np.interp(h,[0,2,4,6,8],[[.17,.26,.61,.80,.82],[.12,.17,.39,.62,.69],[.11,.16,.37,.60,.68],
                [.07,.10,.19,.35,.40],[.07,.10,.19,.34,.39],[.05,.07,.12,.19,.22],[.03,.03,.05,.08,.11]][k])
            setval(i,body=b,neck=n,head=1-n-b)
            vary[i,1:4]=True
    for j in range(1076,1121):
        setval(j,body=.087,neck=.64,head=.273)
        vary[j,1:4]=True
    for j in range(692,839):
        if j in S.N[-1]:continue
        x,y,z=rest[j]
        if z<958 and y>-560:
            v=smooth((960-z)/112)
            setval(j,body=v*.025,neck=v*.088,head=1-v*.113)
            vary[j,1:4]=True
    # Additional throat flexion near the brisket
    for j in [*range(0,146),*range(503,518),*range(533,548),*range(176,202),*range(341,367),168,169,173,338]:
        x,y,z=rest[j]
        if y<-45 and z>255:
            if vary[j].sum()<4:vary[j,3]=True
            if not vary[j].any():vary[j,1]=True
            if z<395:
                vary[j,1]=True
                if vary[j].sum()<4:vary[j,2]=True
            if (vary[j] | (allw[j]>0)).sum()>4:vary[j,2]=False
    for j in [0,24,48,72,96,120,144]:
        vary[j]=False;vary[j,1:4]=True
        allw[j,1]+=allw[j,4:].sum();allw[j,4:]=0
    # Parameterise the blended foreleg roots against the body. This keeps
    # the skinning solver stable when a leg swings against the neck.
    w0=allw.copy()
    acts=getposes()
    pose=np.concatenate([acts[t][idx] for t,idx in [('graze',[0,6,19,33]),('run',[0,1,2,3,4,5,6]),('hop',[4,6]),('walk',[0,6]),('talk',[4,9])]],axis=0)
    # Original oriented triangles and a target local rotation field
    tris=np.array(orig)[np.array([p.vertices[:] for p in obj.data.polygons])]
    edges=np.array(orig)[np.array([p.vertices[:] for p in obj.data.edges])]
    N=len(rest)
    def dot(a,b):return np.sum(a*b,axis=-1)
    def lenv(a):return np.sqrt(dot(a,a)+1e-9)
    def norm(a):return a/lenv(a)[...,None]
    tri=tris[vary[tris].any(axis=(1,2))]
    ed=edges[vary[edges].any(axis=(1,2))]
    i,j,k=tri.T; a,b=ed.T
    n0=np.cross(rest[j]-rest[i],rest[k]-rest[i])
    area=lenv(n0)
    nref=np.einsum('pbxy,tb,ty->tpx',pose[:,:,:,:3],w0[tri].mean(axis=1),norm(n0),optimize=True)
    nref=norm(nref)
    elen=lenv(rest[a]-rest[b])
    pref=np.concatenate([rest,np.ones((N,1))],axis=-1)
    samp=np.einsum('pbxy,vy->vbpx',pose,pref,optimize=True)
    anch=np.argmax(allw,axis=1)
    anch[176:184]=1
    anch[341:349]=1
    va,vb=np.nonzero(vary)
    use=vb!=anch[va];va=va[use];vb=vb[use]
    jac=samp[va,vb]-samp[va,anch[va]]
    unit=1/np.maximum(58,lenv(jac).max(axis=1))
    jac*=unit[:,None,None]
    target=np.einsum('ib,ibpx->ipx',w0,samp)
    # A contour guide to open the inside of the bend in graze
    guide=target[:,:4].copy()
    strength=np.zeros_like(guide)
    def guidepoint(j,y,z,wt):
        guide[j,:,1:]=[y,z]
        strength[j,:,1]=wt;strength[j,:,2]=wt*.72
    for k,row in enumerate(S.B[:6]+S.N):
        for s in [1,-1]:
            for h in range(4):
                i=row[h*s]
                yy=[-120,-119,-119,-127,-140,-161,-188,-204,-212,-243,-246,-266,-288][k]
                zz=[341,371,407,441,456,434,407,390,371,304,292,245,197][k]
                if h==1: yy-=11;zz+=11
                if h==2: yy-=min(22,k*4);zz+=[5,10,12,24,24,28,32,34,34,34,36,40,43][k]
                if h==3:yy-=5;zz+=89
                if h<3:guidepoint(i,yy,zz,2.9)
    for s in [0,30]:
        for i in range(508+s,513+s):
            guidepoint(i,-150,446,1.6)
    for base in [176,341]:
        for j in range(32):
            i=base+j
            x,y,z=rest[i]
            guidepoint(i,[-58,-84,-111,-137][j//8]+(y+164)*.72,z-54,[2,1.55,1,.33][j//8])
    for i in range(1076,1121):
        x,y,z=rest[i]
        guidepoint(i,-202-(z-621)*.38+(y+498)*.78,239+(y+498)*.42+(z-621)*.84,7.2)
    i,j,k=tri.T; a,b=ed.T
    # group by vertex once for summing force contributions
    keys=np.concatenate([i,j,k,a,b])
    order=np.argsort(keys)
    unique,first=np.unique(keys[order],return_index=True)
    grad=np.zeros_like(target)
    val=np.zeros(len(va));m=v=0
    for it in range(235):
        pos=target.copy()
        np.add.at(pos,va,jac*val[:,None,None])
        d=pos[a]-pos[b];l=lenv(d)
        diff=l-elen[:,None]
        off=np.maximum(0,l-elen[:,None]*1.40)-np.maximum(0,elen[:,None]*.64-l)
        f=d*((.14*diff+off*3)/np.maximum(l,1))[:,:,None]
        u=pos[j]-pos[i];vv=pos[k]-pos[i]
        r=dot(np.cross(u,vv),nref)/area[:,None]
        coeff=np.minimum(r-.48,0)*3.8
        g=nref*coeff[:,:,None]
        fb=np.cross(vv,g);fc=np.cross(g,u)
        grad[unique]=np.add.reduceat(np.concatenate([-fb-fc,fb,fc,f,-f])[order],first,axis=0)
        grad+=(pos-target)*.017
        grad[:,:4]+=(pos[:,:4]-guide)*strength
        G=(jac*grad[va]).sum(axis=(1,2))
        m=.84*m+.16*G;v=.96*v+.04*G*G
        val-=(3.25*(1-it/244)**1.45+.18)*m/(np.sqrt(v)+.05)
        val=np.maximum(val,-w0[va,vb]/unit)
        excess=np.bincount(va,val*unit,minlength=N)-w0[np.arange(N),anch]
        active=(val>0)
        val-=np.maximum(excess[va],0)*active/np.maximum(1,np.bincount(va,active.astype(float),minlength=N)[va])/unit
    allw[va,vb]+=val*unit
    allw[np.arange(N),anch]-=np.bincount(va,val*unit,minlength=N)
    allw=np.maximum(allw,0)
    allw/=allw.sum(axis=1)[:,None]
    for j,w in enumerate(allw):
        S.weights[j]={names[b]:v for b,v in enumerate(w) if v>.0001}
    print('skin solve','inversions',(r<0).sum(axis=0),'edge ranges',round((l/elen[:,None]).min(),2),round((l/elen[:,None]).max(),2))
    print('orientation markers',np.unique(tri[np.where(r<.12)[0]],axis=0)[:10])
    np.save('tmp/deform.npy',allw)
