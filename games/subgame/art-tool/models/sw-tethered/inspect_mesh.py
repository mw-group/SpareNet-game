import contextlib,io
from sculpt import *
from collections import Counter
def topo(m):
    m.f=np.array([(q[0],j,k) for q in m.F for j,k in zip(q[1:-1],q[2:])])
    m.tag=np.array([m.tags[tuple(sorted(q))] for q in m.F for j,k in zip(q[1:-1],q[2:])])
def collide(m,p,r=None,t=None,quiet=False):
    A=p[m.f]
    selftest=r is None
    if selftest:r=m;t=p
    B=t[r.f]
    al=A.min(1);ah=A.max(1);bl=B.min(1).T;bh=B.max(1).T
    ok=(al[:,0:1]<bh[0])&(ah[:,0:1]>bl[0])
    for j in [1,2]:ok&=(al[:,j:j+1]<bh[j])&(ah[:,j:j+1]>bl[j])
    i,j=np.where(np.triu(ok,1) if selftest else ok)
    if selftest:
        s=~(m.f[i,:,None]==m.f[j,None,:]).any((1,2));i=i[s];j=j[s]
    def test(a,b):
        p=a[:,0];u=a[:,1]-p;v=a[:,2]-p
        d=np.roll(b,-1,1)-b
        cross=np.cross(d,v[:,None,:]);t=b-p[:,None,:]
        dot=lambda a,b:(a*b).sum(-1)
        det=dot(u[:,None,:],cross)
        rev=np.where(abs(det)>1e-12,1/(det+1e-23),0)
        p1=dot(t,cross)*rev
        q=np.cross(t,u[:,None,:]);p2=dot(d,q)*rev
        g=dot(v[:,None,:],q)*rev
        return ((p1>=0)&(p2>=0)&(p1+p2<=1)&(g>0)&(g<1)).any(1)
    sel=test(A[i],B[j])|test(B[j],A[i])
    a=i[sel];b=j[sel]
    if not quiet:
        print(len(a),Counter((str(m.tag[g]),str(r.tag[h])) for g,h in zip(a,b)))
        for g,h in list(zip(a,b))[:4]:print(m.tag[g],m.f[g],r.tag[h],r.f[h])
    return len(a)
def get():
    with contextlib.redirect_stdout(io.StringIO()):m=body();r=stone()
    topo(m);topo(r)
    return m,r
if __name__=='__main__':
    m,r=get()
    p=rest().skin(m);t=rest().skin(r)
    collide(m,p);collide(m,p,r,t);collide(r,t)
