from forms import *
from collections import Counter
def intersect(P,F):
    a,b,c=P[F].transpose(1,0,2)
    ed=np.array([b-a,c-b,a-c])
    A=P[F].min(1);B=P[F].max(1)
    mask=np.ones((len(F),len(F)),bool)
    for i in range(3):mask &= A[:,i,None]<B[None,:,i]+.000001
    i,j=np.nonzero(np.triu(mask & mask.T,1))
    ok=~(F[i,:,None]==F[j,None,:]).any((1,2))
    i=i[ok];j=j[ok]
    def test(i,j):
        n=np.cross(b[j]-a[j],c[j]-a[j])
        pos=(P[F[i]]-a[j,None])
        v=(pos*n[:,None]).sum(2)
        w=np.roll(v,-1,axis=1)
        t=v/np.where(abs(w-v)<1e-10,1,v-w)
        hit=pos+t[:,:,None]*ed[:,i].transpose(1,0,2)
        u=b[j]-a[j];v2=c[j]-a[j];d=(n*n).sum(1)
        U=(hit*np.cross(v2,n)[:,None]).sum(2)
        Vv=(hit*np.cross(n,u)[:,None]).sum(2)
        return ((v*w<=0)&(U>=0)&(Vv>=0)&(U+Vv<=d[:,None])).any(1)
    hit=test(i,j)|test(j,i)
    return i[hit],j[hit]
def check():
 for m in build():
    a,b,c=m.P[m.F].transpose(1,0,2)
    d=np.linalg.norm(np.cross(b-a,c-a),axis=1)
    l=np.linalg.norm(a-b,axis=1)
    print(m.name,'area2',min(d),'edge min',min(l),'short',Counter(np.array(m.groups)[np.where(l<.012)]))
    for name in ['bind','carries','carries2','walks','walks2']:
        p=m.P if name=='bind' else m.deform(evaluate(name,0))
        i,j=intersect(p,m.F)
        if name=='bind':
            for a,b in list(zip(i,j))[:25]:print(a,b,m.groups[a],m.groups[b],m.F[a],m.F[b])
        print(name,len(i),Counter([(m.groups[a],m.groups[b]) for a,b in zip(i,j)]).most_common(16))
if __name__=='__main__':check()
