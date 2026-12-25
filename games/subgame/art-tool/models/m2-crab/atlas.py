import os, numpy as np,bpy
from math import pi, sin,cos,sqrt
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import bake
def pack(charts):
    def attempt(scale,order):
        free=[(0,0,1024,1024)]
        result={}
        for name,(a,b) in sorted(charts.items(),key=lambda kv:order(*kv[1]), reverse=True):
            a,b=round(a*scale)+10,round(b*scale)+10
            choices=[]
            for x,y,X,Y in free:
                for w,h,rot in [(a,b,0),(b,a,1)]:
                    r=X-x-w;s=Y-y-h
                    if r>=0 and s>=0:choices.append((min(r,s),max(r,s),y,x,w,h,rot))
            if not choices:return
            _,_,y,x,w,h,rot=min(choices)
            result[name]=(x+5,y+5,w-10,h-10,rot)
            remain=[]
            for x0,y0,x1,y1 in free:
                if x0>=x+w or x1<=x or y0>=y+h or y1<=y:remain.append((x0,y0,x1,y1));continue
                if x0<x:remain.append((x0,y0,x,y1))
                if x1>x+w:remain.append((x+w,y0,x1,y1))
                if y0<y:remain.append((x0,y0,x1,y))
                if y1>y+h:remain.append((x0,y+h,x1,y1))
            free=[a for a in set(remain) if not any(b!=a and b[0]<=a[0] and b[1]<=a[1] and b[2]>=a[2] and b[3]>=a[3] for b in remain)]
        return result
    for scale in np.arange(1.02,.78,-.01):
        for order in [lambda a,b:max(a,b),lambda a,b:a*b,lambda a,b:a+b,lambda a,b:a**2+b**2]:
            result=attempt(scale,order)
            if result:
                print('scale',scale);return result
    assert False

def layout(m,boxes):
    me=m.o.data
    tags=np.array([t.value for t in me.attributes['cloth'].data])
    tex=me.uv_layers.active.data
    orig=np.array([l.uv[:] for l in tex]).reshape((-1,3,2))
    uv=orig.copy()
    for i,name in enumerate(m.names):
        x,y,w,h,rot=boxes[name]
        a=orig[tags==i]
        if rot:a=np.stack([a[...,1],1-a[...,0]],axis=2)
        uv[tags==i]=a*[w,h]+[x,y]
    tex.foreach_set('uv',np.ascontiguousarray(uv/1024,dtype='f').ravel())
    me.update()
    m.uvs=uv;m.local=orig
    m.tri=np.array([p.vertices[:] for p in me.polygons])
    m.tags=tags
    print('UV',uv.min(),uv.max(), 'eyes',sum(p.material_index==1 for p in me.polygons))
    assert uv.min()>=4 and uv.max()<=1020

def raster(uv,side):
    lo=np.floor(uv.min(1)).astype(int)
    dims=np.ceil(uv.max(1)).astype(int)-lo
    size=np.prod(dims,axis=1)
    ids=np.repeat(np.arange(len(uv)),size)
    k=np.arange(len(ids))-np.repeat(size.cumsum()-size,size)
    x=lo[ids,0]+k%dims[ids,0];y=lo[ids,1]+k//dims[ids,0]
    dx=x+.5-uv[ids,0,0];dy=y+.5-uv[ids,0,1]
    a=uv[:,1]-uv[:,0];b=uv[:,2]-uv[:,0]
    det=a[:,0]*b[:,1]-b[:,0]*a[:,1]
    assert min(abs(det))>1e-6
    u=(dx*b[ids,1]-dy*b[ids,0])/det[ids]
    v=(dy*a[ids,0]-dx*a[ids,1])/det[ids]
    ok=(u>=0)&(v>=0)&(u+v<=1)
    return y[ok],x[ok],ids[ok],np.stack([1-u-v,u,v],axis=1)[ok]
def ambient(m,tres):
    me=m.o.data
    ns=np.array([v.normal[:] for v in me.vertices])
    co=np.array(m.p)
    # Bent light and soft occlusion, omitting removable slate from the bud's bake
    dirs=[]
    for j in range(124):
        a=2*pi*.61803399*j;z=(j+.5)*2/124-1;r=sqrt(1-z*z)
        dirs.append(Vector((r*cos(a),r*sin(a),z)))
    ao=[]
    for p,n in zip(m.p,ns):
        s=0;occ=0
        o=p+Vector(n)*.006
        for d in dirs:
            f=d.dot(n)
            if f<=0:continue
            s+=f
            for tree in tres:
                q,g,i,h=tree.ray_cast(o,d,.355)
                if q is not None:
                    occ+=f*(1-h/.355)**1.6
                    break
        ao.append(occ/s)
    return np.column_stack([co,ns,ao])
def bake_model(models,shade,ss,quality):
    side=ss*1024
    p=np.zeros((side,side,3),'f')
    mask=np.zeros((side,side),bool)
    trees=[]
    for m in models:
        trees.insert(0,BVHTree.FromPolygons(m.p,m.tri,all_triangles=True))
        attr=ambient(m,trees)
        for t,name in enumerate(m.names):
            group=m.tags==t
            uv=m.uvs[group]*ss
            y,x,i,w=raster(uv,side)
            a=attr[m.tri[group][i]]
            d=np.einsum('ij,ijk->ik',w,a)
            st=np.einsum('ij,ijk->ik',w,m.local[group][i])
            f=np.array([v.normal[:] for v in m.o.data.polygons])[group][i]
            assert not mask[y,x].any(),name
            c=shade(name,st,d,f)
            # Carry the actual twisted vine over the root of each growth.
            if name in m.sprouts:
                parent,lip=m.sprouts[name]
                q=st[:,0]*4
                j=np.floor(q).astype(int)
                edge=lip[j%4]+(q-j)[:,None]*(lip[(j+1)%4]-lip[j%4])
                hint=edge+(lip.mean(0)-edge)*np.minimum(.85,st[:,1:]*1.75)
                stem=shade(parent,hint,d,f)
                t=np.clip((st[:,1:]-.103)/.25,0,1)
                c=stem+(c-stem)*t*t*(3-2*t)
            p[y,x]=c
            mask[y,x]=True
    print('UV coverage',round(mask.mean()*100,1))
    p=p.reshape(1024,ss,1024,ss,3).sum((1,3))
    m=mask.reshape(1024,ss,1024,ss).sum((1,3))
    p/=np.maximum(1,m[:,:,None])
    mask=m>0
    p=bake.expand(p,mask,12)
    p[~mask]=[76,46,69]
    sc=bpy.context.scene;sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=quality
    sc.render.image_settings.color_mode='RGB'
    im=bpy.data.images.new('Moor',1024,1024,alpha=False,float_buffer=True)
    arr=np.ones((1024,1024,4),'f')
    rgb=np.clip(p/255,0,1)
    arr[:,:,:3]=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
    im.pixels.foreach_set(arr.ravel())
    path=os.path.abspath('tmp/slate.jpg')
    im.save_render(path,scene=sc)
    bpy.data.images.remove(im)
    im=bpy.data.images.load(path,check_existing=False)
    print('JPEG',os.stat(path).st_size)
    for i,name in enumerate(['body','eyes_shine']):
        mat=bpy.data.materials.new(name)
        mat.use_nodes=True
        tr=mat.node_tree
        tex=tr.nodes.new('ShaderNodeTexImage');tex.image=im
        tr.links.new(tex.outputs[0],tr.nodes.get('Principled BSDF').inputs['Base Color'])
        tr.nodes.active=tex
        for obj in models[:1 if i else 2]:obj.o.data.materials.append(mat)
    return im
