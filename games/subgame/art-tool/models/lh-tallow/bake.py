# Rasterise the rest surface in atlas space, keeping the projected paint continuous across cuts
size=1024
buf=np.zeros((size,size,3),np.float32)
filled=np.zeros((size,size),bool)
def raster(key):
    x,y,r,b=rects[key]
    h,w=b-y,r-x
    geo=np.zeros((h,w,7),np.float32)
    mask=np.zeros((h,w),bool)
    for f,(name,uv) in zip(F,T):
        if key!=name:continue
        a,c,d=uv*(w,h)
        l,u=np.maximum(0,np.floor(np.minimum(np.minimum(a,c),d)).astype(int))
        g,m=np.minimum([w,h],np.ceil(np.maximum(np.maximum(a,c),d)).astype(int))
        yy,xx=np.mgrid[u:m,l:g]+.5
        inv=np.linalg.inv(np.stack([c-a,d-a],axis=1))
        i,j=inv@np.stack([(xx-a[0]).ravel(),(yy-a[1]).ravel()])
        keep=(i>=-1e-6)&(j>=-1e-6)&(i+j<=1.000001)
        ii,jj=yy.ravel()[keep].astype(int),xx.ravel()[keep].astype(int)
        geo[ii,jj]=np.stack([1-i-j,i,j],axis=-1)[keep]@coords[f]
        mask[ii,jj]=True
    dy,dx=np.where(mask)
    return dx+x,dy+y,(dx+.5)/w,(dy+.5)/h,geo[mask].T
# Soft, short-range ambient occlusion. All the light is in the atlas.
rays=[]
for q in range(156):
    vertical=(q+.5)/78-1
    r=(1-vertical*vertical)**.5
    rays.append((r*cos(q*2.39996),r*sin(q*2.39996),vertical))
rays=np.array(rays)
occlusion=[]
for vertex,normal in zip(xyz,N):
    n=normal*[1,-1,1]
    origin=vertex+n*.001
    blocked=mass=0.
    for incoming,power in zip(rays,rays@n):
        if power<.075:continue
        hit=tree.ray_cast(origin,incoming,.144)[-1]
        mass+=power
        if hit is not None:blocked+=power*(1-hit/.144)**1.3
    occlusion.append(blocked/mass)
coords=np.concatenate([np.array(P),N,np.array(occlusion)[:,None]],axis=1)
def loadart(name):
    im=bpy.data.images.load(os.path.abspath(name+'.png'))
    ar=np.empty(np.prod(im.size)*4,dtype='f')
    im.pixels.foreach_get(ar)
    return ar.reshape(im.size[1],im.size[0],4)[::-1,:,:3]*255.
C,A,B,D=[loadart(name) for name in ('concept','portrait','coat','lower')]
def col(rgb):return np.array(rgb,dtype=float)
def lerp(a,b,t):return a+(b-a)*np.clip(t,0.,1.)[...,None]
def ramp(a,b,t):
    t=np.clip((t-a)/(b-a),0.,1.)
    return t*t*(3-2*t)
def tone(a,f):return a*f[...,None]
def sample(im,x,y):
    x=np.clip(x-.5,0,im.shape[1]-1.01);y=np.clip(y-.5,0,im.shape[0]-1.01)
    i=x.astype(int);j=y.astype(int)
    return lerp(lerp(im[j,i],im[j,i+1],x-i),lerp(im[j+1,i],im[j+1,i+1],x-i),y-j)
def curve(q,*pairs):return np.interp(q,*zip(*pairs))
def bump(q,c,w):return np.exp(-((q-c)/w)**2)
def norm(x,y,z):
    a=np.maximum(.001,(x*x+y*y+z*z)**.5)
    return x/a,y/a,z/a
exec(open('paint.py').read())
for key in rects:
    ix,iy,u,t,(x,d,z,nx,nd,nz,ao)=raster(key)
    nx,nd,nz=norm(nx,nd,nz)
    side=1 if 'R' in key else -1
    c=paint(key,u,t,x,d,z,nx,nd,nz,side)
    if not key.startswith('light'):
        degree=.58 if 'palm' in key or 'finger' in key else .31 if key=='head' else .47
        c=c*(1-degree*ao[:,None]*col([.93,1,.94]))
    buf[iy,ix]=np.clip(c,0,255)
    filled[iy,ix]=True
for _ in range(9):
    old=filled.copy()
    for shift in [(0,1),(1,0),(-1,0),(0,-1),(1,1),(-1,1),(1,-1),(-1,-1)]:
        y,x=np.where(np.roll(old,shift,(0,1))&~filled)
        buf[y,x]=buf[(y-shift[0])%size,(x-shift[1])%size]
        filled[y,x]=True
def savepixels(arr,path,jpeg=True):
    h,w,_=arr.shape
    im=bpy.data.images.new('Paint',w,h,alpha=False)
    pixels=np.ones((h,w,4),np.float32)
    pixels[:,:,:3]=np.clip(arr[::-1]/255.,0,1)
    im.pixels.foreach_set(pixels.ravel())
    im.update()
    im.file_format='JPEG' if jpeg else 'PNG'
    im.filepath_raw=os.path.abspath(path)
    im.save(quality=97)
    return bpy.data.images.load(im.filepath_raw,check_existing=False)
exec(open('soften.py').read());img=savepixels(buf,'atlas.jpg')
