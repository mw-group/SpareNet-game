import numpy as np
def compare_surfaces(T):
    # Find projected overlaps for faces looking in the same direction,
    # and measure separation on the overlapping region. Ignore shared edges.
    N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
    N/=np.linalg.norm(N,axis=1)[:,None]
    lo=T.min(1);hi=T.max(1)
    near=(lo[:,None] < hi[None,:]+.04001).all(2)
    candidates=np.argwhere(np.triu(near & near.T & ((N@N.T)>.92),1))
    errs=[]
    for i,j in candidates:
        a=T[i];b=T[j]
        # Clip chart B against the three inward half-spaces of A
        normal=N[i]+N[j];normal/=np.linalg.norm(normal)
        poly=list(b)
        for u,v in zip(a,np.roll(a,-1,axis=0)):
            ax=np.cross(normal,v-u)
            ax/=np.linalg.norm(ax)
            old=poly;poly=[]
            for k,q in enumerate(old):
                p=old[k-1]
                dp=(p-u)@ax;dq=(q-u)@ax
                if dp*dq<0:poly.append((p*dq-q*dp)/(dq-dp))
                if dq>=0:poly.append(q)
        if len(poly)<3:continue
        poly=np.array(poly)
        area=abs(np.cross(poly,np.roll(poly,1,axis=0)).sum(0)@normal)*.5
        if area<1e-8:continue
        separation=((poly-a[0])@N[i])/(normal@N[i])
        if min(abs(separation))<.04 or min(separation)*max(separation)<0:errs.append((i,j,area,separation,a,b))
    return errs
if __name__=='__main__':
    from audit import read,limits
    for name in limits:
        ps=read('out/'+name+'.glb')[1]
        T=np.concatenate([p[2] for p in ps])
        errs=compare_surfaces(T)
        print(name,len(errs))
        for e in errs[:3]:print(*e)
