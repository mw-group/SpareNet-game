"""Shared UV sheet, depth probes and colour bake."""
import bpy, numpy as np, math,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bake import expand
def pack(items):
    sizes={k:v for c in items for k,v in c.panel.items()}
    assert len(sizes)==sum(len(c.panel) for c in items)
    def fit(scale):
        todo=sorted(sizes,key=lambda k:-max(sizes[k])-.24*min(sizes[k]))
        slots=[(0,0,1024,1024)]
        boxes={}
        for key in todo:
            w,h=[round(sz*scale)+10 for sz in sizes[key]]
            poss=[(min(c-u,d-v),max(c-u,d-v),y,x,u,v,r) for x,y,c,d in slots for u,v,r in ((w,h,False),(h,w,True)) if u<=c and v<=d]
            if not poss:return
            _,_,y,x,w,h,r=min(poss)
            boxes[key]=(x+5,y+5,w-10,h-10,r)
            sub=set()
            for a,b,c,d in slots:
                if a>=x+w or b>=y+h or a+c<=x or b+d<=y:sub.add((a,b,c,d));continue
                if a<x:sub.add((a,b,x-a,d))
                if b<y:sub.add((a,b,c,y-b))
                if a+c>x+w:sub.add((x+w,b,a+c-x-w,d))
                if b+d>y+h:sub.add((a,y+h,c,b+d-y-h))
            slots=[p for p in sub if not any(p!=q and q[0]<=p[0] and q[1]<=p[1] and q[0]+q[2]>=p[0]+p[2] and q[1]+q[3]>=p[1]+p[3] for q in sub)]
        return boxes
    for scale in np.arange(1.06,.40,-.005):
        boxes=fit(scale)
        if boxes:break
    print('layout',len(boxes),round(scale,3),'face',boxes['face'])
    for o in items:o.boxes=boxes

def probe(obj,quick):
    me=obj.data
    V=np.array([v.co for v in me.vertices])
    N=np.array([v.normal for v in me.vertices])
    I=np.array([f.vertices[:] for f in me.polygons])
    tree=BVHTree.FromPolygons(V.tolist(),I.tolist(),all_triangles=True)
    R=26 if quick else 110
    rays=[]
    for k in range(R):
        z=2*(k+.5)/R-1;r=math.sqrt(1-z*z)
        rays.append(Vector((math.cos(k*2.4)*r,math.sin(k*2.4)*r,z)))
    def calc(p,n):
        norm=oc=0
        n=Vector(n).normalized()
        base=Vector(p)+.008*n
        for v in rays:
            t=v.dot(n)
            if t<=0:continue
            hit,_,_,d=tree.ray_cast(base,v,.34)
            if hit:oc+=t*(1-d/.34)**1.65
            norm+=t
        return oc/max(.01,norm)
    A=np.array([calc(p,n) for p,n in zip(V,N)])
    return np.column_stack([V,N,A]),I,calc

