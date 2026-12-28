import numpy as np, bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import paint
import form
# Bake short-range contact light and a very soft sky gradient on top of the brushwork.
def bake(mesh):
    rgb=paint.atlas().astype(np.float32)
    pts=np.array([v.co[:] for v in mesh.vertices])
    n=np.array([v.normal[:] for v in mesh.vertices])
    tree=BVHTree.FromPolygons(pts,[tuple(t.vertices) for t in mesh.loop_triangles],all_triangles=True)
    t=np.arange(192)*2.3999632
    z=np.linspace(-1,1,len(t))
    rays=np.stack([np.cos(t)*np.sqrt(1-z*z),np.sin(t)*np.sqrt(1-z*z),z],axis=1)
    lit=[]
    for p,nn in zip(pts,n):
        oc=0
        origin=Vector(p+nn*.002)
        angles=rays@nn
        for r,a in zip(rays[angles>0],angles[angles>0]):
            dist=tree.ray_cast(origin,Vector(r),.118)[3]
            if dist is not None:oc+=a*(1-dist/.119)**1.5
        lit.append(oc*4/len(t))
    sky=np.array(lit)
    dot=(n@[-.27,-.31,.92])
    lighting=np.clip(dot,-.9,.94)*.12+.02-np.minimum(.8,sky)*.51
    pixels=np.zeros((1024,1024),np.float32)
    valid=np.zeros_like(pixels,bool)
    uv=mesh.uv_layers.active
    for tri in mesh.loop_triangles:
        idx=np.array(tri.vertices)
        coords=np.array([uv.data[i].uv[:] for i in tri.loops])
        coords[:,1]=1-coords[:,1]
        coords*=1024.
        left,top=np.floor(coords.min(0)).astype(int)
        right,bot=np.ceil(coords.max(0)).astype(int)
        yy,xx=np.mgrid[top:bot,left:right]
        a,b,c=coords
        uvw=np.stack([xx+.5-a[0],yy+.5-a[1]],axis=-1)@np.linalg.inv(np.array([b-a,c-a]))
        uu,vv=uvw[:,:,0],uvw[:,:,1]
        inside=(uu>=-.0001)&(vv>=-.0001)&(uu+vv<1.0001)
        key=form.K[tri.polygon_index].rstrip('L')
        fac=dict(face=.25,under=.45,frame=.51,trim=.43,hat=.45,bob=.78,coat=.88,leg=.92,hand=1.22,thumb=1.22,ear=.95).get(key,1.)
        l=lighting[idx]*fac
        if key in ('sleeve','coat','leg','hat','hand','thumb'):l+=.028
        pixels[yy[inside],xx[inside]]=(l[0]+uu*(l[1]-l[0])+vv*(l[2]-l[0]))[inside]
        valid[yy[inside],xx[inside]]=True
    for k in range(5):
        full=valid.copy()
        for d in [1,-1]:
            for axis in [0,1]:
                take=(~full)&np.roll(valid,d,axis)
                pixels[take]=np.roll(pixels,d,axis)[take]
                full[take]=True
        valid=full
    gain=pixels[:,:,None]
    rgb=rgb+gain*(rgb*.76+np.array([25,32,36]))
    return rgb.clip(0,255)/255
def save(arr,path,fmt):
    h,w=arr.shape[:2]
    im=bpy.data.images.new('Paper',width=w,height=h,alpha=False)
    im.colorspace_settings.name='sRGB'
    data=np.ones((h,w,4),np.float32)
    data[:,:,:3]=arr[::-1]
    im.pixels.foreach_set(data.ravel())
    im.file_format=fmt
    im.filepath_raw=path
    im.save(quality=100)
    bpy.data.images.remove(im)
