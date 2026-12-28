"""Adjust skinning against the moving skeleton. Penalize edge inversions
relative to the local bone rotations while keeping contact points pinned."""
from rig import *
def optimize(P,F,tags,weights):
    # samples include the extremes of the tuck and one-foot hops
    sel=[(name,f) for name,a in acts.items() if name not in ('carry-run','sad-2','glad-2','up-front','slide') for f in range(0,frames(a),max(1,frames(a)//5))]
    sel+= [('dodge',i) for i in [6,7,8,11,12]]+[('up',i) for i in [11,12,13,14,15]]+[('sad',i) for i in [17,61,62]]+[('sad-2',i) for i in [55,65]]+[('glad',i) for i in [6,18,29,42]]
    m=(np.array([pose(k,i) for k,i in sel])@inv)[:,:,:3,:]
    m[:,:,:,3]*=1000
    for part,ts in [('leg',['leg','sole','coat']),('arm',['arm','palm','scarf','coat'])]:
        tris=F[np.isin(tags,ts)]
        vs,fr=np.unique(tris,return_inverse=True);fr=fr.reshape(-1,3)
        edges=np.unique(np.sort(np.concatenate([fr[:,[i,i-1]] for i in range(3)]),axis=1),axis=0)
        p=P[vs]
        K=4;ids=np.zeros((len(p),K),int);start=np.zeros_like(ids,float);gain=np.zeros(len(p))
        for i,(x,y,z) in enumerate(p):
            s='.L' if x>=0 else '.R'
            w=weights[vs[i]]
            extras=[]
            if part=='leg' and z<=329:
                extras=[b+s for b in ['leg1','leg2','foot']]+['hips']
                gain[i]=1 if abs(x)>8 else 0
                if z<20:gain[i]=.09
                if 20<=z<=75:gain[i]=.65
                if z>=258:gain[i]=.59
                if abs(x)<71 and z>=215:gain[i]=.12
            if part=='arm' and abs(x)>100 and 350<z<604:
                extras=['shoulder'+s,'arm1'+s,'chest','arm2'+s] if abs(x)<248 else ['arm1'+s,'arm2'+s,'hand'+s,'shoulder'+s]
                gain[i]=1 if abs(x)>142 else .5
                if z>=565:gain[i]=.17
            for k,b in enumerate(list(dict.fromkeys(list(w.keys())+extras))[:4]):
                ids[i,k]=names.index(b)
                start[i,k]=w.get(b,0.)
        # Keep the samples relative to the weighted position for numerical stability
        bones=m[:,ids]
        restpos=np.einsum('fvbij,vj->fvbi',bones,np.column_stack([p,np.ones(len(p))]))
        source=np.einsum('fvbi,vb->fvi',restpos,start)
        restpos-=source[:,:,None,:]
        R=np.einsum('fvbij,vb->fvij',bones[:,:,:,:,:3],start)
        a,b=edges.T
        diff=p[a]-p[b]
        dl=np.linalg.norm(diff,axis=1)[None,:]
        pred=np.einsum('feij,ej->fei',(R[:,a]+R[:,b])*.5,diff)
        direction=pred/np.maximum(np.linalg.norm(pred,axis=-1,keepdims=True),1e-6)
        base=source[:,a]-source[:,b]
        scale=np.maximum(dl,22.)
        row=np.arange(len(vs))
        w=start.copy()
        # Positive simplex projection
        def project(w):
            seq=np.sort(w,axis=1)[:,::-1]
            delta=(np.cumsum(seq,axis=1)-1)/np.arange(1,5)
            return np.maximum(w-delta.max(1)[:,None],0)
        grad2=np.zeros_like(w)
        vel=np.zeros_like(w)
        diag=np.sqrt((restpos**2).sum(-1).mean(0))
        damp=1/(diag/75+.65)
        damp*=gain[:,None]
        for t in range(100):
            dp=np.einsum('fvbi,vb->fvi',restpos,w)
            e=base+dp[:,a]-dp[:,b]
            ratio=np.einsum('fej,fej->fe',direction,e)/scale
            invgap=np.minimum(0,ratio-dl/scale*.40)
            if t in (0,99):print(part,'inverted',int((ratio<0).sum()),'rms',np.sqrt((invgap**2).mean()).round(4))
            ge=direction*(invgap*24/scale)[:,:,None]+.042*(e-pred)/scale[:,:,None]**2
            # gather each incident edge
            g=np.zeros_like(dp)
            for axis in range(3):
                # bincount over frame / vertex
                ii=(np.arange(len(sel))*len(p))[:,None]
                val=ge[:,:,axis].ravel()
                g[:,:,axis]=(np.bincount((a+ii).ravel(),val,minlength=len(p)*len(sel))-np.bincount((b+ii).ravel(),val,minlength=len(p)*len(sel))).reshape(len(sel),len(p))
            g+=dp*.00016
            gw=np.einsum('fvbi,fvi->vb',restpos,g)/len(sel)+.09*(w-start)
            gw-=np.sum(gw*w,axis=1,keepdims=True)
            vel=.87*vel+.13*gw
            grad2=.95*grad2+.05*gw*gw
            w=project(w-.017*(1-t*.009)*damp*vel/(np.sqrt(grad2)+.008))
        for i,v in enumerate(vs):
            if part=='arm' and abs(P[v,0])>163:
                w[i]=start[i]*.72+w[i]*.28
            if gain[i]>0:
                w[i,w[i]<.003]=0;w[i]/=w[i].sum()
                weights[v]={names[b]:q for b,q in zip(ids[i],w[i]) if q>0}
