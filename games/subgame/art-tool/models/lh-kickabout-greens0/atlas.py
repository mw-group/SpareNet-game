"""Chart packing and sampling of the sculpt in UV space."""
import numpy as np
import bpy,math,time
from forms import charts,F,V
from mathutils import Vector
def pack(scale,gap=12,method=0):
    sizes=[(int(w*scale+gap),int(h*scale+gap),n) for n,(w,h,r) in charts.items()]
    sizes.sort(key=lambda p:[max(p[:2]),p[0]*p[1],min(p[:2])][method%3],reverse=True)
    rects=[(0,0,1024,1024)]; out={}
    for w,h,n in sizes:
        options=[]
        for x,y,a,b in rects:
            for r in (0,1):
                u,v=(h,w) if r else (w,h)
                if u>a or v>b:continue
                score=(min(a-u,b-v),max(a-u,b-v)) if method<3 else (a*b-u*v,min(a-u,b-v))
                options.append((score,x,y,u,v,r))
        if not options:return
        _,x,y,u,v,r=min(options)
        out[n]=(x+gap//2,y+gap//2,u-gap,v-gap,r)
        new=[]
        for l,d,a,b in rects:
            if l>=x+u or d>=y+v or l+a<=x or d+b<=y:new.append((l,d,a,b));continue
            if l<x:new.append((l,d,x-l,b))
            if d<y:new.append((l,d,a,y-d))
            if l+a>x+u:new.append((x+u,d,l+a-x-u,b))
            if d+b>y+v:new.append((l,y+v,a,d+b-y-v))
        rects=[(l,d,a,b) for l,d,a,b in set(new) if a>10 and b>10 and not any(L<=l and D<=d and L+A>=l+a and D+B>=d+b and a*b<A*B for L,D,A,B in new)]
    return out
def unwrap(me):
    for factor in np.arange(.94,.6,-.005):
        for method in [0,1,3,4,2,5]:
            slots=pack(factor,method=method)
            if slots:break
        if slots:break
    print('packing',factor,method)
    layer=me.uv_layers.new(name='Paint')
    keys=np.array([name for _,name,_ in F])
    st=np.array([st for _,name,st in F],float)
    uv=np.zeros_like(st)
    for name,(ox,oy,w,h,rot) in slots.items():
        ix=keys==name
        q=st[ix]; rows=charts[name][2]
        if rows is not None:q[:,:,1]=np.interp(q[:,:,1],np.arange(len(rows)),rows)
        q-=q.min(axis=(0,1));q/=q.max(axis=(0,1))
        if rot:q=q[:,:,::-1]
        uv[ix]=q*(w,h)+(ox,oy)
    for p,(idx,name,_) in zip(me.polygons,F):
        for j in p.loop_indices:
            layer.data[j].uv=uv[p.index,idx.index(me.loops[j].vertex_index)]/1024
    return keys,st,uv
def occlusion(me,tree):
    # diffuse visibility sampled at vertices and edge midpoints
    n=np.array([v.normal[:] for v in me.vertices])
    p=np.asarray(V)
    E=np.asarray([e.vertices[:] for e in me.edges])
    idx={tuple(sorted(e)):i+len(p) for i,e in enumerate(E)}
    mids=np.array([[idx[tuple(sorted((a,b)))] for a,b in zip(f,f[1:]+f[:1])] for f,name,st in F])
    p=np.vstack([p,p[E].mean(axis=1)])
    n=np.vstack([n,n[E].mean(axis=1)])
    n/=np.linalg.norm(n,axis=1)[:,None].clip(.001)
    rays=[]
    for j in range(124):
        z=2*(j+.5)/124-1
        a=j*2.39996323;r=math.sqrt(1-z*z)
        rays.append(Vector((r*math.cos(a),r*math.sin(a),z)))
    ao=[]
    for co,no in zip(p,n):
        N=Vector(no);O=Vector(co)+N*1.75
        total=0
        for d in rays:
            dot=N.dot(d)
            if dot<=.07:continue
            hit=tree.ray_cast(O,d,192)[3]
            if hit is not None:total+=dot*(1-hit/192)**2
        ao.append(min(.87,total/30.85))
    return mids,np.asarray(ao),n[:len(me.vertices)]
def raster(me,tree,unwrapping,paint):
    keys,st,uv=unwrapping
    mids,ao,norm=occlusion(me,tree)
    print('baking')
    verts=np.array(V); ids=np.array([f for f,tex,c in F])
    # Locate texel centres in their triangles, then shade whole charts at once
    pix=np.full((1024,1024),-1,np.int32)
    bary=np.zeros((1024,1024,3),float)
    for j,tri in enumerate(uv):
        low=np.floor(tri.min(axis=0)).astype(int)
        high=np.ceil(tri.max(axis=0)).astype(int)
        u,v=tri[1]-tri[0],tri[2]-tri[0]
        y,x=np.mgrid[low[1]:high[1],low[0]:high[0]]
        a,b=x+.5-tri[0,0],y+.5-tri[0,1]
        d=u[0]*v[1]-u[1]*v[0]
        l=(a*v[1]-b*v[0])/d
        m=(b*u[0]-a*u[1])/d
        take=(l>=-1e-7)&(m>=-1e-7)&(l+m<=1.0000001)
        i=(y[take],x[take])
        pix[i]=j
        bary[i]=np.stack([(1-l-m)[take],l[take],m[take]],axis=-1)
    fill=pix>=0
    print('coverage',fill.mean(),'min normal',min(np.linalg.norm(norm,axis=1)))
    result=np.zeros((1024,1024,3),float)
    for name in charts:
        loc=np.where(fill & (keys[pix]==name))
        f=pix[loc]; w=bary[loc]; indices=ids[f]
        def interp(values):return (values*w[:,:,None]).sum(axis=1)
        pos=interp(verts[indices])
        n=interp(norm[indices]); n/=np.linalg.norm(n,axis=1).clip(.001)[:,None]
        # Piecewise linear interpolation on a midpoint refinement
        mw=np.maximum(2*w-1,0)
        q=np.maximum(1-2*np.roll(w,1,axis=1)-mw.sum(axis=1,keepdims=True),0)
        shade=(ao[indices]*mw).sum(axis=1)+(ao[mids[f]]*q).sum(axis=1)
        result[loc]=paint(name,pos.T,n.T,interp(st[f]).T,shade)
    result=np.clip(result,0,255)
    # Bake a bleed border to the middle of the gutter.
    for k in range(10):
        old=fill.copy()
        for axis,d in ((0,1),(1,-1),(1,1),(0,-1)):
            add=np.roll(old,d,axis)&~fill
            y,x=np.where(add); result[y,x]=result[(y-d*(axis==0))%1024,(x-d*(axis==1))%1024]
            fill|=add
    result[~fill]=(91,51,38)
    return result
def save_jpg(im,filename):
    # Non-colour input for the byte buffer, convert through Blender with standard sRGB.
    img=bpy.data.images.new('Ochre',1024,1024,alpha=False,float_buffer=False)
    img.colorspace_settings.name='sRGB'
    rgba=np.concatenate([im/255,np.ones((1024,1024,1))],axis=2)
    img.pixels.foreach_set(rgba.astype(np.float32).ravel());img.update()
    fmt=bpy.context.scene.render.image_settings
    fmt.file_format='JPEG';fmt.quality=98;fmt.color_mode='RGB'
    img.save_render(str(filename))
    fmt.file_format='PNG';fmt.color_mode='RGBA'
    return bpy.data.images.load(str(filename),check_existing=False)
