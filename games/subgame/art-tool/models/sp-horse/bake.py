def raster(coords,w,h,depth=None):
    lo=np.maximum(np.floor(coords.min(1)).astype(int),0)
    hi=np.minimum(np.ceil(coords.max(1)).astype(int),[w,h])
    spans=(hi-lo).clip(0);size=spans[:,0]*spans[:,1]
    fi=np.repeat(np.arange(len(size)),size)
    k=np.arange(len(fi))-(np.cumsum(size)-size)[fi]
    x=k%spans[fi,0]+lo[fi,0];y=k//spans[fi,0]+lo[fi,1]
    a,b,c=coords.transpose(1,0,2)
    bx,by=(b-a).T;cx,cy=(c-a).T
    ax=x+.5-a[fi,0];ay=y+.5-a[fi,1]
    det=bx*cy-by*cx;det[ab(det)<1.e-11]=1e-11
    u=(ax*cy[fi]-ay*cx[fi])/det[fi]
    v=(ay*bx[fi]-ax*by[fi])/det[fi]
    m=(u>=-1.e-6)&(v>=-1.e-6)&(u+v<=1.000001)
    x=x[m];y=y[m];fi=fi[m]
    B=np.stack((1-u[m]-v[m],u[m],v[m]),axis=-1)
    if depth is not None:
        z=(depth[fi]*B).sum(axis=-1)
        D=np.full((h,w),-1.e8)
        np.maximum.at(D,(y,x),z)
        mask=D[y,x]==z
        x=x[mask];y=y[mask];fi=fi[mask];B=B[mask]
    return x,y,fi,B
def srgb_image(name,pix,filepath,fmt='PNG'):
    h,w,_=pix.shape
    im=bpy.data.images.new(name,w,h,alpha=False)
    im.colorspace_settings.name='Non-Color'
    a=np.ones((h,w,4),np.float32);a[:,:,:3]=pix[::-1].clip(0,255)/255
    im.pixels.foreach_set(a.ravel())
    im.filepath_raw=os.path.abspath(filepath)
    im.file_format=fmt
    if fmt=='JPEG':
        sc.render.image_settings.file_format=fmt;sc.render.image_settings.quality=98
        sc.view_settings.view_transform='Raw'
        im.save_render(im.filepath_raw,scene=sc)
        sc.view_settings.view_transform='Standard'
    else:im.save()
    bpy.data.images.remove(im)
def bake():
    nr=64
    dirs=[Vector((math.cos(i*2.39996)*sqrt(1-(2*(i+.5)/nr-1)**2),math.sin(i*2.39996)*sqrt(1-(2*(i+.5)/nr-1)**2),2*(i+.5)/nr-1)) for i in range(nr)]
    occ=np.zeros(len(P))
    for i in used:
        no=Vector(N[i]);o=Vector(P[i])+no*2
        for d in dirs:
            dot=no.dot(d)
            if dot>.05:
                dist=bvh.ray_cast(o,d,245)[3]
                if dist:occ[i]+=dot*(1-dist/246)**1.45*4/nr
    print('occlusion',occ.mean())
    tex=np.zeros((1024,1024,3))
    for n,(x,y,w,h,rot) in layout.items():
        kind=patches[n][2]
        mask=np.where([tag==n for tag,_,_ in F])[0]
        out=np.zeros((h*2,w*2,3))
        a,b,i,t=raster((UV[mask]-[x,y])*2,w*2,h*2)
        i=mask[i]
        def ip(p):return np.einsum('ijk,ij->ik',p,t)
        out[b,a]=pigment(kind,ip(U[i]),ip(paintP[I[i]]),unit(ip(N[I[i]])),ip(occ[I[i],None])[:,0])
        weights=np.zeros(out.shape[:2],float)
        weights[b,a]=1.
        m=weights.reshape(h,2,w,2).sum((1,3))
        pix=out.reshape(h,2,w,2,3).sum((1,3))/gray(np.maximum(m,1))
        # flood the borders of cutouts and fan poles
        m=(m>0).astype(float)
        for _ in range(7):
            zero=np.where(m==0)
            if not len(zero[0]):break
            count=np.zeros(len(zero[0]));q=np.zeros((len(count),3))
            for dy,dx in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,1),(-1,-1),(1,-1)]:
                a1=(zero[0]+dy).clip(0,h-1);b1=(zero[1]+dx).clip(0,w-1)
                q+=pix[a1,b1]
                count+=m[a1,b1]
            pix[zero]=q/gray(np.maximum(count,1))
            m[zero]=(count>0)
        tex[y-6:y+h+6,x-6:x+w+6]=np.pad(pix,((6,6),(6,6),(0,0)),'edge')
    srgb_image('Bake',tex,'tmp/plush.jpg','JPEG')
if 'reuse' not in args:bake()
albedo=bpy.data.images.load(os.path.abspath('tmp/plush.jpg'))
atlas=np.asarray(albedo.pixels[:],dtype=np.float32).reshape(1024,1024,4)[::-1,:,:3]*255
def sample(tex,uv):
    xx,yy=(uv-.5).T
    x=xx.astype(int);y=yy.astype(int)
    return blend(blend(tex[y,x],tex[y,x+1],xx-x),blend(tex[y+1,x],tex[y+1,x+1],xx-x),yy-y)
def view(X,angle=0,elev=0,w=520,h=720,margin=14,scale=None,centre=None,aa=1,tint=None):
    ang=math.radians(angle);tilt=math.radians(elev)
    L=np.array([sin(ang)*cos(tilt),-cos(ang)*cos(tilt),sin(tilt)])
    R=np.array([cos(ang),sin(ang),0])
    pts=X@np.stack([R,np.cross(R,L),L],1)
    low=pts[used,:2].min(0);high=pts[used,:2].max(0)
    if scale is None:scale=min((np.array([w,h])-2*margin)/np.maximum(high-low,1))
    if centre is None:centre=(low+high)/2
    pix=((pts[:,:2]-centre)*scale+[w*.5,h*.5])*aa
    img=np.zeros((h*aa,w*aa,4))
    a,b,i,t=raster(pix[I],w*aa,h*aa,pts[I,2])
    uv=np.einsum('ijk,ij->ik',UV[i],t)
    col=sample(atlas,uv)
    if tint is not None:
        col[np.array([patches[n][3] for n,_,_ in F])[i]]*=tint
    img[b,a,:3]=col;img[b,a,3]=1
    return img.reshape(h,aa,w,aa,4).mean((1,3))
def matte(im,bg=(255,228,202)):
    return im[:,:,:3]+(1-im[:,:,3:])*bg
def deform(action,fr):
    pose(action,fr)
    D=bones()
    mats=np.array([D[b.name] for b in rig.data.bones])
    return np.einsum('ikj,ij->ik',np.einsum('ij,jkl->ikl',WM,mats),HP)[:,:3]*1000
HP=np.column_stack([P*.001,np.ones(len(P))])
WM=np.array([[ws.get(b.name,0) for b in rig.data.bones] for ws in W])
if 'reuse' not in args or 'look' in args:
    idle=deform('idle',4)
    def shot(x,a,e=3,w=496,h=720):
        return matte(view(x,a,e,w,h,aa=2))
    srgb_image('Look',np.vstack([np.hstack([shot(idle,a) for a in [0,46,90]]),np.hstack([shot(idle,a) for a in [180,-50,-110]])]),'tmp/look.png')
    srgb_image('Body',np.hstack([shot(P,0,0),shot(P,165,18),shot(idle,145,32)]),'tmp/rest.png')
    pose()
