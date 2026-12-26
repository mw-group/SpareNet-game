import numpy as np
from form import *
def margin(skins):
    U=np.vstack([m.uv for m in skins])
    tag=np.concatenate([m.tag for m in skins])
    d={}
    for i,u in enumerate(U):
        for a,b in zip(u,np.roll(u,1,axis=0)):
            d.setdefault(tuple(sorted([tuple(a),tuple(b)])),[]).append(i)
    adj=[[] for _ in U]
    for ij in d.values():
        if len(ij)==2:
            a,b=ij;adj[a].append(b);adj[b].append(a)
    groups=[];visited=set()
    for i in range(len(U)):
        if i in visited:continue
        q=[i];visited.add(i)
        for j in q:
            for k in adj[j]:
                if k not in visited:visited.add(k);q.append(k)
        groups.append(q)
    low=1e8;bad=[]
    for i,g in enumerate(groups):
        p=np.unique(U[g].reshape(-1,2),axis=0)
        for j,h in enumerate(groups):
            if i==j:continue
            a=U[h];b=a.reshape(-1,2)
            if np.any(p.max(0)+16<b.min(0)) or np.any(p.min(0)>b.max(0)+16):continue
            t=(np.roll(a,1,axis=1)-a).reshape(-1,2)
            r=p[:,None]-b
            f=np.clip((r*t).sum(-1)/(t*t).sum(-1),0,1)
            dis=np.linalg.norm(r-f[:,:,None]*t,axis=2)
            low=min(low,dis.min())
            if dis.min()<7.999:
                a0,b0=np.unravel_index(dis.argmin(),dis.shape)
                bad.append((tag[g[0]],tag[h[0]],dis.min(),p[a0],b[b0]))
    print('atlas',len(groups),'islands, range',U.min((0,1)),U.max((0,1)),'nearest',low,'bad',bad)
    return low
if __name__=='__main__':margin(build())
