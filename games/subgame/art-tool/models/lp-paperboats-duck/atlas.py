import bpy, math, numpy as np
from collections import defaultdict

def atlas(s,r):
    sc=bpy.context.scene
    # Peel the body from breast to tail and open the underwing loops.
    me=s.me
    edges=defaultdict(set)
    for f,reg in zip(me.polygons,s.reg):
        for e in f.edge_keys:edges[e].add(reg)
    for e in me.edges:
        a,b=e.key
        x,y,z=np.mean([s.p[a],s.p[b]],axis=0)
        if edges[e.key]=={"body"} and z<.08:
            e.use_seam=False
        if edges[e.key]=={'mouth'}:
            e.use_seam=False
    bpy.ops.object.select_all(action='DESELECT')
    s.ob.select_set(True)
    bpy.context.view_layer.objects.active=s.ob
    me.uv_layers.new()
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=.002,fill_holes=True)
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode='OBJECT')
    uv=me.uv_layers.active.data
    islands={}
    key={}
    for f in me.polygons:
        pts=set([tuple(uv[i].uv) for i in f.loop_indices])
        overlap=[i for i,a in islands.items() if not pts.isdisjoint(a[0])]
        inds={f.index}
        for i in overlap:
            p,ii=islands.pop(i)
            pts.update(p)
            inds.update(ii)
        islands[f.index]=(pts,inds)
    for pts,ii in islands.values():
        front=min(s.p[v][1] for i in ii for v in me.polygons[i].vertices)<-.8
        for i in ii:key[i]=front
    for f,reg in zip(me.polygons,s.reg):
        scale={'head':1.92 if key[f.index] else 1.12,'neck':1.1,'crest':1.15,'bill':1.78,'mouth':1.44,'inside':.83,'axilla':.88,'body':.94,'outer':1.16}.get(reg,1.)
        for l in f.loop_indices:
            uv[l].uv=uv[l].uv*scale
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True,margin_method='FRACTION',margin=.0052,shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')
    for loop in me.uv_layers.active.data:
        loop.uv[1]=loop.uv[1]*.946+.054
    uv=r.me.uv_layers.new().data
    for f in r.me.polygons:
        for i in f.loop_indices:
            a,t=r.attr[r.me.loops[i].vertex_index]
            if f.index>0 and a==0:a=32
            uv[i].uv=((7+a*1010/32)/1024,(42-t*36)/1024)

def tri_data(s):
    me=s.me
    uv=np.array([l.uv[:] for l in me.uv_layers.active.data])
    tris=me.loop_triangles
    ids=np.array([t.vertices[:] for t in tris])
    t_uv=uv[np.array([t.loops[:] for t in tris])]
    region=np.array([s.reg[t.polygon_index] for t in tris])
    normals=np.array([v.normal[:] for v in me.vertices])
    fields=np.column_stack([np.array(s.p),normals,np.array(s.attr)])
    return t_uv,fields[ids],region,ids

def diagnose(s):
    uv,f,reg,ids=tri_data(s)
    du=uv[:,1]-uv[:,0]
    dv=uv[:,2]-uv[:,0]
    signed=(du[:,0]*dv[:,1]-du[:,1]*dv[:,0])*.5
    print('UV fraction',abs(signed).sum(),'flips',sum(signed<0))
    print([(reg[i].item(),ids[i].tolist()) for i in np.where(signed<=0)[0][:22]])
    np.savez('tmp/uvtest',uv=uv,reg=reg,ids=ids)

def raster(s,r,ss=2):
    n=1024*ss
    rr=np.zeros((n,n),np.uint8)
    loc=np.zeros((n,n,8),np.float32)
    tags=['empty']
    for skin in [s,r]:
        uv,fields,regs,ids=tri_data(skin)
        for tri,field,reg in zip(uv*n-.5,fields,regs):
            if reg not in tags:tags.append(reg)
            if reg in ['bill','mouth']:
                field[:,6]=abs(field[:,6])
            i,j=np.ceil(tri.min(axis=0)).astype(int)
            u,v=np.floor(tri.max(axis=0)).astype(int)+1
            y,x=np.mgrid[j:v,i:u]
            a,b=tri[1]-tri[0],tri[2]-tri[0]
            dx=x-tri[0,0]
            dy=y-tri[0,1]
            det=a[0]*b[1]-b[0]*a[1]
            h=(dx*b[1]-dy*b[0])/det
            k=(dy*a[0]-dx*a[1])/det
            mask=(h>=-1e-7)&(k>=-1e-7)&(h+k<=1.0000001)
            uvp=y[mask],x[mask]
            rr[uvp]=tags.index(reg)
            loc[uvp]=field[0]+h[mask,None]*(field[1]-field[0])+k[mask,None]*(field[2]-field[0])
    return loc,rr,tags
def bake(s,r,fast=False):
    import paint
    ss=1 if fast else 2
    n=1024*ss
    loc,rr,tags=raster(s,r,ss)
    im=np.zeros((n,n,3),np.float32)
    for j,tag in enumerate(tags):
        if j==0:continue
        mask=rr==j
        data=loc[mask]
        im[mask]=paint.colour(data,tag)
    im=im.reshape(1024,ss,1024,ss,3).sum(axis=(1,3))
    count=(rr!=0).reshape(1024,ss,1024,ss).sum(axis=(1,3))
    im/=np.maximum(count[:,:,None],1)
    mask=count>0
    # Extend all the colours under texture filtering. First 2 px use
    # neighbour means, subsequent steps propagate nearest edge values.
    for k in range(14):
        new=np.zeros_like(im)
        w=np.zeros(mask.shape,np.int32)
        step=1 if k<10 else 2**(k-9)
        for dx,dy in ((0,step),(0,-step),(step,0),(-step,0)):
            w+=np.roll(mask,(dx,dy),axis=(0,1))
            new+=np.roll(im,(dx,dy),axis=(0,1))
        extend=(~mask)&(w>0)
        im[extend]=new[extend]/w[extend,None]
        mask|=extend
    im[~mask]=[255,199,71]
    import os
    path=os.path.abspath('tmp/pond.jpg')
    sc=bpy.context.scene
    sc.view_settings.view_transform='Standard'
    settings=sc.render.image_settings
    settings.file_format='JPEG'
    settings.color_mode='RGB'
    settings.quality=100
    image=bpy.data.images.new('Down',width=1024,height=1024,float_buffer=True)
    rgb=np.clip(im/255,0,1)
    rgba=np.ones((1024,1024,4),np.float32)
    rgba[:,:,:3]=np.where(rgb<.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
    image.pixels.foreach_set(rgba.ravel())
    image.save_render(path,scene=sc)
    image=bpy.data.images.load(path)
    for skin,name in [(s,'wax'),(r,'lit_shine')]:
        mat=bpy.data.materials[name]
        mat.use_nodes=True
        nt=mat.node_tree
        nt.nodes.clear()
        img=nt.nodes.new('ShaderNodeTexImage')
        img.image=image
        bs=nt.nodes.new('ShaderNodeBsdfPrincipled')
        bs.inputs['Roughness'].default_value=.75
        out=nt.nodes.new('ShaderNodeOutputMaterial')
        nt.links.new(img.outputs['Color'],bs.inputs['Base Color'])
        nt.links.new(bs.outputs[0],out.inputs[0])
        nt.nodes.active=img
        skin.me.materials.append(mat)
    settings.file_format='PNG'
    settings.color_mode='RGBA'
