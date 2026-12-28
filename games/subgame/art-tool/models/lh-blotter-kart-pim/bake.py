"""Rasterise the hand-laid charts and bake light and paint at their surface samples."""
import numpy as np
from math import *
from mathutils import Vector
import os,bpy
from time import perf_counter
def raster(uv):
    idx=np.full((1024,1024),-1,np.int32)
    bary=np.zeros((1024,1024,3),np.float32)
    doubles=0; area=0
    for k,c in enumerate(uv):
        (x,y)=np.ceil(c.min(0)-.5).astype(int)
        (X,Y)=np.ceil(c.max(0)-.5).astype(int)
        d=(c[1:]-c[0])
        area+=abs(np.linalg.det(d))*.5
        v0,v1=np.linalg.inv(d)
        a,b=np.mgrid[y:Y,x:X]+.5
        h=(b-c[0,0])[...,None]*v0+(a-c[0,1])[...,None]*v1
        h=np.concatenate([1-h.sum(2,keepdims=True),h],2)
        sel=np.min(h,2)>=-1e-7
        doubles+=np.sum((idx[y:Y,x:X]>=0)&(np.min(h,2)>1e-6))
        bary[y:Y,x:X][sel]=h[sel]
        idx[y:Y,x:X][sel]=k
    print('Overpaint',doubles,'Area',round(area/1024**2*100,3))
    assert doubles==0
    return idx,bary
def norm(vec):
    return vec/np.linalg.norm(vec,axis=-1,keepdims=True).clip(1.e-8)
def gather(idx,b,coords):
    return (coords[idx]*b[:,:,None]).sum(1)
def surround(inside,colors,steps=10):
    for _ in range(steps):
        empty=~inside
        for j,i in [(1,0),(-1,0),(0,1),(0,-1)]:
            sel=empty & np.roll(inside,(j,i),axis=(0,1))
            a,b=sel.nonzero()
            colors[a,b]=colors[(a-j)%1024,(b-i)%1024]
        added=empty & (np.roll(inside,1,0)|np.roll(inside,-1,0)|np.roll(inside,1,1)|np.roll(inside,-1,1))
        inside=inside|added
    return colors
def ambient(tree,idx,bary,scene,samples):
    # Fibonacci hemisphere with cosine weighting, traced against the actual mesh
    mask=idx>=0
    mask[1::2,:]=False;mask[:,1::2]=False
    ii=idx[mask];b=bary[mask]
    triangles=scene['tri'];pts=scene['pts'];normals=scene['normal']
    p=gather(ii,b,pts[triangles])
    n=norm(gather(ii,b,normals[triangles]))
    point=p+.002*n
    a=np.zeros((1024,1024),np.float32)
    shadow=np.zeros(len(ii))
    random=np.random.default_rng(561)
    t=norm(np.cross(n,random.normal(size=n.shape)))
    z=np.cross(n,t)
    tic=perf_counter()
    for k in range(samples):
        phi=k*2.3999632297
        h=sqrt((k+.5)/samples)
        ray=n*h+sqrt(1-h*h)*(t*cos(phi)+z*sin(phi))
        def cast(origin,dir):
            d=tree.ray_cast(origin,dir,.345)[3]
            return 0 if d is None else (1-d/.345)**1.55
        shadow+=np.fromiter((cast(o,d) for o,d in zip(point.tolist(),ray.tolist())),float,len(ii))
    a[mask]=shadow/samples
    def blur(x):
        for step in [2,1,1,1,1]:
            for ax in [0,1]:x=x*.5+(np.roll(x,step,ax)+np.roll(x,-step,ax))*.25
        return x
    ao=blur(a)/np.maximum(blur(mask*1.),.001)
    print('Occlusion',samples,'samples',round(perf_counter()-tic,1),'s')
    return ao
def bake(tree,args):
    import paint
    data=dict(np.load('tmp/cage.npz'))
    idx,bary=raster(data['uv'])
    if 'repeat' in args and os.path.exists('tmp/ao.npy'):ao=np.load('tmp/ao.npy')
    else:
        ao=ambient(tree,idx,bary,data,48 if 'final' in args or len(args)==0 else 12)
        np.save('tmp/ao.npy',ao)
    rgb=np.zeros((1024,1024,3),np.float32)+[54,32,47]
    tags=data['tags'][idx]
    for tag in sorted(set(data['tags'])):
        mask=(idx>=0)&(tags==tag)
        ii=idx[mask];b=bary[mask];tri=data['tri']
        p=gather(ii,b,data['pts'][tri])
        n=norm(gather(ii,b,data['normal'][tri]))
        uv=gather(ii,b,data['aux'])
        rgb[mask]=paint.shader(tag,p,n,uv,ao[mask])
    rgb=surround(idx>=0,rgb,18)
    rgb=np.clip(rgb,0,255)
    save_jpeg(rgb)
def save_jpeg(rgb):
    img=bpy.data.images.new('Enamel',1024,1024,float_buffer=True,alpha=False)
    rgba=np.ones((1024,1024,4),np.float32)
    rgba[:,:,:3]=rgb/255.
    img.pixels.foreach_set(rgba.ravel())
    scene=bpy.context.scene
    scene.view_settings.view_transform='Raw'
    scene.render.image_settings.file_format='JPEG'
    scene.render.image_settings.quality=99
    scene.render.image_settings.color_mode='RGB'
    img.save_render(os.path.abspath('tmp/pim.jpg'),scene=scene)
    bpy.data.images.remove(img)
def mat(obj):
    im=bpy.data.images.load(os.path.abspath('tmp/pim.jpg'),check_existing=False)
    m=bpy.data.materials.get('solid') or bpy.data.materials.new('solid')
    m.use_nodes=True
    tr=m.node_tree
    tr.nodes.clear()
    t=tr.nodes.new('ShaderNodeTexImage')
    t.image=im
    tr.nodes.active=t
    sh=tr.nodes.new('ShaderNodeEmission')
    tr.links.new(t.outputs[0],sh.inputs[0])
    tr.links.new(sh.outputs[0],tr.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    obj.data.materials.clear()
    obj.data.materials.append(m)
