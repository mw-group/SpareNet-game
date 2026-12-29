def pixels(file):
    img=bpy.data.images.load(str(DIR/file),check_existing=False)
    img.colorspace_settings.name='Non-Color'
    w,h=img.size
    a=np.empty(w*h*4,'f')
    img.pixels.foreach_get(a);bpy.data.images.remove(img)
    return a.reshape(h,w,4)[::-1,:,:3].copy()*255
def save_pixels(file,a):
    h,w,ch=a.shape
    if ch==3:a=np.concatenate([a,np.ones((h,w,1),'f')*255],2)
    out=bpy.data.images.new('Print',w,h,alpha=True,float_buffer=False)
    out.colorspace_settings.name='Non-Color'
    out.pixels.foreach_set((a[::-1].astype('f')/255).ravel())
    out.file_format='PNG';out.filepath_raw=str(DIR/file)
    out.save()
    bpy.data.images.remove(out)
def sample(img,x,y):
    x=x.clip(0,img.shape[1]-1.01);y=y.clip(0,img.shape[0]-1.01)
    u=x.astype('i');v=y.astype('i');fx=(x-u)[:,None];fy=(y-v)[:,None]
    return lerp(lerp(img[v,u],img[v,u+1],fx),lerp(img[v+1,u],img[v+1,u+1],fx),fy)
def cubic(x):
    t=x.clip(0,1)
    return t*t*(3-2*t)
def blend(a,b,t):return a+(b-a)*np.asarray(t)[...,None]
def tint(g,r,g1,b):return g[:,None]*np.array([r,g1,b])
def G(t):return np.exp(-t*t)
def lookup(x,*coords):return np.interp(x,coords[::2],coords[1::2])
def encode(name,ar,jpeg=True):
    h,w,c=ar.shape
    temp=bpy.data.images.new('Map',width=w,height=h,alpha=c==4,float_buffer=False)
    temp.colorspace_settings.name='Non-Color'
    rgba=np.ones((h,w,4),'f')
    rgba[:,:,:c]=ar[::-1]*(1/255)
    temp.pixels.foreach_set(rgba.ravel())
    setting=sc.render.image_settings
    setting.file_format='JPEG' if jpeg else 'PNG'
    setting.color_mode='RGB' if jpeg else 'RGBA'
    setting.quality=95;setting.compression=20
    sc.view_settings.view_transform='Raw'
    temp.save_render(str(DIR/('tmp/'+name+('.jpg' if jpeg else '.png'))),scene=sc)
    bpy.data.images.remove(temp)
portrait_tags=['hat','face','neck','glass0','glass1','rim']
lens_tags=portrait_tags[3:]
def coords(region,uv,lod):
    u,v=uv.T
    def remap(src,dst):
        a,b,c,d=src;i,j,k,l=dst
        return np.column_stack([i+(k-i)*(u-a)/(c-a), j+(l-j)*(v-b)/(d-b)])
    if region=='body':return remap((6,6,506,363),(9,9,498,357) if lod else (6,6,604,409))
    if region in ('hat','face','neck'):
        if lod:return remap((516,6,1018,363),(517,9,1015,357))
        # Put more texels per cm at the eyes and lips
        return np.column_stack([lookup(u,516,6,657.1875,244,876.8125,780,1018,1018),
               lookup(v,6,6,130,361,162,417,295,772,363,890)])
    if region in lens_tags:
        i=lens_tags.index(region)
        return remap([(548,881,777,1018),(789,881,965,1018),(976,881,1018,1017)][i],
               ([(550,891,767,1014),(786,891,948,1014),(967,891,1015,1014)] if lod else
                [(6,896,502,1018),(509,896,963,1018),(970,896,1018,1018)])[i])
    if region=='lead':return np.column_stack([280+(v-239)*2,979+(u-952)*.53]) if lod else np.column_stack([905+(v-239),717+(u-952)*.38])
    if region=='sole':
        k=(u>150).astype(int)
        if lod:return np.column_stack([u,v+(v-969)*(-.15)+6])
        return np.column_stack([907+(u-86-100*k)*2.24,310+204*k+(v-968)*4.13])
    if region in ('aerial','mic','case'):
        i=('aerial','mic','case').index(region)
        return remap([(950,708,1018,740),(804,715,940,796),(950,743,1018,791)][i],
              ([(947,711,1015,739),(806,711,926,791),(947,757,1015,790)] if lod else
               [(905,748,1018,796),(904,804,1018,918),(905,928,1018,1018)])[i])
    k=int(region.endswith('.R'))
    if region.startswith('leg'):
        return remap((6+271*k,374,267+271*k,959), (9+270*k,375,260+270*k,955) if lod else (6+302*k,416,301+302*k,1018))
    if region.startswith('sleeve'):
        return remap((548+240*k,374,778+240*k,698),(549+242*k,375,773+242*k,691) if lod else (610,6+390*k,897,389+390*k))
    if region.startswith('glove'):
        return remap((548+128*k,708,666+128*k,796),(549+128*k,710,658+128*k,790) if lod else (904,6+152*k,1018,151+152*k))
    j=np.floor((u-547)/47)
    return np.column_stack([549+j*48+(u-548-47*j)*.79,810+(v-806)*.94]) if lod else np.column_stack([610+(j%5)*59+(u-548-47*j)*1.38,787+k*118+(v-806)*1.61])
