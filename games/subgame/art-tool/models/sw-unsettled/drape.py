from form import *
def settle(m):
    for j,p in enumerate(m.p):
        x,y,z=p*1000
        if 674<z<1040 and abs(x)<209 and y<63:
            t=np.clip((1040-z)/375,0,1)
            s=min(1,abs(x)/48)*np.sign(x)
            alpha=ease((65-y)/117)
            if j in (561,):alpha=.18
            if j in (0,):alpha=.35
            old=m.w[j]
            keys={'hips':1-t,'legL':t*(.5+.5*s),'legR':t*(.5-.5*s)}
            q={k:blend(old.get(k,0),keys.get(k,0),alpha) for k in set(old)|set(keys)}
            q=dict(sorted([(k,v) for k,v in q.items() if v>.00001],key=lambda r:-r[1])[:4])
            m.w[j]={k:v/sum(q.values()) for k,v in q.items()}
        if 978<z<1240 and abs(x)>183:
            k='L' if x>0 else 'R'
            m.w[j]=pair('arm'+k,'fore'+k,np.clip((1238-z)/234,0,1))
    # Keep actual edge lengths above 12 mm, even near a taper. Work through
    # existing edges only, distributing displacement over the two endpoints.
    edges=np.array(sorted({tuple(sorted((a,b))) for f in m.face for a in f for b in f if a<b}))
    a,b=edges.T
    for _ in range(16):
        d=m.p[a]-m.p[b];r=np.linalg.norm(d,axis=1)
        idx=np.nonzero(r<.0123)[0]
        if not len(idx):break
        offset=d[idx]*((.0124/r[idx]-1)*.5)[:,None]
        np.add.at(m.p,a[idx],offset)
        np.add.at(m.p,b[idx],-offset)
        m.p[:,2]=np.clip(m.p[:,2],0,1.75)
