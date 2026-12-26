import numpy as np
from collections import defaultdict
def reduce_body(m,nt=4280):
    # Bounded decimation inside panels. Preserve border chains, joint bands and the facial features.
    Q=np.array(m.V);F=np.array(m.F);U=np.array(m.U)
    live=np.ones(len(F),bool)
    for iteration in range(12):
        links=defaultdict(set);faces=defaultdict(list);chart=defaultdict(set)
        for i in np.where(live)[0]:
            for a in F[i]:
                faces[a].append(i);links[a].update(F[i]);chart[a].add(m.tags[i])
        norms=m.NF;edges=[]
        for a,ts in faces.items():
            if len(chart[a])>1:continue
            uv=U[np.array(ts)[:,None],np.argmax(F[ts]==a,axis=1)[:,None]][:,0,:]
            if np.ptp(uv,axis=0).max()>.001:continue
            for b in links[a]:
                if b==a or len(links[a]&links[b])!=4:continue
                delta=Q[a]-Q[b];k=m.tags[ts[0]]
                val=np.mean(abs(norms[ts]@delta))+.046*np.linalg.norm(delta)
                val*= 2.8 if k in ('portrait','whiskers') else 1.5 if ('digit' in k or 'thumb' in k or 'palm' in k) else 1
                if k in ['back','front'] and abs(Q[a,2]-2.28)<.18:val*=3
                if k.startswith('leg') and Q[a,2]<.185:val*=1.55
                edges.append((val,a,b))
        used=set()
        for _,a,b in sorted(edges):
            if a in used or b in used:continue
            t=faces[a];k=m.tags[t[0]]
            adjacent=[i for i in t if b in F[i]]
            if len(adjacent)!=2:continue
            uv=[U[i,list(F[i]).index(b)] for i in adjacent]
            if np.linalg.norm(uv[0]-uv[1])>.01:continue
            tmp=[i for i in t if i not in adjacent]
            tri=F[tmp].copy();tex=U[tmp].copy()
            tex[tri==a]=uv[0];tri[tri==a]=b
            xy=tex[:,1:]-tex[:,0,None];ref=U[tmp,1:]-U[tmp,0,None]
            if (np.linalg.det(xy)*np.linalg.det(ref)<=1e-11).any():continue
            q=Q[tri];n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
            if np.any(np.sum(n*norms[tmp],1)<.46*np.linalg.norm(n,axis=1)):continue
            U[tmp]=tex;F[tmp]=tri;live[adjacent]=False
            used.update(links[a]|links[b])
            if live.sum()<=nt:break
        if live.sum()<=nt:break
    m.F=F[live];m.U=U[live];m.tags=list(np.array(m.tags)[live]);return m.finish()
