from stage import *
def scan(names):
    for n in names:
        fs=np.arange(0,lengths[n]+.01,.25)
        frames=[pose(n,t) for t in fs]
        P=np.array([skin(f) for f in frames])
        print(n)
        names0=np.array(src.names)[src.W.argmax(1)]
        for b in np.unique(names0):
            z=P[:,names0==b,2].min(1);j=z.argmin()
            if z[j]<-.001:print(b,'floor',round(z[j],4),fs[j])
        for k in ('footR','footL','handR','handL'):
            miss=np.array([f.miss.get(k,0) for f in frames])
            if miss.max()>.0001:print(k,'reach error',np.round(miss.max(),4),fs[miss.argmax()])
        for m in ['dish','poise','footR']:
            delta=np.diff(np.array([f.a(m)+f.r(m)@(bones[m][2]-bones[m][1]) for f in frames]),axis=0)
            if n=='dip':delta[:,1]+=np.diff(np.clip((fs-18)/9,0,1)*.5)
            speed=np.linalg.norm(delta,axis=1)*120
            print(m,'speed',round(speed.max(),3),fs[speed.argmax()+1])
        for k in bones:
            mat=np.array([f.r(k) for f in frames])
            change=np.degrees(np.arccos(np.clip(((mat[1:]*mat[:-1]).sum((1,2))-1)/2,-1,1)))
            if change.max()>10:print(k,'ang jump',round(change.max(),2),fs[change.argmax()+1])
if __name__=='__main__':scan(sys.argv[1:] or lengths)
