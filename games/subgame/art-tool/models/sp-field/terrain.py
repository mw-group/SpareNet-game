"""Symmetric snow sculpt. Blender coordinates in metres, sun from -X,-Y."""
import numpy as np
from math import pi
from numpy import sin, cos, exp, sqrt, hypot, maximum, minimum, clip

X,Y = 39,28
I,J,K = 16,11,7
AX=np.r_[np.linspace(0,17.6,32),18.08,18.49,18.85,19.18,19.45,19.66,19.84,20]
AY=np.r_[np.linspace(0,11.6,21),12.08,12.49,12.85,13.18,13.45,13.66,13.84,14]
CX,CY=AX[I],AY[J]
ICE=-.86
def sat(t):
    return clip(t,0.,1.)
def s(t):
    t=sat(t)
    return t*t*(3.-2.*t)
def bell(x):
    return .5+.5*cos(pi*sat(abs(x)))
def softmax(a,b,k):
    return maximum(a,b)+.25/k*maximum(k-abs(a-b),0.)**2
def radius(t):
    return 3.435+.073*cos(3*t+.6)+.074*sin(5*t-.55)+.051*cos(8*t+1.8)+.037*sin(13*t)+.032*sin(18*t+.6)
def form(x,y):
    u,v=abs(x),y*np.sign(x)
    # High tendril on the leeward side and a rolling saddle on the other
    a=x-.14*y+.36*sin(.57*y)
    b=y+.12*x-.47*sin(x*.58)
    h=2.2*bell(hypot(a/8.75,b/7.7))
    h+=.21*exp(-((x-.53*y)**2/12+(abs(y)-5.4)**2/4))
    h-=.81*bell(hypot((u-9.48-.075*(v+1.55))/4.85,(v+1.55)/5.75))
    # Two rounded spurs on each bank flank a gentler winding central ramp
    lane=v+1.05+.7*sin((u-12)*.76)
    shoulder=exp(-((lane-5.6)/2.1)**2)+exp(-((lane+4.65)/1.85)**2)
    tongue=exp(-(lane/1.65)**2)
    toe=11.46-.84*tongue-2.08*shoulder+.2*sin(v*1.04)
    crest=15.94+.48*tongue-.85*shoulder+.28*sin(v*.86)
    bank=1.4*s((u-toe)/(crest-toe))*(1-s((abs(v+.32)-4.25)/7.35))
    bank=bank*(1-.293*s((u-16.17)/2.8))
    h+=bank
    # Wind-rolled ribbons across the flats
    for sign in (-1,1):
        p=x*sign
        q=y*sign
        for cx,cy,tilt,wx,wy,height in (
            (5.75,-7.54,.26,3.5,1.1,.26),(8.7,-8.88,.14,2.6,.95,.15),
            (12.85,7.85,-.61,2.85,1.32,.21),(3.5,8.7,-.18,2.35,1.1,.21),
            (1.7,-5.45,.34,2.4,1.12,.24),(5.05,-3.3,.63,2.42,1.36,.14),
            (11.17,-5.46,-.27,1.82,1.1,.21),(4.9,4.53,-.65,1.85,.87,.15),
            (16.9,-7.86,-.3,2.65,1.08,.17),(12.63,2.4,.32,2.15,1.05,.1)):
            dx,dy=p-cx,q-cy
            h+=height*exp(-((dx*cos(tilt)+dy*sin(tilt))/wx)**2-((dy*cos(tilt)-dx*sin(tilt)+dx**2*.051)/wy)**2)
    h+=(.038*cos(.88*x-.67*y)+.035*cos(x*.74+y*1.33)+.023*cos(.55*x-2*y)+.016*cos(x*1.67+.5*y))*s(hypot(x,y)/4)*s(hypot(u-9.48,v+1.55)/3.)
    # Double-curved outer rolled lip
    edge=softmax(abs(x)-20,abs(y)-14,3.9)
    scallop=(.5*cos(2.81*x+.65*y)+.32*cos(.7*x-2.56*y)+.22*cos(4.81*x-1.4*y)+.37*cos(2.9*y+.61*x))
    drift=(.5*cos(.95*x-.57*y)+.5*cos(.38*x+1.08*y))
    d=-edge
    depth=3.19+.56*drift+.24*scallop
    rim=(1+.129*scallop+.059*drift)*bell(maximum(d-.98-.157*scallop,0)/depth)
    rim-=.413*sat((1.06+.126*scallop-d)/1.06)**1.48
    return h+rim

