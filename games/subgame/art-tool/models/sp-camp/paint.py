from mathutils.bvhtree import BVHTree
import mathutils
# Maximal rectangles. Leave five bled pixels on each side of a tile.
def pack(order,scale,metric):
    free=[(0,0,1024,1024)]
    for p in order:
        a,b=[int(v*scale)+10 for v in p.size]
        cases=[]
        for x,y,w,h in free:
            for flip,l,k in [(False,a,b),(True,b,a)]:
                if l>w or k>h:continue
                q=[min(w-l,h-k),w*h-l*k,y+k][metric]
                cases.append((q,y,x,flip,l,k))
        if not cases:return False
        _,y,x,flip,l,k=min(cases)
        p.tile=(x+5,y+5,a-10,b-10,flip)
        result=[]
        for X,Y,W,H in free:
            if x+l<=X or X+W<=x or Y+H<=y or y+k<=Y:result.append((X,Y,W,H));continue
            if X<x:result.append((X,Y,x-X,H))
            if Y<y:result.append((X,Y,W,y-Y))
            if X+W>x+l:result.append((x+l,Y,X+W-x-l,H))
            if Y+H>y+k:result.append((X,y+k,W,Y+H-y-k))
        free=[r for r in result if not any((r!=f and r[0]>=f[0] and r[1]>=f[1] and r[0]+r[2]<=f[0]+f[2] and r[1]+r[3]<=f[1]+f[3]) for f in result)]
    return True
for scale in np.arange(1,.6,-.008):
    if any(pack(sorted(tiles.values(),key=lambda p:-method(p.size)),scale,metric) for method in [max,math.prod,min,sum] for metric in range(3)):break
log('texture scale',scale,'island area',sum(p.tile[2]*p.tile[3] for p in tiles.values()))
def atlas_uv(key,st):
    x,y,a,b,flip=tiles[key].tile
    i,j=np.array(st)*[a,b]
    if flip:i,j=j,i
    return ((x+i)/1024,(y+j)/1024)
def sat(x):return np.clip(x,0.,1.)
def lin(a,b,x):return sat((x-a)/(b-a))
def smooth(a,b,x):
    y=lin(a,b,x);return y*y*(3-2*y)
def V(x):return np.asarray(x)[...,None]
def mix(a,b,x):return np.asarray(a)+(np.asarray(b)-np.asarray(a))*V(x)
def samplegrid(values,l,u,v):
    m,n=l
    i=np.minimum(u*n,n-1.e-5).astype(int)
    j=np.minimum(v*m,m-1.e-5).astype(int)
    a,b=u*n-i,v*m-j
    return mix(mix(values[j,i],values[j,i+1],a),mix(values[j+1,i],values[j+1,i+1],a),b)
def surf(p,U,T):
    if p.key=='end':
        return np.stack([U*0+.8,U*.63-.315,T*.73+.284],axis=-1),np.stack([U*0+1,T*0,T*0],axis=-1)
    v=np.interp(T,p.ts,np.arange(len(p.ts)))
    j=np.minimum(v,len(p.ts)-1.000001).astype(int)
    b=V(v-j)
    i=np.minimum(U*p.n,p.n-1.e-5).astype(int)
    a=V(U*p.n-i)
    R=p.rows
    def lerp(G):
        H=G[j,i]*(1-b)+G[j+1,i]*b
        I=G[j,(i+1)%p.n]*(1-b)+G[j+1,(i+1)%p.n]*b
        return H*(1-a)+I*a
    du=unit(np.roll(R,-1,axis=1)-R)
    dv=unit(np.diff(R,axis=0))
    dv=np.concatenate([dv[:1],dv[1:]+dv[:-1],dv[-1:]])
    if p.key=='wreath':dv[0]=dv[-1]=unit(R[1]-R[-1])+unit(R[0]-R[-2])
    nr=unit(np.cross(du+np.roll(du,1,axis=1),dv))
    for k in [0,-1]:
        if np.linalg.norm(R[k][0]-R[k][1])<.0001:nr[k]=unit(R[k].mean(0)-R[1 if k==0 else -2].mean(0))
    return lerp(R).astype('f'),unit(lerp(nr)).astype('f')
