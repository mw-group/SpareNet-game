import numpy as np
from collections import Counter
def hits(p,f,p2=None,f2=None):
    same=p2 is None
    if same:p2,f2=p,f
    a=p[f];b=p2[f2];mi=b.min(1);ma=b.max(1)
    I=[];J=[]
    for i,(l,h) in enumerate(zip(a.min(1),a.max(1))):
        j=np.where((mi[:,0]<=h[0])&(ma[:,0]>=l[0])&(mi[:,1]<=h[1])&(ma[:,1]>=l[1])&(mi[:,2]<=h[2])&(ma[:,2]>=l[2]))[0]
        if same:j=j[j>i]
        I.extend([i]*len(j));J.extend(j.tolist())
    if not I:return []
    i=np.array(I);j=np.array(J)
    if same:
        sel=~(f[i,:,None]==f2[j,None,:]).any((1,2))
        i=i[sel];j=j[sel]
    def test(c,d):
        N=np.cross(c[:,1]-c[:,0],c[:,2]-c[:,0])
        h=((d-c[:,0:1])*N[:,None]).sum(2);h2=np.roll(h,-1,1)
        t=h/(h-h2+1.e-16)
        pt=d+t[:,:,None]*(np.roll(d,-1,1)-d)
        ok=(t>0)&(t<1)
        for k in range(3):
            ok &= (np.cross((c[:,(k+1)%3]-c[:,k])[:,None],pt-c[:,k:k+1])*N[:,None]).sum(2)>=-1e-7
        return ok.any(1)
    sel=test(a[i],b[j])|test(b[j],a[i])
    return list(zip(i[sel].tolist(),j[sel].tolist()))
def describe(m,i):return str(m.zone[i])+'.'+str(round(float(m.st[i,:,1].mean()),1))
def report(a,b=None,dump=False):
    h=hits(a.p,a.f,*(() if b is None else (b.p,b.f)))
    if not b:b=a
    print(a.name,b.name,len(h),Counter((str(a.zone[i]),str(b.zone[j])) for i,j in h))
    if dump:
        for i,j in h[:35]:print(i,j,describe(a,i),describe(b,j),a.p[a.f[i]].mean(0).round().astype(int),b.p[b.f[j]].mean(0).round().astype(int))
if __name__=='__main__':
    import shape
    a,b,c=shape.allskins()
    for m in a,b,c:report(m,dump=True)
    report(a,b,True);report(a,c,True)
