from review import File
from motion import *
g=File()
for name,N in lengths.items():
    anim=g.anim[name]
    assert all((g.names[n],'rotation') in anim for n in bind)
    assert all(n=='root' or n[:2] in ('a-','b-') for n in bind)
    for (n,k),(ts,values) in anim.items():
        if k=='rotation':
            assert np.min(np.sum(values[:-1]*values[1:],axis=1))>0
        if n==g.names['root']:assert np.ptp(values,axis=0).max()<1e-7
    print(name,'root locked, channel count',len(anim))
    if not name.startswith('walk'):continue
    c,speed=(A,2.1) if name=='walks' else (B,1.6)
    P,F,UV,j,w,ib=g.chars[c.n[0]]
    drift=[];height=[]
    for suffix in sides:
        bone=g.names[c.n+'foot'+suffix]
        mask=np.where(((j==bone)&(w==1)).any(1)&(abs(P[:,1])<.00001))[0]
        assert len(mask)>0
        start=0 if suffix=='L' else N/2
        # Track the very same shoe vertices. The contact axis moves from heel to forefoot.
        T=np.arange(start,start+N*.5+.001,.25)
        skin=[]
        for t in T:
            m=g.sample(name,t)
            v=np.einsum('nk,nkij,nj->ni',w[mask],m[j[mask]]@ib[mask],P[mask])
            skin.append(v[:,:3])
        p=np.array(skin)
        height.extend(p[:,:,1].min(1))
        p[:,:,2]+=(T-start)[:,None]*speed/30
        for ind in range(len(mask)):
            planted=p[p[:,ind,1]<.001,ind]
            if len(planted)>1:
                drift.append(np.linalg.norm(np.ptp(planted[:,[0,2]],axis=0)))
    print('sole vertex travel error mm',max(drift)*1000,'vertical extrema mm',1000*min(height),1000*max(height))