def ambient(p,tree,U,T):
    x,y,a,b,flip=p.tile
    l=(int(b/3),int(a/3))
    u,v=np.meshgrid(np.linspace(0,1,l[1]+1),np.linspace(0,1,l[0]+1))
    pts,ns=surf(p,u,v)
    direct=unit(vec([-.755,-.62,.87]))
    rays=[]
    for i in range(36):
        z=(i+.5)/18-1
        rays.append(Vector([cos(2.4*i)*sqrt(1-z*z),sin(2.4*i)*sqrt(1-z*z),z]))
    for i in range(9):
        rays.append(Vector(unit(direct+.32*vec([sin(i*4.2),cos(i*2.4),sin(i*2.4)]))))
    oc=[]
    cast=tree.ray_cast
    for pt,no in zip(pts.reshape((-1,3)),ns.reshape((-1,3))):
        n=Vector(no)
        center=Vector(pt)+n*.017
        s=q=0
        for i,d in enumerate(rays):
            f=n.dot(d)
            if f<.03:continue
            hit=cast(center,d,1.1)[3]
            if hit is None:continue
            if i<36:s+=f*max(0,1-hit*1.65)
            else:q+=min(f*2,1.)*(1-.44*hit)
        oc.append((s/9,q/9))
    oc=vec(oc).reshape(l[0]+1,l[1]+1,2)
    for i in range(2):
        pad=np.pad(oc,((1,1),(1,1),(0,0)),mode='edge')
        oc=.36*oc+.16*(pad[1:-1,2:]+pad[1:-1,:-2]+pad[2:,1:-1]+pad[:-2,1:-1])
    return samplegrid(oc,l,U,T).astype('f')
def coat(k,p,u,t,X,N,ao):
    x,y,z=X.transpose(2,0,1)
    nx,ny,nz=N.transpose(2,0,1)
    light=sat(.54-.29*nx-.24*ny+.33*nz-ao[:,:,1]*.35)
    color=mix([125,50,53],[255,189,85],light)
    if k in ('flag','banner','arch') or k.startswith('pennant'):color=mix([157,138,186],[255,248,228],light)
    if k in ('fir','wreath'):color=mix([16,40,47],[107,158,77],light)
    if k=='light':color=mix([241,80,26],[255,242,102],light)
    return color*(1-V(ao[:,:,0])*.55)
if Path('brushes.py').exists():exec(Path('brushes.py').read_text())
def create():
    texture=np.zeros((1024,1024,4),dtype='f')
    texture[:]=[.6,.3,.23,1]
    ss=1 if 'draft' in args else 3
    for model in assets.values():
        points=[];faces=[]
        for p in model.parts:
            faces.extend([[i+len(points) for i in f] for f in p.fs])
            points.extend(p.pos)
        tree=BVHTree.FromPolygons(points,faces)
        for k in list(dict.fromkeys([part.key for part in model.parts]+(['end'] if model.name=='bench' else []))):
            p=tiles[k]
            x,y,a,b,flip=p.tile
            U,T=np.meshgrid((np.arange(a*ss,dtype='f')+.5)/(a*ss),(np.arange(b*ss,dtype='f')+.5)/(b*ss))
            X,N=surf(p,U,T)
            A=ambient(p,tree,U,T)
            C=coat(k,p,U,T,X,N,A)
            C=np.clip(C.reshape(b,ss,a,ss,3).mean(axis=(1,3))/255.,0,1)
            if flip:C=C.transpose(1,0,2)
            texture[y-5:y+C.shape[0]+5,x-5:x+C.shape[1]+5,:3]=np.pad(C,((5,5),(5,5),(0,0)),mode='edge')
        log('baked',model.name)
    im=bpy.data.images.new('Wool & maple',width=1024,height=1024,alpha=False)
    im.pixels.foreach_set(texture.ravel())
    im.file_format='JPEG'
    im.filepath_raw=str(D/'tmp'/'winter.jpg')
    scene.render.image_settings.file_format='JPEG'
    scene.render.image_settings.quality=98
    im.save(quality=98)
    scene.render.image_settings.file_format='PNG'
    bpy.data.images.remove(im)
if 'reuse' not in args:create()
img=bpy.data.images.load(str(D/'tmp'/'winter.jpg'))