def map_uvs(ob,lod,write=False):
    me=ob.data
    st=getarr(me.uv_layers.active.data,'uv',2)*[1024,-1024]+[0,1024]
    result=st.copy()
    ii=getarr(me.attributes['part'].data,'value',1,'i').ravel()
    for i,r in enumerate(tags):
        loc=(np.where(ii==i)[0][:,None]*3+np.arange(3)).ravel()
        result[loc]=coords(r,st[loc],lod)
    if write:
        putarr(me.uv_layers.active.data,'uv',result/[1024,-1024]+[0,1])
        me.update()
    return st,result.reshape(-1,3,2).astype('f')/1024,ii
def unit(a):
    return a/np.maximum(1e-12,np.linalg.norm(a,axis=-1,keepdims=True))
def dot(a,b):return (a*b).sum(-1)
def analyze(me):
    # Bent creases take dust and bright ridges lose dye. Estimate signed
    # mean curvature with the change of normal around each one-ring.
    co=getarr(me.vertices,'co',3)
    no=getarr(me.vertices,'normal',3)
    edges=getarr(me.edges,'vertices',2,'i')
    a,b=edges.T
    ramp=dot(no[a]-no[b],unit(co[a]-co[b]))
    bend=(np.bincount(a,ramp,len(co))+np.bincount(b,ramp,len(co)))/np.bincount(edges.ravel())
    ao=np.ones(len(co),'f')
    if 'draft' not in args:
        # exclude optical shield from the occluders
        ids=getarr(me.attributes['part'].data,'value',1,'i').ravel()
        tri=getarr(me.loops,'vertex_index',1,'i').reshape(-1,3)
        sel=~np.isin(ids,[tags.index(t) for t in lens_tags])
        tree=BVHTree.FromPolygons(co.tolist(),tri[sel].tolist(),all_triangles=True)
        dirs=[Vector((math.sqrt(1-z*z)*cos(2.39996*i),math.sqrt(1-z*z)*sin(2.39996*i),z)) for i,z in enumerate(np.linspace(-.976,.976,42))]
        for i in np.unique(tri[sel]):
            x=Vector(co[i]);n=Vector(no[i])
            point=x+n*.00043
            value=total=0
            for d in dirs:
                t=d.dot(n)
                if t<.04:continue
                total+=t
                hit=tree.ray_cast(point,d,.12)[3]
                if hit:value+=t*(1-hit/.12)**2
            ao[i]=1-value/total
    log('AO & curvature',ao.min(),ao.mean(),bend.min(),bend.max())
    st=np.column_stack([getarr(me.attributes['coord'+str(i)].data,'value',1) for i in range(4)])
    return np.column_stack([co/S*[1,1,-1]+[0,770,1004],st,no,ao,bend]).astype('f')
def raster(tri,mask,W,H,start,values):
    # Scan-convert batches of triangles in a horizontal tile. Faces are
    # addressed by chart, so even very close finger webs project separately.
    xy=tri*W-[.5,start+.5]
    lo=np.maximum([0,0],np.ceil(xy.min(1))).astype('i')
    hi=np.minimum([W-1,H-1],np.floor(xy.max(1))).astype('i')
    sizes=hi-lo+1
    order=np.where(mask&(sizes.min(1)>0))[0]
    sizes=sizes[order]
    count=sizes[:,0]*sizes[:,1]
    ends=np.cumsum(count)
    field=np.zeros((H*W,values.shape[-1]),'f')
    owner=np.full(H*W,-1,'i')
    i=0
    while i<len(order):
        base=0 if not i else ends[i-1]
        j=min(len(order),np.searchsorted(ends,base+340000)+1)
        which=np.repeat(np.arange(i,j),count[i:j])
        lin=np.arange(ends[j-1]-base)+base-(ends[which]-count[which])
        face=order[which]
        yy,xx=np.divmod(lin,sizes[which,0])
        x=xx+lo[face,0];y=yy+lo[face,1]
        ax,ay=xy[face,0].T;bx,by=xy[face,1].T;cx,cy=xy[face,2].T
        bx-=ax;cx-=ax;by-=ay;cy-=ay
        det=bx*cy-by*cx
        dx=x-ax;dy=y-ay
        b=(dx*cy-dy*cx)/det;c=(dy*bx-dx*by)/det
        valid=(b>=-1e-6)&(c>=-1e-6)&(b+c<=1.000001)
        b=b[valid,None].astype('f');c=c[valid,None].astype('f')
        f=face[valid]
        address=y[valid]*W+x[valid]
        owner[address]=f
        field[address]=values[f,0]*(1-b-c)+values[f,1]*b+values[f,2]*c
        i=j
    return owner,field
