import bpy,os,math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import Counter
import sculpt as s
from bake import expand

def diagnostics(obj):
    mesh=obj.data
    ps=[tuple(p.vertices) for p in mesh.polygons]
    tree=BVHTree.FromPolygons(s.verts,ps,all_triangles=True)
    pairs=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(ps[i])&set(ps[j])]
    print('contacts',Counter((s.ids[i],s.ids[j]) for i,j in pairs))
    for i,j in pairs:print(s.ids[i],ps[i],s.ids[j],ps[j])
    print('first pts',[(s.ids[i],s.ids[j], np.round(mesh.polygons[i].center,3).tolist()) for i,j in pairs[:10]])
    close=[]
    for v in mesh.vertices:
        for p,n,i,d in tree.find_nearest_range(v.co,.0061):
            if v.index in ps[i]:continue
            if n.dot(v.normal)>.6:close.append((round(d,4),s.ids[i],v.index,ps[i]))
    print('6mm',len(close),close[:15])
    assert not close and not pairs
    print('tiny',[(s.ids[p.index],list(p.vertices)) for p in mesh.polygons if p.area<.00004][:20])
    print('area',sum(w*h for w,h in s.charts.values()))
    print('bounds',np.min(s.verts,axis=0),np.max(s.verts,axis=0))

def layout(obj):
    def pack(scale,rule):
        fit=[(0,0,1024,1024)];res={}
        for tag,(w,h) in sorted(s.charts.items(),key=lambda it:-((max(it[1])**(1-rule))*(it[1][0]*it[1][1])**rule)):
            q=math.ceil(w*scale)+10;r=math.ceil(h*scale)+10
            best=min(((min(W-u,H-v),max(W-u,H-v),x,y,u,v,o) for x,y,W,H in fit for u,v,o in [(q,r,0),(r,q,1)] if W>=u and H>=v),default=None)
            if not best:return None
            _,_,X,Y,U,V,o=best
            res[tag]=(X+5,Y+5,U-10,V-10,o)
            rects=[]
            for x,y,W,H in fit:
                if x>=X+U or y>=Y+V or x+W<=X or y+H<=Y:rects.append((x,y,W,H));continue
                if x<X:rects.append((x,y,X-x,H))
                if x+W>X+U:rects.append((X+U,y,x+W-X-U,H))
                if y<Y:rects.append((x,y,W,Y-y))
                if y+H>Y+V:rects.append((x,Y+V,W,y+H-Y-V))
            fit=[a for a in set(rects) if not any(a!=b and a[0]>=b[0] and a[1]>=b[1] and a[0]+a[2]<=b[0]+b[2] and a[1]+a[3]<=b[1]+b[3] for b in rects)]
        return res
    ratio=1.15
    while ratio>.45:
        for r in (0,1,.5,.28,.71):
            lookup=pack(ratio,r)
            if lookup:break
        if lookup:break
        ratio-=.005
    separation=min(math.hypot(max(x-X-W,X-x-w,0),max(y-Y-H,Y-y-h,0))
                   for a,(x,y,w,h,_) in lookup.items() for b,(X,Y,W,H,_) in lookup.items() if a!=b)
    print('atlas scale',round(ratio,3),'minimum gap',separation)
    assert separation>=8
    uvs=np.array(s.uv,dtype=float)
    for tag,(x,y,w,h,o) in lookup.items():
        idx=np.array(s.ids)==tag
        uv=uvs[idx]
        uv=(uv-uv.min(axis=(0,1)))/np.ptp(uv,axis=(0,1))
        if o:uv=uv[:,:,::-1]
        uvs[idx]=uv*[w,h]+[x,y]
    layer=obj.data.uv_layers.new(name='Brush')
    arr=[uvs[p.index][s.faces[p.index].index(i)] for p in obj.data.polygons for i in p.vertices]
    layer.data.foreach_set('uv',np.array(arr,dtype='f').ravel()/1024)
    obj.data.update()
    return uvs

