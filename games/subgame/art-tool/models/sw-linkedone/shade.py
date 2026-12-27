"""Very broad wash under the ink. Ambient occlusion and thinning along the lit plane."""
from garment import *
def bake(a):
    m=create()
    T=m.V[m.F]
    N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
    N=N/np.linalg.norm(N,axis=1,keepdims=True)
    normal=np.zeros_like(m.V)
    for j in range(3):
        d=T[:,j-1]-T[:,j];e=T[:,j-2]-T[:,j]
        k=np.arccos(np.clip(np.sum(d*e,1)/np.linalg.norm(d,axis=1)/np.linalg.norm(e,axis=1),-1,1))
        np.add.at(normal,m.F[:,j],N*k[:,None])
    normal/=np.linalg.norm(normal,axis=1,keepdims=True)
    P=np.zeros((512,512,3));G=P.copy()
    for f,uv in zip(m.F,m.uv):
        ax,ay=np.int32(uv.min(0));bx,by=np.int32(np.ceil(uv.max(0)))
        yy,xx=np.mgrid[ay:by,ax:bx]
        u,v=((np.stack([xx,yy],2)+.5-uv[0])@np.linalg.inv(uv[1:]-uv[0])).transpose(2,0,1)
        vis=(u>=-1e-8)&(v>=-1e-8)&(u+v<=1.0000001)
        xy=yy[vis],xx[vis]
        bary=np.stack([1-u-v,u,v],2)[vis]
        P[xy]=bary@m.V[f]
        G[xy]=bary@normal[f]
    live=np.linalg.norm(G,axis=2)>.01
    n=G[live];n/=np.linalg.norm(n,axis=1,keepdims=True)
    p=P[live]
    # point cloud splat in each of 36 offset directions
    total=np.zeros(len(p));good=total.copy()
    for j in range(36):
        theta=(j+.5)*2.39996;z=(j+.5)/22-.64
        out=unit(np.array([cos(theta)*sqrt(1-z*z),sin(theta)*sqrt(1-z*z),z]))
        ray=frame(out,Z)
        depth,x,y=(p@ray).T
        h=(np.int32((x+1500)/9)+360*np.int32((y+1500)/9))
        d=np.full(360**2,-1e5)
        np.maximum.at(d,h,depth)
        occ=np.minimum(1,np.maximum(0,(d[h]-depth-6)*.055))
        facing=np.clip(n@out,0,1)
        total+=facing
        good+=facing*(1-occ)
    ao=good/np.maximum(.01,total)
    top=n@unit(np.array([-.27,-.29,1]))
    # suppress occlusion on ink and preserve the ragged light at silhouette breaks
    light=.80+.26*top+.22*(ao-.76)+.16*np.clip(p[:,2]/116,0,1)
    light-=.06*np.clip((-n[:,2]),0,1)
    shade=np.ones_like(a)
    shade[live]=light
    for i in range(5):
        for axis,d in ((0,1),(0,-1),(1,1),(1,-1)):
            mask=(~live)&np.roll(live,d,axis)
            shade[mask]=np.roll(shade,d,axis)[mask]
            live[mask]=True
    a=a*(1+(shade-1)*np.clip((222-a)/44,0,1))
    return np.minimum(249,a)
