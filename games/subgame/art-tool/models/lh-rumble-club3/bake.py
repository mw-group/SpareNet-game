import numpy as np
import os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import bpy,form as g
import paint
def occ(mesh):
    tris=[t.vertices[:] for t in mesh.loop_triangles]
    tree=BVHTree.FromPolygons([v.co for v in mesh.vertices],tris,all_triangles=True)
    # low discrepancy hemisphere, short reach for the light caught by the cuffs, fingers and eyelids
    j=np.arange(196)+.5
    z=2*j/len(j)-1
    r=np.sqrt(1-z*z)
    directions=[Vector(t) for t in np.stack((np.cos(j*2.39996)*r,np.sin(j*2.39996)*r,z),1)]
    ambient=[]
    for v in mesh.vertices:
        N=v.normal; o=v.co+N*.001
        light=0
        for d in directions:
            e=N.dot(d)
            if e>.01:
                length=tree.ray_cast(o,d,.22)[3]
                if length is not None:
                    light+=e*(1-length/.22)**2
        ambient.append(light*4/len(j))
    return np.array(ambient)
def bake(mesh,n=2):
    h=1024*n
    ao=occ(mesh)
    points=np.array(g.P)
    ns=np.array([v.normal[:] for v in mesh.vertices])
    tri={};hit=np.zeros((h,h),np.uint8)
    for t in mesh.loop_triangles:
        j=t.polygon_index
        ids=list(t.vertices)
        ind=[g.F[j].index(k) for k in ids]
        uv=np.array([g.UV[j][c] for c in ind])*n
        ss=np.array([g.Data[j][c] for c in ind])
        a,b,c=uv
        x0,y0=np.floor(uv.min(0)).astype(int)
        x1,y1=np.ceil(uv.max(0)).astype(int)
        yy,xx=np.mgrid[y0:y1,x0:x1]
        x=xx+.50014-a[0];y=yy+.50006-a[1]
        u,v=b-a;p,q=c-a
        det=u*q-v*p
        assert abs(det)>.00001,(j,uv)
        f=(x*q-y*p)/det;g1=(u*y-v*x)/det
        m=(f>=0)&(g1>=0)&(f+g1<=1)
        if not m.any():continue
        w=np.column_stack((1-f[m]-g1[m],f[m],g1[m]))
        out=w@np.column_stack((points[ids],ns[ids],ao[ids],ss))
        tri.setdefault(g.Regions[j],[]).append((yy[m],xx[m],out))
        hit[yy[m],xx[m]]+=1
    print('UV coverage',np.mean(hit>0),'double',np.sum(hit>1))
    assert hit.max()==1
    image=np.zeros((h,h,3),np.float32)
    for name,parts in tri.items():
        yy,xx,data=[np.concatenate(q) for q in zip(*parts)]
        for off in range(0,len(yy),70000):
            idx=slice(off,off+70000)
            image[yy[idx],xx[idx]]=paint.shade(name,data[idx].astype('f').T)
    # fine pigment on the baked surface
    active=(hit>0)
    for j in range(n*7):
        for a,b in [(1,0),(0,1),(-1,0),(0,-1)]:
            nb=np.roll(active,(a,b),axis=(0,1))&~active
            y,x=np.where(nb)
            image[y,x]=image[(y-a)%h,(x-b)%h]
            active[nb]=True
    image=image.reshape(1024,n,1024,n,3).mean((1,3))
    image+=np.random.default_rng(77).normal(0,2.35,(1024,1024,1))
    raw=np.ones((1024,1024,4),'f')
    raw[:,:,:3]=np.clip(image[::-1]/255,0,1)
    im=bpy.data.images.new('Hand painted',1024,1024,alpha=False,float_buffer=False)
    im.pixels.foreach_set(raw.ravel())
    im.update()
    im.filepath_raw=os.path.abspath('tmp/league.jpg')
    im.file_format='JPEG'
    im.save(quality=100)
    return bpy.data.images.load(im.filepath_raw)
