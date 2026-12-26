import numpy as np
from collections import Counter
def hits(P,F,P2=None,F2=None):
    a=P[F];b=a if F2 is None else P2[F2]
    mi=a.min(1);ma=a.max(1);lo=b.min(1);hi=b.max(1)
    ij=[]
    for k in range(0,len(a),240):
        mask=(mi[k:k+240,0,None]<=hi[:,0])&(ma[k:k+240,0,None]>=lo[:,0])&(mi[k:k+240,1,None]<=hi[:,1])&(ma[k:k+240,1,None]>=lo[:,1])&(mi[k:k+240,2,None]<=hi[:,2])&(ma[k:k+240,2,None]>=lo[:,2])
        i,j=np.where(mask);i+=k
        if F2 is None:
            m=(i<j)&~np.any(F[i,:,None]==F[j,None,:],(1,2));i=i[m];j=j[m]
        ij.extend(zip(i.tolist(),j.tolist()))
    if not ij:return []
    i,j=np.array(ij).T
    def cut(A,B):
        e,f=B[:,1]-B[:,0],B[:,2]-B[:,0]
        sub=A-B[:,0,None,:];n=np.cross(e,f)
        h=(sub*n[:,None,:]).sum(2)
        g=np.roll(h,1,axis=1);q=(sub*g[:,:,None]-np.roll(sub,1,axis=1)*h[:,:,None])/np.where((g-h)==0,1,g-h)[:,:,None]
        nn=(n*n).sum(1)[:,None];r=(np.cross(q,f[:,None,:])*n[:,None,:]).sum(2);s=(np.cross(e[:,None,:],q)*n[:,None,:]).sum(2)
        return ((g*h<=0)&(r>=0)&(s>=0)&(r+s<=nn)&(g!=h)).any(1)
    return [(int(a),int(b)) for a,b in zip(i,j) if False] if not len(i) else np.stack((i,j),1)[cut(a[i],b[j])|cut(b[j],a[i])].tolist()
def report(m,P=None):
    P=m.V if P is None else P
    h=hits(P,m.F)
    print(len(h),Counter((m.tags[a],m.tags[b]) for a,b in h).most_common(25))
    for a,b in h[:14]:
        print(m.tags[a],a,b,P[m.F[[a,b]]].mean(1).round(3).flatten(),m.F[[a,b]].flatten())
if __name__=='__main__':
    from form import *
    m=body();report(m)
    print(Counter(m.tags))
