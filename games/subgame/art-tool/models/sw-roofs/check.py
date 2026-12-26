import numpy as np
from collections import defaultdict
def check(n,c):
    g=defaultdict(list); a=[];u=[]
    for i,(p,uv,m) in enumerate(c.tris):
        for x,y in zip(p,p[1:]+p[:1]):g[tuple(sorted([x,y]))].append((x==min(x,y),i))
        a.extend(p);u.extend(uv)
    wrong=[(str(e),s) for e,s in g.items() if len(s)>1 and (sum(t[0] for t in s)!=1 or len(s)!=2)]
    print(n,len(c.tris), np.min(a,0),np.max(a,0),np.round(np.min(u,0)),np.round(np.max(u,0)), len(wrong),'bad')
    if wrong:print(wrong)
if __name__=='__main__':
    import roofs
    for k in roofs.limits:
        if '-' in k:check(k,roofs.slates(k.split('-')[-1],False))
        elif hasattr(roofs,k):check(k,getattr(roofs,k)(False))

def collisions(p,q=None):
    same=q is None
    if same:q=p
    # Moller-Trumbore test, excluding common vertices and boundary touches
    def hit(a,b):
        d=np.roll(a,-1,axis=1)-a
        u=b[:,1]-b[:,0];v=b[:,2]-b[:,0]
        h=np.cross(d[:,None],v[None,:,None])
        det=np.sum(h*u[None,:,None],axis=-1)
        inv=np.divide(1.,det,out=np.zeros_like(det),where=np.abs(det)>1e-11)
        w=a[:,None]-b[None,:,0:1]; k=np.cross(w,u[None,:,None])
        t=np.sum(k*v[None,:,None],-1)*inv
        x=np.sum(w*h,-1)*inv; y=np.sum(k*d[:,None],-1)*inv
        tol=.00005
        return ((t>tol)&(t<1-tol)&(x>tol)&(y>tol)&(x+y<1-tol)).any(axis=-1)
    h=hit(p,q)
    h=h|(h if same else hit(q,p)).T
    return np.transpose(np.nonzero(np.triu(h,1) if same else h)).tolist()
if __name__=='__main__':
    def design(k,far=False):return np.array([t[0] for t in roofs.design(k,far).tris])
    for n in roofs.limits:
        for far in [False,True]:
            p=design(n,far)
            print(n,far,collisions(p))
            if n in ['ridge','verge']:print('join',collisions(p,p+([4,0,0] if n=='ridge' else [0,1,0])))
            if 'slates' in n:
                for b in list(roofs.limits)[:3]:print('lap',b,collisions(p,design(b,far)+[0,1,0]))
                print('eave',collisions(p+[0,.256,0],design('eave',far)))