def mesh(pond):
    i,j=np.meshgrid(np.arange(-X,X+1),np.arange(-Y,Y+1))
    x=AX[abs(i)]*np.sign(i)
    y=AY[abs(j)]*np.sign(j)
    # The broad grid folds smoothly around filleted corners
    da,db=20-abs(x),14-abs(y)
    a,b=maximum(2.25-da,0.),maximum(2.25-db,0.)
    x-=.75*np.sign(x)*a*(1-sqrt(1-.5*(b/2.25)**2))
    y-=.75*np.sign(y)*b*(1-sqrt(1-.5*(a/2.25)**2))
    x+=.061*sin(1.73*y+.65*x)*sin(.9*abs(x))*s(da/1.4)
    y+=.068*sin(1.29*x-1.4*y)*sin(1.1*abs(y))*s(db/1.4)
    # Concentric topology at the ice edge
    l,m=i-I,j-J
    ring=maximum(abs(l),abs(m))
    n=maximum(ring,1)
    t=np.where(abs(l)>=abs(m),np.where(l<0,pi,0)+pi/4*m/np.where(l==0,1,l),
        np.where(m>0,pi/2,-pi/2)-pi/4*l/np.where(m==0,1,m))
    if pond:
        f=1.-s((ring-K)/4)
        r=radius(t)+.78+.51*(ring-K)
        x=x*(1-f)+(CX+r*cos(t))*f
        y=y*(1-f)+(CY+r*sin(t))*f
    ids=np.arange(x.size).reshape(x.shape)
    xy=np.stack((x,y),-1).reshape(-1,2)
    q=np.stack([ids[:-1,:-1],ids[:-1,1:],ids[1:,1:],ids[1:,:-1]],-1).reshape(-1,4)
    if pond:
        q=q[np.min(ring.ravel()[q],axis=1)>=K]
        edge=ids[ring==K]
        theta=t[ring==K]%(2*pi)
        order=np.argsort(theta)
        theta=theta[order]
        edge=edge[order]
        for off in (.48,.205,0):
            r=radius(theta)+off
            inner=np.arange(len(edge))+len(xy)
            xy=np.vstack([xy,np.column_stack([CX+r*cos(theta),CY+r*sin(theta)])])
            q=np.vstack((q,np.column_stack([edge,np.roll(edge,-1),np.roll(inner,-1),inner])))
            edge=inner
        ice=[]
        for rn in (2.25,1.08):
            inner=np.arange(len(edge)//2)+len(xy)
            th=theta[:len(inner)]*0+np.arange(len(inner))*2*pi/len(inner)
            xy=np.vstack([xy,np.column_stack([CX+rn*cos(th),CY+rn*sin(th)])])
            for k in range(len(inner)):
                a,b,c=edge[[k*2,k*2+1,(k*2+2)%len(edge)]]
                d,e=inner[(k+1)%len(inner)],inner[k]
                ice.extend([[a,b,e],[b,d,e],[b,c,d]])
            edge=inner
        ice.extend([[a,b,len(xy)] for a,b in zip(edge,np.roll(edge,-1))])
        xy=np.vstack([xy,[[CX,CY]]])
        z=form(*xy.T)
        for k,off in zip(range(3),(.48,.205,0)):
            start=x.size+k*len(theta)
            z[start:start+len(theta)]=ICE+off*(.443+.034*cos(theta*13))
        z[start:]=ICE
    else:
        z=form(*xy.T)
    # Diagonals chosen by Delaunay criterion with a preference for contours
    def score(a,b):
        d=xy[q[:,a]]-xy[q[:,b]]
        return np.sum(d*d,axis=-1)+1.7*(z[q[:,a]]-z[q[:,b]])**2
    flip=score(1,3)<score(0,2)-1e-9
    q[flip]=np.roll(q[flip],1,axis=1)
    tri=np.vstack((q[:,[0,1,2]],q[:,[2,3,0]]))
    if pond:
        tri=np.vstack([tri,ice])
    live,inv=np.unique(tri.flatten(),return_inverse=True)
    return xy[live],z[live],inv.reshape(-1,3),live

def basis(xy,tr):
    a,b,c=xy[tr.T]
    v,w=b-a,c-a
    det=v[:,0]*w[:,1]-v[:,1]*w[:,0]
    assert det.min()>.0025,det.min()
    u=np.stack([w[:,1],-w[:,0]],1)/det[:,None]
    v=np.stack([-v[:,1],v[:,0]],1)/det[:,None]
    return np.stack([-u-v,u,v],1)

def relax(xy,z,tr,fixed):
    # Project each steep face onto a cone in gradient space. Average parallel
    # corrections over the incident faces. The shoreline and cuts stay pinned.
    B=basis(xy,tr)
    src=z.copy()
    ids=tr.ravel()
    mobility=(~fixed)[tr]
    for step in range(1800):
        g=(B*z[tr,None]).sum(axis=1)
        norm=hypot(*g.T)
        take=norm>.513
        if not take.any() or norm.max()<.515: break
        unit=g[take]/norm[take,None]
        jac=(B[take]*unit[:,None,:]).sum(axis=-1)*mobility[take]
        delta=(.513-norm[take])/maximum((jac**2).sum(axis=1),1.e-10)
        idx=tr[take].ravel()
        z+=.91*np.bincount(idx,(delta[:,None]*jac).ravel(),minlength=len(z))/maximum(1,np.bincount(idx,minlength=len(z)))
        if step<58:
            diff=z-src
            avg=np.bincount(ids,np.repeat(diff[tr].mean(axis=1),3))/np.bincount(ids)
            z[~fixed]+=(avg-diff)[~fixed]*.63
    print("relax",step,"peak slope",np.degrees(np.arctan(norm.max())),"max change",abs(z-src).max(),"at",xy[tr[norm.argmax()]].mean(0),flush=True)
    return z

def sculpt():
    xy,z,t,idx=mesh(False)
    z[np.argmax(z*(abs(xy[:,0])<1.))]=2.2
    z=relax(xy,z,t,abs(z-2.2)<1.e-5)
    assert np.max(abs(z-z[::-1]))<.001
    p,h,f,sel=mesh(True)
    grid=(2*X+1)*(2*Y+1)
    r=hypot(p[:,0]-CX,p[:,1]-CY)
    reg=sel<grid
    h[reg]=z[sel[reg]]
    # Ease the back of the bowl into the hollow, letting the rim continue around it
    x,y=p.T
    ang=np.arctan2(y-CY,x-CX)
    falloff=s((r-3.36)/.86)*s(x/1.3)*s(y/1.6)*(1.-s((r-4.9)/2.5))
    bank=ICE+.395*(r-radius(ang))+.042*cos(ang*12+.2)
    apron=ICE+.44+.06*sin(ang*5.3)
    h[reg]+=((minimum(h,minimum(bank,apron+.22*(r-4.5)))-h)*falloff)[reg]
    fixed=(r>10.8)|(x<=0)|(y<=0)|(sel>=grid+112)
    h=relax(p,h,f,fixed)
    # Carry the approach grades all the way around the arena. Only the pond
    # and its immediate apron may differ between corresponding triangles.
    pos=np.full(grid,-1,int)
    pos[sel[reg]]=np.where(reg)[0]
    def ring(index):
        return maximum(abs(index%(2*X+1)-X-I),abs(index//(2*X+1)-Y-J))
    mirror=grid-1-sel
    limit=K+2
    match=reg&(ring(sel)>=limit)&(x>=0)&(y>=0)
    dest=pos[mirror[match]]
    p[dest]=-p[match]
    h[dest]=h[match]
    # Refill the opposite patch with snow on a transfinite grid
    rneg=ring(mirror)
    inside=reg&(rneg<limit)
    sc=rneg[inside]/limit
    a,b=mirror[inside]%(2*X+1)-X-I,mirror[inside]//(2*X+1)-Y-J
    u=np.where(sc>0,a/maximum(sc,.01),0)+X+I
    w=np.where(sc>0,b/maximum(sc,.01),limit)+Y+J
    u0,w0=np.floor(u).astype(int),np.floor(w).astype(int)
    rim=0
    for ii in (0,1):
        for jj in (0,1):
            weight=(1-abs(u0+ii-u))*(1-abs(w0+jj-w))
            rim=rim+weight[:,None]*p[pos[u0+ii+(w0+jj)*(2*X+1)]]
    p[inside]=-np.array([CX,CY])*(1-sc[:,None])-rim*sc[:,None]
    h[inside]=form(*p[inside].T)
    whole=match[f].all(axis=1)&(ring(sel)[f].max(axis=1)>limit)
    copy=pos[mirror[f[whole]]]
    replace=np.zeros(len(h),bool)
    replace[dest]=True
    f=np.vstack([f[~(replace[f].all(axis=1)&(rneg[f].max(axis=1)>limit))],copy])
    # Blend the snow across the transition without introducing a second pond
    for _ in range(4):
        average=np.bincount(f.ravel(),np.repeat(h[f].mean(axis=1),3))/np.bincount(f.ravel())
        h[inside]=.18*h[inside]+.82*average[inside]
    h=relax(p,h,f,~inside)
    v=np.column_stack((p,h))
    cat=np.array([0,1,2,3])[((x[f].mean(1)>0)*1+(y[f].mean(1)>0)*2)]
    cat[(h[f]==ICE).all(axis=1)]=4
    print("faces",len(f),np.bincount(cat),"ranges",h.min(),h.max(), "hollows",h[reg].min(), "banks",h[(x>16.6)&(x<17.3)&(abs(y)<3)].mean())
    return v,f,cat

def raster(v,f,xs,ys,extend_to_rim=False):
    # Intersections with the exported triangles, including the ice
    p=v[:,:2]
    B=basis(p,f)
    out=np.full((len(ys),len(xs)),np.nan,dtype='f')
    l=xs.searchsorted(p[f,0].min(1)-1e-6)
    r=xs.searchsorted(p[f,0].max(1)+1e-6)
    b=ys.searchsorted(p[f,1].min(1)-1e-6)
    t=ys.searchsorted(p[f,1].max(1)+1e-6)
    for tri,mat,i,j,k,m in zip(f,B,l,r,b,t):
        x=xs[None,i:j]-v[tri[0],0]
        y=ys[k:m,None]-v[tri[0],1]
        u=mat[1,0]*x+mat[1,1]*y
        w=mat[2,0]*x+mat[2,1]*y
        ok=(u>=-1.e-5)&(w>=-1.e-5)&(u+w<=1.00001)
        a,bb,c=v[tri,2]
        out[k:m,i:j][ok]=(a+(bb-a)*u+(c-a)*w)[ok]
    if extend_to_rim:
        # Fill the rectangular grid beyond the rounded corners from the
        # closest point of the actual boundary, measured in plan.
        from check import boundary
        bd,_=boundary(f)
        start=v[bd[:,0]]
        vec=v[bd[:,1]]-start
        d2=(vec[:,:2]**2).sum(axis=1)
        for j,i in np.argwhere(np.isnan(out)):
            pos=np.array((xs[i],ys[j]))
            u=sat(((pos-start[:,:2])*vec[:,:2]).sum(axis=1)/d2)
            near=start+vec*u[:,None]
            best=((near[:,:2]-pos)**2).sum(axis=1).argmin()
            out[j,i]=near[best,2]
        return out
    # Extend over UV bleed and just outside the corner fillets
    for _ in range(200):
        mask=np.isnan(out)
        if not mask.any():break
        d=np.pad(out,1,mode='edge')
        cnt=tot=0
        for dy,dx in ((0,1),(1,0),(2,1),(1,2)):
            w=d[dy:dy+len(ys),dx:dx+len(xs)][mask]
            valid=~np.isnan(w)
            cnt=cnt+valid
            tot=tot+np.where(valid,w,0.)
        out[mask]=np.where(cnt>0,tot/maximum(1,cnt),np.nan)
    return out
