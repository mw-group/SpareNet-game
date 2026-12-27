"""Bake the over-and-under crossings of the load in spherical coordinates.
The height field drives the low cage and the dry ink shadows in the valleys."""
import numpy as np
from form import *
def lonlat(u,t):
    a=u*2*pi-2.48
    return np.stack([np.sin(a)*np.cos(t),-np.cos(a)*np.cos(t),np.sin(t)],axis=-1)
def rings():
    # center line, signed height, width, value, fibre phase
    t=np.linspace(0,2*pi,117)
    for i in range(16):
        r=i%5;group=i//5
        u=t+.37*i
        lat=(r-2)*.38+.14*np.sin(3*u+.5*i)+.061*np.cos(5*u)
        R=rot(Z,[18,112,0,57][group])@rot(Y,[50,73,-32,110][group])
        xyz=np.stack([np.cos(u)*np.cos(lat),np.sin(u)*np.cos(lat),np.sin(lat)],1)@R.T
        yield xyz,.036*np.cos(5*u+2*i)+.018*np.sin(7*u)+.017*(1-group),.122+.012*sin(i*2),[81,98,74,90,78,91][i%6],i*.35
    # Long passes over the older tangle. Successive hitches turn at
    # the shoulder and cross again at the back of the load.
    for i,(a,b,z0,col) in enumerate([
        (26,24,-.14,112),(-34,15,.165,100),(38,-72,.56,99),
        (-54,-38,.65,118),(24,35,-.72,87),(-33,20,-.52,89),
        (19,-38,.85,101),(76,0,-.42,101)]):
        u=t+.28*i
        lat=z0+.109*np.sin(2*u+i)+.076*np.cos(3*u-.6*i)
        R=rot(Z,b)@rot(Y,a)
        xyz=np.stack([np.cos(u)*np.cos(lat),np.sin(u)*np.cos(lat),np.sin(lat)],1)@R.T
        yield xyz,.127+.032*np.cos(4*u+2*i),.108+.007*cos(i),col,.11*i
    # slipping ends of the overhands disappear between deeper ropes
    for index,(yaw,h,roll,scale,col) in enumerate([
          (-39,31,29,1.,177),(29,54,-10,.89,91),(47,4,-29,.98,149),
          (-78,-9,23,.9,85),(-102,38,118,1.1,91),(98,19,12,1.14,97),
          (149,36,71,1.09,176),(210,4,127,.99,148),(155,-28,-60,1.12,81),
          (197,62,192,1,80),(253,-35,63,.9,179),(72,-32,0,.95,80)]):
        R=rot(Z,yaw)@rot(X,-h)@rot(Y,roll)
        u=np.linspace(-.16,2*pi+.19,96)
        x=scale*.137*(np.sin(u)+1.88*np.sin(2*u))
        z=scale*.137*(np.cos(u)-1.88*np.cos(2*u))
        a=unit(np.stack([x,-1+0*u,z],1))@R.T
        high=.246-.058*np.sin(3*u)
        high-=.23*np.maximum(0,1-np.minimum(u+.16,2*pi+.19-u)/.56)**2
        yield a,high,.108*scale,col,index*.27
def field(d):
    # Local voxel buckets over the sphere make the closest-segment pass small.
    n=len(d)
    top=np.full(n,-.25); second=top.copy(); offset=np.zeros(n);along=offset.copy()
    width=offset.copy(); tone=offset.copy(); num=offset.copy()
    bins=8
    def id(a):return (np.floor((a+1)*bins).astype(int)@np.array([1156,34,1]))
    indices=id(d);order=np.argsort(indices)
    stamps,lo,count=np.unique(indices[order],return_index=True,return_counts=True)
    cache={q:order[j:j+r] for q,j,r in zip(stamps,lo,count)}
    for index,(points,z,w,val,phase) in enumerate(rings()):
        groups=defaultdict(list)
        a=points[:-1];t=points[1:]-a;length=np.linalg.norm(t,axis=1);start=np.cumsum(length)-length+phase
        normal=unit(np.cross(t,a));inv=t/(length[:,None]**2)
        for j,p in enumerate(a):
            low=np.floor((np.minimum(p,p+t[j])+1-w*1.08)*bins).astype(int)
            high=np.floor((np.maximum(p,p+t[j])+1+w*1.08)*bins).astype(int)
            for x in range(low[0],high[0]+1):
                for y in range(low[1],high[1]+1):
                    for k in range(low[2],high[2]+1):
                        q=x*1156+y*34+k
                        if q in cache:groups[q].append(j)
        for q,jj in groups.items():
            j=np.array(jj)
            ix=cache[q];b=d[ix]
            frac=np.clip(b@inv[j].T-(a[j]*inv[j]).sum(1),0,1)
            dist2=(1.-b@a[j].T)*2.+frac**2*length[j]**2-2*frac*((b@t[j].T)+.5*length[j]**2)
            height=z[j]+frac*(z[j+1]-z[j])+np.sqrt(np.maximum(w*w-dist2,0))
            height[dist2>w*w]=-.26
            best=np.argmax(height,1);y=np.arange(len(ix));r=height[y,best]
            second[ix]=np.maximum(second[ix],np.minimum(r,top[ix]))
            replace=r>top[ix];i=ix[replace];k=j[best[replace]]
            top[i]=r[replace];offset[i]=np.sign((normal[k]*d[i]).sum(1))*np.sqrt(np.maximum(dist2[y,best][replace],0))/w
            along[i]=start[k]+((d[i]-a[k])*t[k]).sum(1)/length[k]
            width[i]=w;tone[i]=val;num[i]=index
    return top,second,offset,along,width,tone,num
def load_ball(m):
    n=26;height=14
    i,j=np.mgrid[1:height,0:n]
    rng=np.random.default_rng(694)
    lat=(i/height-.5)*pi
    u=(j+.32*(i%2)+rng.uniform(-.15,.15,i.shape))/n
    u[:,0]=0
    d=lonlat(u,lat+rng.uniform(-.028,.028,u.shape)).reshape(-1,3)
    d=np.vstack([d,-Z,Z])
    high,_,o,s,w,tone,num=field(d)
    r=.356+.234*high.clip(.00,.41)+.008*np.sin(32*d[:,2]+11*d[:,0]+d[:,1])
    p=d*r[:,None];p[:,0]*=.95/np.ptp(p[:,0])
    p[:,1]*=.90/np.ptp(p[:,1])
    p[:,2]*=(1.15-B[2])/p[:,2].max()
    p+=B
    # flatten at the bearer, preserving the facets on the exposed side
    x,y,z=p.T
    dist=np.maximum(0, .255-(z-.24)*.82+.38*x*x+.011*np.cos(x*13)-y)
    z[:]+=dist*.49
    y[:]+=dist*.60
    rows=[]
    for a in p[:-2].reshape(height-1,n,3):rows.append([m.point(q,'ball') for q in a])
    m.panels('ball',rows)
    m.p[m.close('ball',rows[0],0,-1)]=p[-2]
    m.p[m.close('ball',rows[-1],height-2)]=p[-1]
