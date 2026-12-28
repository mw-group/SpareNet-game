# Match colour at the two sides of a UV cut. Feather locally into the art.
edges={}
weight=np.zeros(buf.shape[:2],np.float32)
delta=np.zeros_like(buf)
def touch(a,b,radius):
    lo=np.maximum((np.min(a,axis=0)-radius).astype(int),0)
    hi=np.minimum((np.max(a,axis=0)+radius+1).astype(int),1024)
    yy,xx=np.mgrid[lo[1]:hi[1],lo[0]:hi[0]]
    coords=np.stack((xx,yy),axis=-1)+.5
    direction=a[1]-a[0]
    t=np.clip(((coords-a[0])@direction)/(direction@direction),0,1)[...,None]
    pa=a[0]+t*direction
    pb=b[0]+t*(b[1]-b[0])
    dist=np.linalg.norm(pa-coords,axis=-1)
    atten=ramp(radius,.25,dist)
    shift=(sample(buf,pb[...,0],pb[...,1])-sample(buf,pa[...,0],pa[...,1]))*.5
    delta[yy,xx]+=shift*atten[...,None]
    weight[yy,xx]+=atten
for f,(key,uv) in zip(F,T):
    x,y,r,b=rects[key]
    corners=uv*[r-x,b-y]+[x,y]
    for i,p in enumerate(f):
        q=f[i-1]
        pair=min(p,q),max(p,q)
        a=corners[[i-1,i] if p>q else [i,i-1]]
        if pair in edges:
            key2,other=edges.pop(pair)
            if np.max(abs(other-a))<.01:continue
            if any(k.startswith(('drop','light')) for k in (key,key2)):continue
            radius=6 if 'coat' in (key,key2) else 4
            touch(a,other,radius)
            touch(other,a,radius)
        else:edges[pair]=(key,a)
buf+=delta/np.maximum(weight[...,None],1)
