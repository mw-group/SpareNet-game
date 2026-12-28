def load(path):
    im=bpy.data.images.load(str(root/path))
    im.colorspace_settings.name='Non-Color'
    a=np.empty(im.size[1]*im.size[0]*4,dtype=np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(im.size[1],im.size[0],4)[::-1,:,:3].copy()*255
def save(rgb):
    im=bpy.data.images.new('Marmalade',width=1024,height=1024,alpha=False,float_buffer=False)
    im.colorspace_settings.name='Non-Color'
    a=np.ones((1024,1024,4),dtype=np.float32)
    a[:,:,:3]=np.clip(rgb/255,0,1)
    im.pixels.foreach_set(a.ravel()); im.update()
    im.filepath_raw=str(root/'tmp/coat.jpg')
    im.file_format='JPEG'
    sc.render.image_settings.quality=98
    im.save(quality=98)
def sample(im,x,y):
    return im[np.clip(y.astype(int),0,im.shape[0]-1),np.clip(x.astype(int),0,im.shape[1]-1)]
def sat(x):return np.clip(x,0.,1.)
def sm(x):s=sat(x);return s*s*(3-2*s)
def tint(a,b,t):
    t=np.atleast_1d(sat(t))[:,None];return a*(1-t)+b*t
def g(x):return np.exp(-x*x)
def length(v):return np.linalg.norm(v,axis=1)
def normalize(v):return v/np.maximum(1e-7,length(v))[:,None]
def brush(name,uv,p,n):
    u,t=uv.T;x,y,z=p.T;nx,ny,nz=n.T
    color=np.array([255,172,68])
    if name in ('mane','back'):color=np.array([202,80,28])
    if name.startswith(('scarf','tab','puff')):color=np.array([249,242,233])
    if name=='inside':color=np.array([78,15,37])
    if name=='tongue':color=np.array([255,95,105])
    l=np.clip(.80+.21*nz-.14*nx-.1*ny,.52,1.15)
    return color*l[:,None]
def raster(scale):
    size=1024*scale
    tex=np.zeros((size,size,3),np.float32)
    use=np.zeros((size,size),bool)
    for tag in sizes:
        fragments=[]
        for i in np.nonzero(C==tag)[0]:
            xy=UV[i]*size-.5
            x,y=xy.min(axis=0).astype(int)
            a,b=xy.max(axis=0).astype(int)
            yy,xx=np.mgrid[y:b+1,x:a+1]
            d=np.stack((xx.ravel(),yy.ravel()),axis=-1)-xy[0]
            bc=d@np.linalg.inv(xy[1:]-xy[0])
            bary=np.column_stack((1-bc.sum(axis=1),bc))
            keep=bary.min(axis=1)>-1e-7
            bary=bary[keep]
            if len(bary):fragments.append(np.column_stack([xx.ravel()[keep],yy.ravel()[keep],bary@T[i],bary@P[F[i]],bary@N[F[i]]]))
        for group in np.array_split(np.vstack(fragments),max(1,sum(map(len,fragments))//115000)):
            x,y=group[:,:2].astype(int).T
            tex[y,x]=brush(tag,group[:,2:4],group[:,4:7],normalize(group[:,7:]))
            use[y,x]=True
    for step in range(7*scale):
        y,x=np.nonzero(~use)
        src=[]
        for a,b in [(0,1),(1,0),(-1,0),(0,-1)]:
            i=(y+b)%size;j=(x+a)%size;ok=use[i,j]
            src.append((y[ok],x[ok],i[ok],j[ok]))
        for y,x,i,j in src:tex[y,x]=tex[i,j];use[y,x]=True
    return tex.reshape(1024,scale,1024,scale,3).mean(axis=(1,3))
run('fur');save(raster(1 if 'fast' in args else 2))
