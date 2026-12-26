from sculpture import *
def intersections(m,xyz):
    f=m.f;p=xyz[f]
    mins=p.min(1);maxs=p.max(1)
    hits=np.ones((len(p),)*2,bool)
    for a,b in zip(mins.T,maxs.T):hits&=(a[:,None]<b+1e-8)
    x,y=np.where(np.triu(hits&hits.T,1))
    ok=~(f[x,:,None]==f[y,None,:]).any((1,2));x=x[ok];y=y[ok]
    def test(x,y):
        a,b,c=p[y].transpose(1,0,2);D1=b-a;D2=c-a;N=np.cross(D1,D2)
        h=p[x]-a[:,None,:];t=np.einsum('ijk,ik->ij',h,N)
        s=t[:,[1,2,0]];w=t/(t-s+1.e-24)
        q=h*(1-w[:,:,None])+h[:,[1,2,0],:]*w[:,:,None]
        u=np.einsum('ijk,ik->ij',q,np.cross(D2,N));v=np.einsum('ijk,ik->ij',q,np.cross(N,D1))
        return ((w>=0)&(w<=1)&(u>=0)&(v>=0)&(u+v<=np.sum(N*N,1)[:,None])).any(1)
    k=test(x,y)|test(y,x)
    return x[k],y[k]
def report(m,P,details=False):
    i,j=intersections(m,P)
    print('crosses',len(i),Counter(zip(m.tags[i].tolist(),m.tags[j].tolist())))
    if details:
        for a,b in list(zip(i,j))[:35]:print(a,m.tags[a],m.f[a],b,m.tags[b],m.f[b])
def uvcheck(m):
    x,y,z=m.uv.transpose(1,0,2)
    a=y-x;b=z-x
    det=a[:,0]*b[:,1]-a[:,1]*b[:,0]
    print('uv fill',sum(abs(det))/(2*512**2),'min',abs(det).min())
    for n in sorted(set(m.tags)):
        t=det[m.tags==n]
        print(n,len(t[t>0]),len(t[t<0]),'px',round(sum(abs(t))/2))
    f=m.f
    cen=m.p[f].mean(axis=1)
    a,b,c=m.xyz[m.f].transpose(1,0,2)
    for idx in np.where(norm(np.cross(b-a,c-a))/np.maximum.reduce([norm(b-a),norm(c-a),norm(c-b)])<.005)[0]:
        print('slender',idx,m.tags[idx],m.f[idx],cen[idx].round(1))
if __name__=='__main__':
 m=body();uvcheck(m);report(m,m.xyz,True)