def sample_mesh(obj,uvs,quality):
    mesh=obj.data
    ps=[tuple(p.vertices) for p in mesh.polygons]
    tree=BVHTree.FromPolygons(s.verts,ps,all_triangles=True)
    attr=np.array([(*v.co,*v.normal) for v in mesh.vertices])
    # AO sampled at the vertices and edge midpoints in rest position
    rays=[]
    for i in range(quality):
        z=(i+.5)*2/quality-1;r=np.sqrt(1-z*z);t=2*math.pi*.61803399*i
        rays.append(Vector((r*math.cos(t),r*math.sin(t),z)))
    def ao(data):
        p=Vector(data[:3]);n=Vector(data[3:]).normalized()
        p+=n*.002
        light=shadow=0
        for ray in rays:
            d=ray.dot(n)
            if d<.03:continue
            q,_,_,dist=tree.ray_cast(p,ray,.32)
            if q:shadow+=d*(1-dist/.32)**2
            light+=d
        return shadow/max(light,.1)
    occ=np.array([ao(v) for v in attr])
    shade={}
    for e in mesh.edges:
        i,j=e.vertices
        shade[i,j]=shade[j,i]=ao((attr[i]+attr[j])*.5)-.5*(occ[i]+occ[j])
    A=np.zeros((1024,1024,10))
    A[:,:,9]=-1
    overlap=0
    for index,f in enumerate(s.faces):
        tri=uvs[index]
        x0,y0=tri.min(0).astype(int);x1,y1=tri.max(0).astype(int)+1
        yy,xx=np.mgrid[y0:y1,x0:x1]
        coord=np.stack([xx.ravel()+.5,yy.ravel()+.5,np.ones(xx.size)]).T
        b=coord@np.linalg.inv(np.column_stack([tri,np.ones(3)]))
        use=b.min(1)>=-1e-8
        x=xx.ravel()[use];y=yy.ravel()[use];b=b[use]
        a=b@attr[f]
        val=b@occ[f]+4*sum(shade[f[i],f[i-1]]*b[:,i]*b[:,i-1] for i in range(3))
        overlap+=int(sum((A[y,x,9]>=0)&(b.min(1)>1e-7)))
        A[y,x,:9]=np.column_stack([a,val,b@np.array(s.uv[index])])
        A[y,x,9]=list(s.charts).index(s.ids[index])
    print('coverage',np.mean(A[:,:,9]>=0),'interior overlap',overlap)
    assert overlap==0
    return A
def savepic(pixels,path):
    h,w=pixels.shape[:2]
    im=bpy.data.images.new('proof',width=w,height=h,alpha=False)
    im.colorspace_settings.name='sRGB'
    im.pixels.foreach_set(np.ascontiguousarray(pixels,dtype='f').ravel())
    im.file_format='PNG';im.filepath_raw=os.path.abspath(path);im.save()
    bpy.data.images.remove(im)
def material(obj,art):
    pixels=np.ones((1024,1024,4),'f')
    pixels[:,:,:3]=np.clip(art/255,0,1)
    savepic(pixels,'tmp/paint.png')
    im=bpy.data.images.load(os.path.abspath('tmp/paint.png'))
    sc=bpy.context.scene
    sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=89
    sc.view_settings.view_transform='Standard'
    im.save_render(os.path.abspath('tmp/paint.jpg'))
    print('JPEG bytes',os.stat('tmp/paint.jpg').st_size)
    im=bpy.data.images.load(os.path.abspath('tmp/paint.jpg'))
    for name in ('body','eyes_shine'):
        mat=bpy.data.materials.new(name);mat.use_nodes=True
        bs=mat.node_tree.nodes.get('Principled BSDF')
        tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im
        mat.node_tree.links.new(tex.outputs[0],bs.inputs['Base Color'])
        mat.node_tree.nodes.active=tex;mat.use_backface_culling=True
        obj.data.materials.append(mat)
