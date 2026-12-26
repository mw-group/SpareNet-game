from form import *
def crossing(p,f):
    tri=p[f]; lo=tri.min(1);hi=tri.max(1)
    d=lo[:,2].argsort();c=np.searchsorted(lo[d,2],hi[d,2],side='right')
    r=c-np.arange(len(d))-1
    a=np.repeat(d,r); b=d[np.repeat(c-r-np.cumsum(r)+r,r)+np.arange(len(a))]
    ok=((lo[a,:2]<=hi[b,:2])&(hi[a,:2]>=lo[b,:2])).all(1)
    a,b=a[ok],b[ok]
    keep=(f[a,:,None]!=f[b,None,:]).all((1,2))
    a,b=a[keep],b[keep]
    def hit(s,t):
        D=np.roll(s,-1,axis=1)-s
        A,B,C=t.transpose(1,0,2)[:, :,None,:]
        e=B-A;h=C-A
        q=s-A; m=np.cross(D,h);n=np.cross(q,e)
        dot=lambda x,y:(x*y).sum(-1)
        det=dot(e,m);u=dot(q,m);v=dot(D,n);z=dot(h,n)
        ok=(np.abs(det)>1e-14)&(u*det>=0)&(v*det>=0)&((det-u-v)*det>=0)&(z*det>=0)&((det-z)*det>=0)
        return ok.any(1)
    valid=hit(tri[a],tri[b])|hit(tri[b],tri[a])
    return np.column_stack((a[valid],b[valid]))
def check(p):
    h=crossing(p,F)
    print('crossing',len(h),p[:,2].min(),p[:,2].max())
    for a,b in h[:16]:
        print(K[a],F[a],K[b],F[b],np.rint(p[F[a]].mean(0)*1000).astype(int))
if __name__=='__main__':
    P,W,F,UV,A,K=finish(design())
    check(P)
    check(skin(P,W,stand()))
