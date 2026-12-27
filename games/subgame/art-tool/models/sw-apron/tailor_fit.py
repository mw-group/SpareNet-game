"""Project cloth vertices out of the moving leg/cuff volumes. Keep one rest cut for the library."""
from engine import *
from audit import bv
from mathutils import Vector
from skin import edges,constrain
def refine(M,P,D,names):
    head,b,arms,legs=M
    T=b.tags
    dst=np.isin(T,['front','back','sideL','sideR','yokefront','yokeback'])
    skirt=np.char.startswith(T,'edge')|np.char.startswith(T,'facing')|dst
    f=b.f
    low=f[skirt&(b.p[f,2].mean(1)<1200)]
    trunk=f[dst]
    upArm=f[np.char.startswith(T,'sleeve')&(np.abs(b.p[f,0].mean(1))>208)]
    cap=f[np.char.startswith(T,'sleeve')]
    # do not move the face, fists, or lower-leg silhouette
    V=b.p.copy();W=b.w.copy()
    E=edges(b)
    adj=[set()for _ in V]
    for a,c in E:adj[a].add(c);adj[c].add(a)
    inds=np.unique(np.vstack([low,trunk,cap]))
    N=len(V)
    allow=np.zeros(N)
    for i in inds:
        x,y,z=V[i];xx=abs(x)
        if z<1190:
            allow[i]=np.interp(z,[265,450,660,800,925,1040,1190],[22,34,34,31,27,16,10])
            if y>50 and xx>65 and 840<z<1140:allow[i]=1
        elif xx<146:allow[i]=0
        elif xx>170 or z>1410:allow[i]=min(16,max(0,(334-xx)*.4))
    for i in np.unique(f[np.char.startswith(T,'welt')]):allow[i]=0
    allow[V[:,2]<1161]=0
    static=allow==0
    initial=[None]*len(D)
    import gc
    gc.disable()
    for n in range(6):
        dx=np.zeros_like(V);dw=np.zeros_like(W);den=np.full(N,.18)
        total=[0,0,0,0];peak=[0,0,0,0]
        for k in range(len(D)):
            if initial[k]==[] and n%4!=0:continue
            Q=P[1][k]
            ctree=bv(Q,trunk)
            cases=[None,(trunk,ctree,P[2][k],arms.f),(upArm,bv(Q,upArm),Q,trunk),(cap,bv(Q,cap),P[0][k],head.f)]
            use=[]
            for g in [1,2,3]:
                if n%4!=0 and g not in initial[k]:continue
                F,tree,B,other=cases[g]
                otherTree=bv(B,other)
                J=tree.overlap(otherTree)
                if not J:continue
                use.append(g)
                select=np.unique(F[np.unique(np.asarray(J)[:,0])])
                for i in select:
                    if static[i]:continue
                    pos=Q[i]
                    hit,normal,_,d=otherTree.find_nearest(pos)
                    if d<2 or d>90 or (Vector(pos)-hit).dot(normal)>0:continue
                    # reject open-edge extensions
                    if abs((Vector(pos)-hit).dot(normal))<d*.64:continue
                    peak[g]=max(peak[g],d);total[g]+=1
                    bone=np.where(b.w[i]>.001)[0]
                    Tm=D[k,bone,:3,:]
                    w=b.w[i,bone]
                    normal=(np.asarray(hit)-pos)/d
                    v0=Tm[:,:,:3]@b.p[i]+Tm[:,:,3]
                    da=(v0-pos)@normal
                    dv=(normal@np.sum(w[:,None,None]*Tm[:,:,:3],axis=0))
                    scale=.0018 if V[i,2]<880 else .0042
                    direction=da-da.mean()
                    direction[(direction<0)&(w<.018)]=0
                    direction-=w*direction.sum()
                    amount=(d+4)/max(.35,dv@dv+scale**2*np.dot(direction,da))
                    factor=min(4,d/7)
                    dx[i]+=factor*amount*dv
                    dw[i,bone]+=factor*scale**2*amount*direction
                    den[i]+=factor
            initial[k]=use
        print('fitting',n,total,np.round(peak,1),flush=True)
        p=b.p-V+dx/den[:,None]*.85
        w=b.w-W+dw/den[:,None]*.94
        for _ in range(3):
            dp=np.array([p[list(ad)].mean(0) for ad in adj])
            dv=np.array([w[list(ad)].mean(0) for ad in adj])
            p=p*.46+dp*.54;w=w*.46+dv*.54
            p[static]=0;w[static]=0
        # displace full edge bands consistently
        for i in range(N):
            if not allow[i]:continue
            x,y,z=V[i]
            if z<1200:
                if abs(y)>83:p[i,2]*=.42
                if y<0:p[i,1]=min(p[i,1],8)
                if y>0 and z<800:p[i,1]=max(-3,p[i,1])
                if abs(x)>145:p[i,0]=np.clip(p[i,0],-11,11)
        b.p[:]=V+p*np.minimum(1,allow/(np.linalg.norm(p,axis=1)+.00001))[:,None]
        b.w[:]=np.maximum(0,W+np.clip(w,-.18,.18)*(W>0))
        b.w[:]/=b.w.sum(1)[:,None]
        P[1]=transform(D,b.p,b.w)
    gc.enable()
    np.savez('tmp/optimized.npz',p=b.p,w=b.w,base=V)
