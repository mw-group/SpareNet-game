"""Single continuous chart over each cliff, with the only cut on its submerged foot."""
import numpy as np

def norm(x):return np.sqrt((x*x).sum(axis=-1))
def unit(x):return x/np.maximum(norm(x)[...,None],1e-16)
def cross(x,y):return x[...,0]*y[...,1]-x[...,1]*y[...,0]
def dot(x,y):return (x*y).sum(-1)
def perp(x):return np.stack((x[...,1],-x[...,0]),-1)

def flatten(s,H):
    f=s.F[:s.cap]
    n=len(s.X)-1
    outer=np.array(s.rim)
    x=s.X[:-1].copy()
    x[:,2]*=H
    # Convex cage with round corners
    p=x[outer,:2]*[1,1.28]
    theta=np.unwrap(np.arctan2(p[:,1],p[:,0]))
    theta=.35*theta+.65*np.r_[-2.6,-2.40+np.cumsum(norm(np.diff(p,axis=0)))/norm(np.diff(p,axis=0)).sum()*5.89]
    theta[0]=(theta[-1]-np.pi*2+theta[1])*.5
    cage=np.c_[np.cos(theta),np.sin(theta)]
    cage/=(cage**6).sum(1,keepdims=True)**(1/6)
    cage[:,0]*=1.13
    L=np.zeros((n,n))
    for i,j,k in f:
        for a,b in ((i,j),(j,k),(k,i)):
            L[a,b]=L[b,a]=-1/norm(x[b]-x[a])
    L[np.arange(n),np.arange(n)]=-L.sum(1)
    L[outer]=np.eye(n)[outer]
    uv=np.zeros((n,2))
    uv[outer]=cage
    uv=np.linalg.solve(L,uv)

    a,b,c=x[f].transpose(1,0,2)
    l=norm(b-a); h=norm(np.cross(b-a,c-a))/l
    # Intrinsic triangle frame
    Q=np.zeros((len(f),2,2))
    Q[:,0,0]=1/l;Q[:,1,1]=1/h
    Q[:,0,1]=-dot(b-a,c-a)/(l*l*h)
    target=l*h
    z=s.X[f,2].mean(1)
    scale=(.64+.4*np.clip(z/.66,0,1)+.06*np.clip(-a[:,1],0,1))
    area=np.sum(cross(cage,np.roll(cage,-1,axis=0)))
    uv*=np.sqrt(np.sum(target*scale**2)/area)
    Q/=scale[:,None,None]
    weights=target*scale**2
    def result(v):
        a,b,c=v[f].transpose(1,0,2)
        u=(b-a)*Q[:,0,0,None]
        w=(c-a)*Q[:,1,1,None]+(b-a)*Q[:,0,1,None]
        d=cross(u,w)
        if d.min()<=0:return 1.e55,None
        stretch=dot(u,u)+dot(w,w)
        # Symmetric Dirichlet, plus isotropic texel area term
        score=(stretch*(1+d**-2)+2.5*(d+1/d))
        t=(2*weights*(1+d**-2))[:,None]
        g=(weights*(-2*stretch/d**3+2.5*(1-1/d**2)))[:,None]
        du=u*t+perp(w)*g
        dw=w*t-perp(u)*g
        db=du*Q[:,0,0,None]+dw*Q[:,0,1,None]
        dc=dw*Q[:,1,1,None]
        grad=np.zeros_like(v)
        np.add.at(grad,f[:,1],db);np.add.at(grad,f[:,2],dc);np.add.at(grad,f[:,0],-db-dc)
        grad[outer]=0
        return score@weights,grad
    val,grad=result(uv)
    old=[]
    for iteration in range(350):
        step=grad.copy()
        alpha=[]
        for r,y,t in reversed(old):
            k=(step*r).sum()*t;alpha.append(k);step-=k*y
        step*=1/(t*(y*y).sum()) if old else .01
        for (r,y,t),k in zip(old,alpha[::-1]):
            step+=r*(k-t*(y*step).sum())
        f0=val
        for j in range(45):
            v=uv-step
            val,g=result(v)
            if val<f0:break
            step*=.5
        if f0-val<1.e-8:break
        y=g-grad;r=-step
        gamma=(r*y).sum()
        if gamma>1e-12: old=(old+[(r,y,1/gamma)])[-12:]
        grad=g;uv=v
    a,b,c=uv[f].transpose(1,0,2)
    det=cross(b-a,c-a)/target
    print('UV area ratios',np.percentile(det,[0,5,50,95,100]),'value',val/weights.sum())
    assert det.min()>0
    return (uv-uv.min(0))/np.ptp(uv,axis=0)

def chart(s,id,uv):
    # Atlas pixel coordinates, (0,0) at bottom left.
    if id==6:
        pos=s.X[:,:2].copy()
        a=(pos-pos.min(0))/np.ptp(pos,axis=0)
        top=a*[1010,344]+[7,673]
    else:
        cols=[[0,365,695,1024],[0,342,683,1024]][id//3]
        left,right=cols[id%3:id%3+2]
        low,high=[(0,364),(364,666)][id//3]
        top=uv*[right-left-14,high-low-14]+[left+7,low+7]
    main=top[s.F[:s.cap]]
    # Reversed underside chart inset into unused corners of the sand bank.
    mid=np.array([(36,696),(99,687),(989,696),(36,996),(99,1003),(989,996),(896,1000)])[id]
    scale=[57,15] if id==6 else [24,14]
    if id%3==1 and id!=6: scale=[23,11]
    t=np.linspace(0,-2*np.pi,len(s.rim),endpoint=False)
    u=np.zeros((len(s.X),2))
    u[s.rim]=np.c_[np.cos(t),np.sin(t)]
    lower=u[s.F[s.cap:]]*scale+mid
    return np.concatenate((main,lower))

def raster(uv):
    # Texel centres to face indices and barycentrics.
    xy=[]; face=[];weights=[]
    for i,t in enumerate(uv):
        a,b,c=t
        wh=np.maximum(np.ceil(t.max(0)).astype(int)-np.floor(t.min(0)).astype(int),1)
        j,k=np.mgrid[0:wh[0],0:wh[1]]
        r=np.stack((j.ravel(),k.ravel()),axis=1)+np.floor(t.min(0))
        d=r+.5-a
        det=cross(b-a,c-a)
        assert det>0,(det,i)
        v=cross(d,c-a)/det;w=cross(b-a,d)/det
        weight=np.c_[1-v-w,v,w]
        inside=weight.min(1)>=-1.e-9
        xy.append(r[inside]);face.append(np.full(inside.sum(),i));weights.append(weight[inside])
    return np.concatenate(xy).astype(int),np.concatenate(face).astype(int),np.concatenate(weights)
