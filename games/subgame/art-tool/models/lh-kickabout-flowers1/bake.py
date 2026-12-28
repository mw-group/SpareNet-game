import os,math,bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np
import sculpt as g
N=1024
def read(path):
    im=bpy.data.images.load(os.path.abspath(path))
    im.colorspace_settings.name='Non-Color'
    px=np.empty(im.size[0]*im.size[1]*4,'f')
    im.pixels.foreach_get(px)
    out=px.reshape(im.size[1],im.size[0],4)[::-1,:,:3].copy()*255
    bpy.data.images.remove(im)
    return out
def write(path,data,jpg=False):
    h,w=data.shape[:2]
    im=bpy.data.images.new('bake',w,h,alpha=False)
    im.colorspace_settings.name='Non-Color'
    pix=np.ones((h,w,4),'f')
    pix[:,:,:3]=np.clip(data[::-1]/255,0,1)
    im.pixels.foreach_set(pix.ravel());im.update()
    im.filepath_raw=os.path.abspath(path)
    im.file_format='JPEG' if jpg else 'PNG'
    if jpg:
        sc=bpy.context.scene
        sc.view_settings.view_transform='Raw'
        sc.render.image_settings.file_format='JPEG'
        sc.render.image_settings.quality=98
        sc.render.image_settings.color_mode='RGB'
        im.save_render(im.filepath_raw,scene=sc)
    else:im.save()
    bpy.data.images.remove(im)

def raster(me):
    uv=np.array([p.uv[:] for p in me.uv_layers.active.data])
    uv[:,1]=1-uv[:,1]
    uv=uv*N-.5
    pts=np.array([v.co[:] for v in me.vertices])
    nor=np.array([v.normal[:] for v in me.vertices])
    inds=np.array([t.vertices[:] for t in me.loop_triangles])
    loops=np.array([t.loops[:] for t in me.loop_triangles])
    pid=np.array([t.polygon_index for t in me.loop_triangles])
    mats,mid=np.unique(g.M,return_inverse=True)
    U=uv[loops]
    coords=[]; tids=[]; ws=[]
    for i,(a,b,c) in enumerate(U):
        x0,y0=np.ceil(U[i].min(axis=0)).astype(int)
        x1,y1=np.floor(U[i].max(axis=0)).astype(int)+1
        if x1<=x0 or y1<=y0: continue
        y,x=np.mgrid[y0:y1,x0:x1].reshape(2,-1)
        q=b-a; h=c-a; X=x-a[0];Y=y-a[1];det=q[0]*h[1]-q[1]*h[0]
        if abs(det)<1e-8:continue
        b1=(X*h[1]-Y*h[0])/det
        c1=(Y*q[0]-X*q[1])/det
        a1=1-b1-c1
        ok=(a1>=0)&(b1>=0)&(c1>=0)
        coords.append(y[ok]*N+x[ok]); tids.append(np.full(ok.sum(),i))
        ws.append(np.stack([a1[ok],b1[ok],c1[ok]],axis=1))
    coords=np.concatenate(coords);tids=np.concatenate(tids);ws=np.concatenate(ws)
    print('overlap pixels',len(coords)-len(set(coords)))
    def interp(attr):return np.einsum('ijk,ij->ik',attr[inds[tids]],ws)
    pos=interp(pts)*[1000,-1000,1000]
    norm=interp(nor)*[1,-1,1]
    norm/=np.maximum(np.linalg.norm(norm,axis=1,keepdims=True),.001)
    t=interp(g.T)
    ao=ambient(pts,nor,inds,tids,ws)
    return coords,tids,mid[pid[tids]],mats,pos,norm,t,ao
def ambient(pts,nor,inds,tids,ws):
    # Sample cosine-weighted, short-range visibility on a barycentric lattice.
    tree=BVHTree.FromPolygons(pts.tolist(),inds.tolist(),all_triangles=True)
    n=4
    dirs=[Vector((math.cos(i*2.4)*math.sqrt(1-z*z),math.sin(i*2.4)*math.sqrt(1-z*z),z)) for i,z in enumerate(np.linspace(-.99,.99,76))]
    lookup=np.zeros((len(inds),n+2,n+2),float)
    cache={}
    for i,tri in enumerate(inds):
        for a in range(n+1):
            for b in range(n+1-a):
                w=[a,b,n-a-b]
                key=tuple(sorted((j,k) for j,k in zip(tri,w) if k))
                if key not in cache:
                    normal=Vector((w@nor[tri])/n).normalized()
                    p=Vector(w@pts[tri]/n)+normal*.0012
                    hits=tot=0
                    for d in dirs:
                        val=d.dot(normal)
                        if val<.07:continue
                        val*=1+.42*d.z
                        tot+=val
                        _,_,_,dist=tree.ray_cast(p,d,.19)
                        if dist!=None:hits+=val*(1-dist/.19)**1.55
                    cache[key]=hits/(tot+.00001)
                lookup[i,a,b]=cache[key]
    f=ws[:,:2]*n
    a,b=np.floor(f).astype(int).T
    u=f[:,0]-a;v=f[:,1]-b
    return (lookup[tids,a,b]*np.maximum(0,1-u-v)+lookup[tids,a+1,b]*np.minimum(u,1-v)+
            lookup[tids,a,b+1]*np.minimum(v,1-u)+lookup[tids,a+1,b+1]*np.maximum(0,u+v-1))
def paint(me):
    import paint as shader
    coords,tids,mid,mats,pos,norm,t,ao=raster(me)
    shader.art=read('concept.png')
    col=np.zeros((N*N,3),'f')
    for i,m in enumerate(mats):
        idx=np.where(mid==i)[0]
        col[coords[idx]]=shader.pigment(m,pos[idx],norm[idx],t[idx],ao[idx])
    ok=np.zeros(N*N,bool);ok[coords]=True;ok=ok.reshape(N,N)
    col=col.reshape(N,N,3)
    # Breadth-first dilation, keeping our island borders in the gutter at lower mips.
    for count in range(17):
        tot=np.zeros_like(col);w=np.zeros((N,N))
        for dy,dx in [(0,1),(0,-1),(1,0),(-1,0),(1,1),(-1,-1),(1,-1),(-1,1)]:
            roll=np.roll(ok,(dy,dx),(0,1))
            w+=roll
            tot+=np.roll(col,(dy,dx),(0,1))
        valid=(w>0)&(~ok)
        col[valid]=tot[valid]/w[valid,None]
        ok|=valid
    col[~ok]=(113,46,75)
    write('tmp/petal.jpg',col,True)
