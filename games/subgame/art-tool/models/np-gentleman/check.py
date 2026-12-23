import numpy as np,form as f,collections,sys
def crosses(pos,details=False):
    tri=[];idx=[]
    for i,face in enumerate(f.F):
        for k in range(1,len(face)-1):tri.append([face[0],face[k],face[k+1]]);idx.append(i)
    tri=np.array(tri);ps=np.array(pos)[tri];lo=ps.min(axis=1);hi=ps.max(axis=1)
    hyp=np.ones((len(tri),len(tri)),bool)
    for a,b in zip(lo.T,hi.T):
        h=a[:,None]<=b[None,:];hyp&=h;hyp&=h.T
    a,b=np.where(np.triu(hyp,1))
    mask=~(tri[a,:,None]==tri[b,None,:]).any(axis=(1,2))
    a,b=a[mask],b[mask]
    def check(a,b):
        v=ps[b,0];A=ps[b,1]-v;B=ps[b,2]-v
        N=np.cross(A,B)
        origin=ps[a]-v[:,None,:];dif=np.roll(ps[a],1,axis=1)-ps[a]
        def dot(x,y):return (x*y).sum(axis=-1)
        d=dot(dif,N[:,None,:]);t=-dot(N[:,None,:],origin)/(d+1e-27)
        p=origin+dif*t[:,:,None]
        x=dot(np.cross(p,B[:,None,:]),N[:,None,:])
        y=dot(np.cross(A[:,None,:],p),N[:,None,:])
        return ((t>0)&(t<1)&(x>=0)&(y>=0)&((x+y)<dot(N,N)[:,None])).any(axis=1)
    found=check(a,b)|check(b,a)
    stats=collections.Counter()
    for i,j in zip(a[found],b[found]):
        k,l=idx[i],idx[j]
        stats[f.parts[k]+'+'+f.parts[l]]+=1
        if details and (len(sys.argv)<2 or sys.argv[1] in [f.parts[k],f.parts[l]]):
            print(*[str(f.parts[p])+str(p)+str(np.round(ps[t].mean(axis=0)*1000).astype(int).tolist()) for p,t in [(k,i),(l,j)]])
    print(stats)
if __name__=='__main__':crosses(f.P,True)
