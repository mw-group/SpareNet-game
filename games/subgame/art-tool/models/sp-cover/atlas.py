from shape import *
import mathutils,os,time
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import bpy
SZ=1024
def pack(scale):
    free=[(0,0,SZ,SZ)]
    layout={}
    for k in sorted(charts,key=lambda s:-max(charts[s])):
        w,h=[int(x*scale)+10 for x in charts[k]]
        opt=[]
        for x,y,r,t in free:
            for a,b,rot in ((w,h,False),(h,w,True)):
                u=r-x-a;v=t-y-b
                if min(u,v)>=0:opt.append((min(u,v),max(u,v),x,y,a,b,rot))
        if not opt:return None
        _,_,x,y,a,b,rot=min(opt)
        layout[k]=(x+5,y+5,a-10,b-10,rot)
        items=[]
        for l,d,r,t in free:
            if x>=r or y>=t or x+a<=l or y+b<=d:items.append((l,d,r,t));continue
            if x>l:items.append((l,d,x,t))
            if x+a<r:items.append((x+a,d,r,t))
            if y>d:items.append((l,d,r,y))
            if y+b<t:items.append((l,y+b,r,t))
        free=[f for f in items if not any(l<=f[0] and d<=f[1] and r>=f[2] and t>=f[3] and f!=(l,d,r,t) for l,d,r,t in items)]
    return layout

def prepare():
    for j in range(970,500,-3):
        layout=pack(j/1000)
        if layout:break
    print('scale',j,'area',sum(w*h for x,y,w,h,r in layout.values())/SZ**2)
    for m in models.values():
        m.uv=[]
        for k,uv in m.maps:
            x,y,w,h,rot=layout[k]
            m.uv.append([((x+(1-v if rot else u)*w)/SZ,(y+(u if rot else v)*h)/SZ) for u,v in uv])
        m.uv=np.asarray(m.uv)
        m.tree=BVHTree.FromPolygons(m.v,m.f,all_triangles=True)
        hit=[(i,j) for i,j in m.tree.overlap(m.tree) if i<j and not set(m.f[i]).intersection(m.f[j])]
        print(m.name,'intersections',len(hit),hit[:6])
        assert not hit
        uv=m.uv*SZ
        A=uv[:,1]-uv[:,0];B=uv[:,2]-uv[:,0]
        areas=A[:,0]*B[:,1]-A[:,1]*B[:,0]
        for k in set(z[0] for z in m.maps):
            ids=[i for i,t in enumerate(m.maps) if t[0]==k]
            s=areas[ids]
            bad=np.array(ids)[s*np.sign(np.median(s))<=0]
            assert not len(bad), (k,'folded UVs',bad)
    return layout

def raster(m,layout):
    planes=np.zeros((SZ,SZ,13),np.float32)
    groups=np.zeros((SZ,SZ),np.int16)-1
    labels=list(layout)
    cnt=0
    for i,(f,(name,uv)) in enumerate(zip(m.f,m.maps)):
        a,b,c=m.uv[i]*SZ
        x0,y0=np.floor(np.minimum(np.minimum(a,b),c)).astype(int)
        x1,y1=np.ceil(np.maximum(np.maximum(a,b),c)).astype(int)
        yy,xx=np.mgrid[y0:y1,x0:x1]
        x=xx+.5-a[0];y=yy+.5-a[1]
        e=b-a;g=c-a;d=e[0]*g[1]-e[1]*g[0]
        if abs(d)<.00001:continue
        u=(x*g[1]-y*g[0])/d;v=(e[0]*y-e[1]*x)/d
        mask=(u>=-1.e-6)&(v>=-1.e-6)&(u+v<=1.000001)
        yy=yy[mask];xx=xx[mask];u=u[mask];v=v[mask]
        cnt+=np.count_nonzero((groups[yy,xx]>=0)&(u>.001)&(v>.001)&(u+v<.999))
        groups[yy,xx]=labels.index(name)
        ids=list(f)
        mat=np.column_stack((m.v[ids],m.n[ids],m.attr[ids],uv,[i]*3))
        planes[yy,xx]=np.stack((1-u-v,u,v),axis=1)@mat
    assert not cnt, (m.name,'overlapping texels',cnt)
    coords=np.where(groups>=0);G=groups[coords]
    values=planes[coords].astype(float)
    values[:,3:6]/=np.maximum(np.linalg.norm(values[:,3:6],axis=1,keepdims=True),1.e-6)
    return coords,np.array(labels)[G],values

