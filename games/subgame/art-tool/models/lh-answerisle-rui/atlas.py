import numpy as np, math,random
from collections import defaultdict
def layout(sizes):
    # Maximal free rectangles. Padding belongs to the chart, including around the border.
    rng=random.Random(9876)
    for factor in (1,.992,.98,.97,.96,.95,.94,.93,.92,.91,.9,.89):
        for attempt in range(120):
            dims={n:(round(w*factor)+12,round(h*factor)+12) for n,(w,h) in sizes.items()}
            rects=[(0,0,1024,1024)]
            pack={}
            def key(n):
                w,h=dims[n]
                return [w*h,max(w,h),w+h,min(w,h)][attempt%4]*(1+rng.random()*(attempt//12)*.075)
            for name in sorted(sizes,key=key,reverse=True):
                w,h=dims[name]
                options=[]
                for x,y,X,Y in rects:
                    for a,b,rot in [(w,h,False),(h,w,True)]:
                        u,v=X-x-a,Y-y-b
                        if min(u,v)<0:continue
                        k=[(min(u,v),max(u,v)),(max(u,v),min(u,v)),(u*v+u*b+v*a,min(u,v)),(y+b,x)][attempt//4%4]
                        options.append((k,x,y,a,b,rot))
                if not options:break
                k,l,t,tw,th,rot=min(options)
                r=l+tw; bot=t+th
                pack[name]=(l+6,t+6,tw-12,th-12,rot)
                new=[]
                for x,y,X,Y in rects:
                    if l>=X or r<=x or t>=Y or bot<=y:new.append((x,y,X,Y));continue
                    if l>x:new.append((x,y,l,Y))
                    if t>y:new.append((x,y,X,t))
                    if r<X:new.append((r,y,X,Y))
                    if bot<Y:new.append((x,bot,X,Y))
                rects=[(x,y,X,Y) for x,y,X,Y in new if not any(i<=x and j<=y and k>=X and m>=Y and (i,j,k,m)!=(x,y,X,Y) for i,j,k,m in new)]
            else:
                print('Atlas scale',factor,'occupancy',sum(w*h for x,y,w,h,r in pack.values())/1024**2)
                return pack
    raise ValueError()
def mapping(fs,sizes):
    pack=layout(sizes)
    uvs=[]
    for n,f,uv in fs:
        x,y,w,h,turn=pack[n]
        uvs.append([((x+w*(v if turn else u))/1024,(y+h*(1-u if turn else v))/1024) for u,v,t in uv])
    return uvs
def occlusion(points,normals,tris):
    # Integrate the solid angle of the other inward-facing facets over a cosine hemisphere.
    a,b,c=points[tris].transpose(1,0,2)
    q=np.cross(b-a,c-a)*.5
    center=(a+b+c)/3
    out=[]
    for i in range(0,len(points),96):
        delta=center[None,:,:]-points[i:i+96,None,:]
        d2=np.einsum('ijk,ijk->ij',delta,delta)
        f=np.maximum(0,np.einsum('ijk,ik->ij',delta,normals[i:i+96]))
        b=np.maximum(0,-np.einsum('ijk,jk->ij',delta,q))
        solid=np.minimum(.095,f*b/(math.pi*(d2+.00022)**2))/(1+d2/.044)
        out.extend(solid.sum(axis=1))
    return np.minimum(.92,out)
def paintmesh(me,fs,uvs):
    import paint
    points=np.asarray([v.co[:] for v in me.vertices],dtype='f')
    normals=np.asarray([v.normal[:] for v in me.vertices],dtype='f')
    me.calc_loop_triangles()
    tris=np.array([t.vertices[:] for t in me.loop_triangles])
    ao=occlusion(points,normals,tris)
    info=np.column_stack([points,normals,ao]).astype('f')
    samples=2
    size=1024*samples
    coords=np.zeros((size,size,10),'f')
    tags=np.zeros((size,size),'i')
    names={}
    for tri in me.loop_triangles:
        p=tri.polygon_index
        name,orig,uv=fs[p];uv2=uvs[p]
        idx=[orig.index(j) for j in tri.vertices]
        attr=np.column_stack([np.array(uv)[idx],info[list(tri.vertices)]])
        xyz=(np.array(uv2)[idx]*size-.5)
        lo=np.maximum(0,np.ceil(xyz.min(axis=0)).astype(int));hi=np.minimum(size-1,xyz.max(axis=0).astype(int))
        if (hi<lo).any():continue
        x0,y0=xyz[0];(dx,dy),(ex,ey)=xyz[1:]-xyz[0]
        det=dx*ey-dy*ex
        if abs(det)<1.e-7:raise ValueError((name,xyz))
        yy,xx=np.ogrid[lo[1]:hi[1]+1,lo[0]:hi[0]+1]
        a=((xx-x0)*ey-(yy-y0)*ex)/det
        b=((yy-y0)*dx-(xx-x0)*dy)/det
        iy,ix=np.nonzero((a>=-1e-6)&(b>=-1e-6)&(a+b<=1+1e-6))
        w=np.column_stack([a[iy,ix],b[iy,ix]])
        iy+=lo[1];ix+=lo[0]
        coords[iy,ix]=attr[0]+w@(attr[1:]-attr[0])
        tags[iy,ix]=names.setdefault(name,len(names)+1)
    data=np.zeros((size,size,3),'f')
    for name,key in names.items():
        ids=np.where(tags==key)
        col=paint.swatch(name,*coords[ids].T)
        data[ids]=np.clip(col,2,255)
    # Extend each island through the entire mip gutter.
    for k in range(13):
        ok=tags!=0
        for axis,offset in [(0,1),(0,-1),(1,1),(1,-1)]:
            ii=np.nonzero((tags==0)&np.roll(ok,offset,axis=axis))
            jj=list(ii);jj[axis]=(jj[axis]-offset)%size
            data[ii]=data[tuple(jj)]
            tags[ii]=1
    data[tags==0]=[68,51,62]
    return data.reshape(1024,samples,1024,samples,3).mean(axis=(1,3))
