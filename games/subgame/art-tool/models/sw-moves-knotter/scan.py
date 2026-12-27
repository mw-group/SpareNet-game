from study import *
def scan(n):
    L=lengths[n]
    ts=np.arange(0,L+.001,.5)
    pts=np.array([np.stack([p.pos(nn) for nn in names]) for p in (pose(n,t) for t in ts)])
    p=[pose(n,t) for t in ts]
    a=np.array([deformed(m,q) for q in p])
    u=np.stack([[q.r(nn) for nn in names] for q in p]);d=np.linalg.norm(np.diff(u,axis=0),axis=(2,3))
    pos=np.linalg.norm(np.diff(pts,axis=0),axis=2)
    vel=np.linalg.norm(np.diff(a,axis=0),axis=2)
    print(n,'min z mm',round(a[:,:,2].min()*1000),'peak m/s',round(vel.max()*60,2),'at',ts[vel.max(1).argmax()]+.25,'highest angular steps °/frame')
    for j in np.argsort(-d.max(0))[:3]:
        print(names[j],round(np.degrees(4*np.arcsin(d[:,j].max()*.353553)),2),ts[d[:,j].argmax()],end=' / ')
    print()
    if n in ['slap','noose']:
        j=names.index('gripR')
        print('grip peak',pos[:,j].max()*60,ts[pos[:,j].argmax()]+.25)
    stats=defaultdict(list)
    for t,q in zip(ts,a):
        c=hits(q)
        for group in c:stats[group].append((t,c[group]))
    for k,z in stats.items():
        print(' ',k,len(z),max(v for t,v in z),[float(t) for i,(t,v) in enumerate(z) if i==0 or i==len(z)-1 or t>z[i-1][0]+.5 or t<z[i+1][0]-.5])
if __name__=='__main__':
    for n in sys.argv[1:] or lengths:scan(n)
