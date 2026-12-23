"""Diffuse paint bake in UV space. Use the sculpt's ray tree to measure ambient occlusion."""
import bpy,bmesh,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import sin,cos,sqrt,pi

def surface_bake(o,high,samples=56):
    b=bmesh.new();b.from_mesh(high)
    tree=BVHTree.FromBMesh(b)
    dirs=[]
    for k in range(samples):
        a=2*pi*.61803399*k;z=(k+.5)*2/samples-1;r=sqrt(1-z*z)
        dirs.append(Vector((cos(a)*r,sin(a)*r,z)))
    data=o.data
    values=[]
    for v in data.vertices:
        normal=v.normal
        near,n,idx,d=tree.find_nearest(v.co)
        if normal.dot(n)<.33 or d>.01:n=normal
        else:n=normal.lerp(n,.28).normalized()
        p=near+n*.003
        occ=norm=0
        for vec in dirs:
            cosine=vec.dot(n)
            if cosine<=.025:continue
            pos,nn,tri,dist=tree.ray_cast(p,vec,.32)
            if pos:occ+=cosine*(1-dist/.32)**2
            norm+=cosine
        values.append((*v.co,*n,occ/max(norm,.01)))
    b.free()
    val=np.array(values)
    # Rasterize the loop attributes, preserving the separate sides of seams.
    ids=np.array([l.vertex_index for l in data.loops]).reshape(-1,3)
    uv=(np.array([l.uv[:] for l in data.uv_layers.active.data])*[1024,-1024]+[0,1024]).reshape(-1,3,2)
    bounds=np.maximum(0,np.floor(uv.min(1)).astype(int))
    wh=np.minimum(1024,np.ceil(uv.max(1)).astype(int))-bounds
    size=wh[:,0]*wh[:,1]
    attr=np.zeros((1024,1024,8),dtype=np.float32)
    for start in range(0,len(ids),400):
        sub=slice(start,start+400)
        ind=np.repeat(np.arange(len(ids))[sub],size[sub])
        loc=np.arange(len(ind))-np.repeat(size[sub].cumsum()-size[sub],size[sub])
        x=loc%wh[ind,0]+bounds[ind,0];y=loc//wh[ind,0]+bounds[ind,1]
        d1=uv[:,1]-uv[:,0];d2=uv[:,2]-uv[:,0]
        dx=x+.5-uv[ind,0,0];dy=y+.5-uv[ind,0,1]
        det=(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0])[ind]+1e-18
        u=(dx*d2[ind,1]-dy*d2[ind,0])/det
        v=(dy*d1[ind,0]-dx*d1[ind,1])/det
        ok=(u>=0)&(v>=0)&(u+v<=1)
        ix=ids[ind[ok]];u=u[ok,None];v=v[ok,None]
        attr[y[ok],x[ok],:7]=val[ix[:,0]]*(1-u-v)+u*val[ix[:,1]]+v*val[ix[:,2]]
        attr[y[ok],x[ok],7]=1
    print('Atlas area:',round(attr[:,:,7].mean()*100,1),'%')
    return attr

def expand(paint,mask,radius):
    for i in range(radius):
        total=np.zeros_like(paint);div=np.zeros_like(mask,dtype='f')
        for ax,step in ((0,1),(0,-1),(1,1),(1,-1)):
            used=np.roll(mask,step,ax)&~mask
            div[used]+=1
            total[used]+=np.roll(paint,step,ax)[used]
        put=div>0
        paint[put]=total[put]/div[put,None]
        mask[put]=True
    return paint

def material(o,p):
    h,w=p.shape[:2]
    im=bpy.data.images.new('Courier | Gouache',width=w,height=h,alpha=False)
    im.colorspace_settings.name='sRGB'
    arr=np.ones((h,w,4),dtype='f')
    arr[:,:,:3]=np.clip(p[::-1]/255,0,1)
    im.pixels.foreach_set(arr.ravel())
    im.filepath_raw=os.path.abspath('tmp/atlas.png');im.file_format='PNG';im.save()
    bpy.data.images.remove(im)
    im=bpy.data.images.load(os.path.abspath('tmp/atlas.png'),check_existing=False)
    im.pack()
    mat=bpy.data.materials.new('Vermilion')
    mat.use_nodes=True
    mat.use_backface_culling=False
    bs=mat.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=.85
    tex=mat.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image=im
    mat.node_tree.links.new(tex.outputs[0],bs.inputs['Base Color'])
    mat.node_tree.nodes.active=tex
    o.data.materials.append(mat)
    return mat
import os