def occlude(m,xy,samples,quick=False):
    if quick:return np.zeros((len(samples),2))
    y,x=xy
    sel=(x%3==1)&(y%3==1)
    pos=samples[sel,:3];norm=samples[sel,3:6]
    pts=pos+norm*.002
    rays=[]
    for i in range(38):
        z=(i+.5)/19-1;r=sqrt(1-z*z)
        d=Vector((r*cos(i*2.4),r*sin(i*2.4),z))
        rays.append((d,False))
    sun=Vector((-.73,-.6,.65)).normalized()
    tangent=sun.cross(Vector((0,0,1))).normalized()
    bitan=tangent.cross(sun)
    for i in range(16):
        angle=i*2.4
        rd=.41*sqrt((i+.5)/16)
        d=(sun+tangent*(cos(angle)*rd)+bitan*(sin(angle)*rd)).normalized()
        rays.append((d,True))
    results=np.zeros((len(pts),4))
    cast=m.tree.ray_cast
    for i,p in enumerate(pts):
        src=Vector(p);n=Vector(norm[i])
        a=b=c=e=0.
        for d,k in rays:
            wt=n.dot(d)
            if wt<=0:continue
            dist=cast(src,d,1.9 if k else .48)[3]
            if k:
                c+=wt
                if dist is not None:e+=wt
            else:
                b+=wt
                if dist is not None:a+=wt*(1-dist/.48)**1.5
        results[i]=(a/(b+.01),e/(c+.5),1,0)
    buf=np.zeros((SZ,SZ,4),np.float32)
    buf[y[sel],x[sel]]=results
    for axis in (0,1):
        for offset in (1,2):
            buf=buf*2+np.roll(buf,offset,axis)+np.roll(buf,-offset,axis)
    vals=buf[xy]
    return vals[:,:2]/np.maximum(1,vals[:,2:3])
def bake(layout,quick=False):
    import paint
    pic=np.zeros((SZ,SZ,3),np.float32);present=np.zeros((SZ,SZ),bool)
    for m in models.values():
        start=time.time()
        xy,labels,vals=raster(m,layout)
        occ=occlude(m,xy,vals,quick)
        pic[xy]=paint.paint(m,labels,vals,occ)
        present[xy]=True
        print('painted',m.name,round(time.time()-start,2),'s',flush=True)
    for _ in range(12):
        mask=present.copy()
        for a,b in [(0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)]:
            take=(~present)&np.roll(mask,(a,b),(0,1))
            rows,cols=np.nonzero(take)
            pic[take]=pic[(rows-a)%SZ,(cols-b)%SZ]
            present[take]=True
    pic=np.clip(pic/255,0,1)
    pixels=np.ones((SZ,SZ,4),np.float32)
    pixels[:,:,:3]=np.where(pic<.04045,pic/12.92,((pic+.055)/1.055)**2.4)
    img=bpy.data.images.new('Buttercream',SZ,SZ,alpha=False,float_buffer=True)
    img.pixels.foreach_set(pixels.flatten())
    s=bpy.context.scene
    s.view_settings.view_transform='Standard'
    s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=98
    img.save_render(os.path.abspath('atlas.jpg'),scene=s)
    return bpy.data.images.load(os.path.abspath('atlas.jpg'))
