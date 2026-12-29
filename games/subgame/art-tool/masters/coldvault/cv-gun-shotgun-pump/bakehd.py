# UV-space transfer. Because the master and both game meshes share surface parameters,
# this also works in narrow cavities where normal-ray projection would hit another part.
from mathutils.bvhtree import BVHTree
import time
def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1.e-8)
def batch(props,key,n,dtype=np.float32):
    t=np.empty(len(props)*n,dtype)
    props.foreach_get(key,t)
    return t.reshape(-1,n)
def cast_ao(high):
    xyz=[];tri=[]
    for p in high:
        if p.bone==41:continue
        tri.extend((batch(p.me.polygons,'vertices',3,'i')+len(xyz)).tolist())
        xyz.extend(p.v)
    tree=BVHTree.FromPolygons(xyz,tri,all_triangles=True)
    count=32
    dirs=[V((sqrt((i+.5)/count)*cos(i*2.4),sqrt((i+.5)/count)*sin(i*2.4),sqrt(1-(i+.5)/count))) for i in range(count)]
    for p in high:
        me=p.me
        n=batch(me.vertices,'normal',3)
        a,b=batch(me.edges,'vertices',2,'i').T
        pos=np.array(p.v)
        # Normal curvature at each master vertex. Weight short transverse edges most strongly.
        dx=pos[a]-pos[b]
        k=np.sum(dx*(n[a]-n[b]),axis=1)/(.35+np.sum(dx*dx,axis=1))
        def agg(x):
            return np.bincount(a,x,minlength=len(pos))+np.bincount(b,x,minlength=len(pos))
        cv=agg(np.tanh(k*2.2))/np.maximum(agg(np.ones(len(k))),1)
        occ=[]
        for source,normal in zip(pos,n):
            vec=V(normal);q=V((0,0,1)).rotation_difference(vec)
            pt=V(source)+vec*.08
            total=0.
            if p.bone!=41:
                for dr in dirs:
                    hit=tree.ray_cast(pt,q@dr,45)[3]
                    if hit is not None:total+=(1-hit/45)/(1+hit/14)
            occ.append(total/count)
        p.occ=np.stack([occ,cv],axis=-1).astype('f')
def fragments(uvs):
    # Rasterize chart triangles at full texel centers, in bounded packets.
    lo=np.ceil(uvs.min(1)-.5).astype('i');hi=np.floor(uvs.max(1)-.5).astype('i')
    dx,dy=np.maximum(hi-lo+1,0).T
    steps=(dx*dy).cumsum()
    ax,ay=uvs[:,0].T
    bx,by=(uvs[:,1]-uvs[:,0]).T;cx,cy=(uvs[:,2]-uvs[:,0]).T
    det=bx*cy-cx*by
    assert np.min(abs(det))>1.e-7,det.min()
    for start in range(0,steps[-1],262144):
        offset=np.arange(start,min(start+262144,steps[-1]))
        i=steps.searchsorted(offset,side='right')
        j=offset-steps[i]+dx[i]*dy[i]
        x=lo[i,0]+j%dx[i];y=lo[i,1]+j//dx[i]
        u=x+.5-ax[i];v=y+.5-ay[i]
        s=(u*cy[i]-v*cx[i])/det[i];t=(v*bx[i]-u*by[i])/det[i]
        good=(s>=-1.e-5)&(t>=-1.e-5)&(s+t<=1.00001)
        yield (y[good],x[good]),i[good],np.array([1-s[good]-t[good],s[good],t[good]],dtype='f').T
def transfer():
    t0=time.time()
    cast_ao(high)
    print('Baked master visibility and curvature',round(time.time()-t0,1),flush=True)
    # signed tangent corrections, occlusion and curvature
    target=np.zeros((4096,4096,5),dtype='f')
    for src,dest in zip(high,vm):
        for p in [src,dest]:
            me=p.me
            if p==dest:me.calc_tangents()
            n=batch(me.corner_normals,'vector',3)
            uv=batch(me.uv_layers.active.data,'uv',2)
            uv[:,1]=1-uv[:,1]
            if p==src:
                result=np.column_stack([n,p.occ[batch(me.loops,'vertex_index',1,'i').ravel()]])
            else:
                tan=batch(me.loops,'tangent',3)
                result=np.column_stack([n,tan,batch(me.loops,'bitangent_sign',1)])
            tri=result.reshape(-1,3,result.shape[-1])
            for idx,ids,wt in fragments(uv.reshape(-1,3,2).astype('d')*4096):
                row=np.einsum('ijk,ij->ik',tri[ids],wt)
                if p==src:target[idx]=row
                else:
                    f=target[idx];h=unit(f[:,:3]);v=unit(row[:,:3]);u=unit(row[:,3:6])
                    bit=np.cross(v,u)*row[:,6:]
                    # Limit projection at the boundary of a disocclusion.
                    weight=np.clip((np.sum(v*h,axis=-1)-.6)*3.4,0,1)
                    f[:,0]=weight*np.sum(u*h,axis=-1)
                    f[:,1]=weight*np.sum(bit*h,axis=-1)
                    f[:,2]=2
                    target[idx]=f
            if p==dest:me.free_tangents()
        print(src.name,round(time.time()-t0,1),flush=True)
    mask=target[:,:,2]==2
    target[~mask]=0
    print('Occupied',mask.mean())
    # Dilation stays inside reserved gutters.
    for i in range(9):
        step=mask.copy()
        for y,x in ((0,1),(1,0),(-1,0),(0,-1)):
            iy,ix=np.where(np.roll(mask,(y,x),(0,1)) & ~step)
            target[iy,ix]=target[iy-y,ix-x]
            step[iy,ix]=True
        mask=step
    np.save('tmp/master.npy',target[:,:,[0,1,3,4]].astype('f2'))
    print('Finished master transfer',round(time.time()-t0,1),flush=True)