def bake_mesh(c,pic,mask,paint,quick):
    me=c.obj.data
    val,ids,ao=probe(c.obj,quick)
    tags=list(c.panel)
    label=np.array([t.value for t in me.attributes['cloth'].data])
    uv=(np.array([v.uv[:] for v in me.uv_layers.active.data])*[1024,-1024]+[0,1024]).reshape(-1,3,2)
    for tag,name in enumerate(tags):
        x,y,w,h,r=c.boxes[name]
        sub=uv[label==tag]-[x,y];ix=ids[label==tag]
        allow=2
        tmp=np.zeros((h*allow,w*allow,8))
        # The refined AO sampler interpolates probes on a barycentric grid
        for co,inds in zip(sub*allow,ix):
            a,b=co.min(0).astype(int);e,f=np.ceil(co.max(0)).astype(int)
            yy,xx=np.mgrid[b:f,a:e]
            dx=xx+.5-co[0,0];dy=yy+.5-co[0,1]
            p,q=co[1:]-co[0];det=p[0]*q[1]-p[1]*q[0]
            if abs(det)<.01:
                print('pinch',name,co)
                continue
            u=(dx*q[1]-dy*q[0])/det;v=(dy*p[0]-dx*p[1])/det
            ok=(u>=0)&(v>=0)&(u+v<=1)
            xx=xx[ok];yy=yy[ok];u=u[ok];v=v[ok]
            attrib=val[inds];value=np.column_stack([1-u-v,u,v])@attrib
            if not quick:
                lengths=np.linalg.norm(attrib[:,:3]-np.roll(attrib[:,:3],1,axis=0),axis=1)
                M=min(20,math.ceil(max(lengths)/.079))
                if M>1:
                    table=np.zeros((M+2,M+2))
                    for i in range(M+1):
                        for j in range(M-i+1):
                            point=np.array([1-(i+j)/M,i/M,j/M])@attrib
                            table[i,j]=ao(point[:3],point[3:6])
                    U=u*M;V=v*M
                    i=U.astype(int);j=V.astype(int)
                    a=U-i;b=V-j
                    d=np.maximum(0,a+b-1)
                    value[:,6]=table[i,j]*(1-a-b+d)+table[i+1,j]*(a-d)+table[i,j+1]*(b-d)+table[i+1,j+1]*d
            tmp[yy,xx,:7]=value;tmp[yy,xx,7]=1
        coverage=tmp[:,:,7]>0
        J,I=np.where(coverage)
        U=(I+.5)/w/allow;V=(J+.5)/h/allow
        if r:U,V=V,U
        attr=tmp[coverage]
        N=attr[:,3:6];N/=np.maximum(.01,np.linalg.norm(N,axis=1)[:,None])
        tmp[J,I,:3]=paint(name,U,V,*attr[:,:7].T)
        arr=tmp.reshape(h,allow,w,allow,8).sum((1,3))
        active=arr[:,:,7]>0
        pic[y:y+h,x:x+w][active]=arr[active,:3]/arr[active,7:8]
        mask[y:y+h,x:x+w]=active
def save(arr,path,alpha=True):
    h,w=arr.shape[:2]
    im=bpy.data.images.new('Sheet',width=w,height=h,alpha=alpha)
    im.colorspace_settings.name='sRGB'
    im.pixels.foreach_set(np.clip(arr,0,1).astype('f').ravel())
    im.filepath_raw=os.path.abspath(path);im.file_format='PNG';im.save()
    bpy.data.images.remove(im)
def bake(cages,mats,paint,quick):
    pic=np.zeros((1024,1024,3),dtype='f');mask=np.zeros((1024,1024),bool)
    for c in cages:bake_mesh(c,pic,mask,paint,quick)
    print('Atlas coverage',round(100*mask.mean(),2))
    expand(pic,mask,15)
    pic[~mask]=[82,39,44]
    arr=np.ones((1024,1024,4),dtype='f');arr[:,:,:3]=np.clip(pic[::-1]/255,0,1)
    save(arr,'tmp/color.png',False)
    im=bpy.data.images.new('Letters',width=1024,height=1024,alpha=False)
    im.colorspace_settings.name='sRGB'
    im.pixels.foreach_set(arr.ravel())
    sc=bpy.context.scene
    im.filepath_raw=os.path.abspath('tmp/color.jpg')
    sc.render.image_settings.quality=88;im.file_format='JPEG'
    im.save(quality=88)
    bpy.data.images.remove(im)
    print('JPEG size',os.stat('tmp/color.jpg').st_size)
    im=bpy.data.images.load(os.path.abspath('tmp/color.jpg'));im.pack()
    for m in mats:
        m.use_nodes=True;m.use_backface_culling=True
        nodes=m.node_tree.nodes
        tex=nodes.new('ShaderNodeTexImage');tex.image=im
        m.node_tree.links.new(tex.outputs[0],nodes.get('Principled BSDF').inputs['Base Color'])
        nodes.active=tex
    return im