def bleed(images,valid,times):
    # propagate only from the nearest valid side until the gutter closes
    for n in range(times):
        d=np.zeros_like(valid)
        for j,(x,y) in enumerate([(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]):
            a,b=np.where(np.roll(valid,(y,x),(0,1))&~(valid|d))
            if not len(a):continue
            d[a,b]=True
            for im in images:im[a,b]=im[(a-y)%len(im),(b-x)%len(im)]
        valid|=d
        if not d.any():break
def basis(me):
    me.calc_tangents(uvmap=me.uv_layers.active.name)
    data=np.column_stack([getarr(me.loops,'normal',3),getarr(me.loops,'tangent',3),getarr(me.loops,'bitangent_sign',1)])
    me.free_tangents()
    return data.reshape(-1,3,7)
def bake(ob,isfar):
    luv,ltag,li=map_uvs(ob,isfar,True)
    if 'cache' in args:return
    huv,htag,hi=map_uvs(high,isfar)
    high_ix=getarr(high.data.loops,'vertex_index',1,'i').ravel()
    values=np.column_stack([fine[high_ix],huv]).astype('f').reshape(-1,3,14)
    frame=basis(ob.data)
    for name in (['far'] if isfar else ['body','head']):
        W=(1024 if isfar else (1024 if 'draft' in args else 4096))
        group=np.array([name=='far' or (name=='head')==(r in portrait_tags) for r in tags])
        rgba=np.empty((W,W,4),np.uint8);rgba[:]=[38,39,46,255]
        ortho=np.zeros((W,W,3),np.float32)
        orm=np.zeros((W,W,3),np.uint8);orm[:]=[255,170,0]
        valid=np.zeros((W,W),bool)
        height=np.zeros((W,W),'f')
        for sy in range(0,W,256):
            a,inter=raster(htag,group[hi],W,256,sy,values)
            b,tbn=raster(ltag,group[li],W,256,sy,frame)
            ok=(a>=0)&(b>=0)
            for i,tag in enumerate(tags):
                loc=np.flatnonzero(ok&(hi[a]==i))
                for j in range(0,len(loc),92000):
                    k=loc[j:j+92000]
                    yy,xx=np.divmod(k,W);yy+=sy
                    info=inter[k]
                    norm=unit(tbn[k,:3])
                    tan=tbn[k,3:6]
                    tan=unit(tan-norm*dot(tan,norm)[:,None])
                    bit=np.cross(norm,tan)*np.sign(tbn[k,6:])
                    nh=unit(info[:,7:10])
                    ortho[yy,xx]=np.column_stack([dot(tan,nh),dot(bit,nh),dot(norm,nh).clip(.13)])
                    rgb,h,maps=paintcoat(tag,info,xx,yy)
                    rgba[yy,xx]=rgb.clip(0,255)
                    height[yy,xx]=h
                    orm[yy,xx]=maps.clip(0,255)
                    valid[yy,xx]=True
            del inter,tbn
            if (sy+256)%1024==0:log(name,sy+256)
        log(name,'coverage',valid.mean())
        # Emboss the micro-height field over the projected limit normals.
        # v points upward in Blender, hence the reversal of the row derivative.
        normal=np.empty((W,W,3),np.uint8)
        for y in range(0,W,256):
            sl=slice(y,y+256)
            top=np.arange(y,y+256)-1;bot=(top+2)%W
            h=height[sl]
            du=np.roll(h,-1,1)-np.roll(h,1,1);dv=height[bot]-height[top]
            geom=ortho[sl]
            geom[:,:,0]-=du.clip(-.58,.58)*.5
            geom[:,:,1]+=dv.clip(-.58,.58)*.5
            normal[sl]=np.clip(128+127*unit(geom),0,255)
        normal[~valid]=[128,128,255]
        del ortho,height
        bleed([rgba,normal,orm],valid,10 if W==1024 else 14)
        encode(name+'-base',rgba[:,:,:3] if name=='body' else rgba,name=='body')
        encode(name+'-normal',normal)
        encode(name+'-orm',orm)
        log('saved',name)
if 'cache' not in args:
    if 'draft' in args:
        high=body.copy();high.data=body.data.copy()
    fine=analyze(high.data)
    stage('paint')
bake(body,False)
bake(far,True)
