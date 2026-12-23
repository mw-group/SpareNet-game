"""Pack authored chart bounds and rasterise interpolated surface samples."""
import numpy as np,random
import form
def pack(factor,seed):
    rng=random.Random(seed)
    rects={t:(int(w*factor+.5)+9,int(h*factor+.5)+9) for t,(w,h) in form.boxes.items()}
    def key(t):
        w,h=rects[t];return [w*h,max(w,h),w+h][seed%3]*(1+rng.random()*.16)
    free=[(0,0,512,512)];placed={}
    for t in sorted(rects,key=key,reverse=True):
        w,h=rects[t]
        opts=[]
        for k,l in ((w,h),(h,w)):
            for x,y,W,H in free:
                if k>W or l>H:continue
                cost=[min(W-k,H-l),W*H-k*l,min(W-k,H-l)][(seed//3)%3]
                opts.append((cost,max(W-k,H-l),x,y,k,l))
        if not opts:return
        _,_,a,b,w,h=min(opts)
        placed[t]=(a+4.5,b+4.5,w-9,h-9,w!=rects[t][0])
        spaces=[]
        for x,y,W,H in free:
            if a>=x+W or a+w<=x or b>=y+H or b+h<=y:spaces.append((x,y,W,H));continue
            if a>x:spaces.append((x,y,a-x,H))
            if b>y:spaces.append((x,y,W,b-y))
            if a+w<x+W:spaces.append((a+w,y,x+W-a-w,H))
            if b+h<y+H:spaces.append((x,b+h,W,y+H-b-h))
        free=[]
        for r in sorted(set(spaces),key=lambda q:-q[2]*q[3]):
            x,y,W,H=r
            if not any(i<=x and j<=y and i+k>=x+W and j+l>=y+H for i,j,k,l in free):free.append(r)
    return placed
def layout():
    for f in np.arange(1.06,.65,-.01):
        for i in range(12):
            b=pack(f,i)
            if b:
                print('packing scale',round(f,2),'boxes',sum(k*l for _,_,k,l,_ in b.values())/512**2)
                return b
    raise ValueError('packing failed')
def remap(t,uv,arr):
    x,y,w,h,swap=arr[t]
    return (uv[:,::-1] if swap else uv)*[w,h]+[x,y]
def loops(obj,arr):
    uv=obj.data.uv_layers.new(name='Gouache')
    a=np.concatenate([remap(t,p,arr) for t,q,p,sh in form.F])/512
    uv.data.foreach_set('uv',np.ascontiguousarray(a,dtype='f').ravel())
    obj.data.update()
def raster(ids,values,w,h):
    # UV rectangles use a bottom left origin.
    image=np.zeros((h,w,values.shape[-1]+1),'f')
    for i in ids:
        a,b,c=values[i,:,:2]*[w,h]
        x0,y0=np.floor(np.minimum.reduce([a,b,c])).astype(int)
        x1,y1=np.ceil(np.maximum.reduce([a,b,c])).astype(int)
        y,x=np.mgrid[y0:y1,x0:x1]
        dx=x+.5-a[0];dy=y+.5-a[1];b-=a;c-=a
        d=b[0]*c[1]-b[1]*c[0]
        assert abs(d)>1e-8,(i,d)
        u=(dx*c[1]-dy*c[0])/d;v=(dy*b[0]-dx*b[1])/d
        ok=(u>-.0001)&(v>-.0001)&(u+v<1.0001)
        u=u[ok,None];v=v[ok,None]
        m,n,o=values[i]
        image[y[ok],x[ok],:-1]=m+(n-m)*u+(o-m)*v
        image[y[ok],x[ok],-1]=1
    return image
def bake(obj,arr,sup=2):
    from paint import shade
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    from math import pi,sin,cos,sqrt
    m=obj.data
    tree=BVHTree.FromPolygons(form.P,[f[1] for f in form.F],all_triangles=True)
    dirs=[]
    for k in range(88):
        a=2*pi*.61803399*k;z=(k+.5)/44-1;r=sqrt(1-z*z)
        dirs.append(Vector((cos(a)*r,sin(a)*r,z)))
    vals=[]
    for v in m.vertices:
        n=v.normal;p=v.co+n*.003;occ=total=0
        for d in dirs:
            w=d.dot(n)
            if w<=.025:continue
            hit,_,_,dist=tree.ray_cast(p,d,.22)
            if hit:occ+=w*(1-dist/.22)**2
            total+=w
        vals.append([*v.co,*n,occ/max(.1,total)])
    vals=np.array(vals)
    samples=np.array([np.column_stack((uv,vals[list(q)])) for t,q,uv,_ in form.F])
    img=np.zeros((512*sup,512*sup,3),'f');img[:]=[69,34,46]
    mask=np.zeros((512*sup,512*sup),bool)
    for t,(x,y,w,h,swap) in arr.items():
        ids=[i for i,f in enumerate(form.F) if f[0]==t]
        tile=raster(ids,samples,(h if swap else w)*sup,(w if swap else h)*sup)
        if swap:tile=tile.transpose(1,0,2)
        yy,xx=np.where(tile[:,:,-1]>0)
        from shade import local
        if t.startswith(('cane','tail','arm','sprig','sepal','bloom','mantle','socket','band','well','neck')):
            illum=local(tile,w,h,tree)[yy,xx]
        else:illum=np.zeros((len(xx),2))
        rgb=shade(t,np.column_stack((tile[yy,xx,:-1],illum)))
        if not np.isfinite(rgb).all():raise ValueError(t)
        uy=yy+round(y*sup);ux=xx+round(x*sup)
        img[uy,ux]=rgb;mask[uy,ux]=True
    print('occupied',mask.mean())
    # extend across the gutter, never sampling a different island through a mip border
    for _ in range(8*sup):
        new=mask.copy()
        for a,b in ((0,1),(0,-1),(1,1),(1,-1)):
            yy,xx=np.where(~new&np.roll(mask,b,a))
            img[yy,xx]=img[(yy-(a==0)*b)%len(img),(xx-(a==1)*b)%len(img)]
            new[yy,xx]=True
        mask=new
    return np.clip(img,0,255).reshape(512,sup,512,sup,3).mean((1,3))
