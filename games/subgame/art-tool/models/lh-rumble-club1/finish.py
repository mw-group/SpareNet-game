"""Bake the hand-authored paint functions in paint.py to the actual Blender triangles."""
import bpy, os, numpy as np
import __main__ as main, sculpt as sc, paint
from mathutils.bvhtree import BVHTree
from mathutils import Vector
def occlusion(m):
    tree=BVHTree.FromPolygons([v.co for v in m.vertices],[t.vertices for t in m.loop_triangles],all_triangles=True)
    count=120
    i=np.arange(count)
    z=2*(i+.5)/count-1; a=i*2.399963
    r=np.sqrt(1-z*z)
    rays=[Vector((x,y,z)) for x,y,z in zip(r*np.cos(a),r*np.sin(a),z)]
    out=[]
    for v in m.vertices:
        n=v.normal
        orig=v.co+n*.0018
        d=0
        for ray in rays:
            w=n.dot(ray)
            if w>0:
                hit=tree.ray_cast(orig,ray,.205)[3]
                if hit!=None:d+=w*(1-hit/.205)**1.5
        out.append(d*4/count)
    return np.array(out)
def to_linear(c):
    return np.where(c>.04045,((c+.055)/1.055)**2.4,c/12.92)
def write(pix,name,fmt):
    h,w=pix.shape[:2]
    im=bpy.data.images.new('buffer',width=w,height=h,alpha=False,float_buffer=True)
    im.pixels.foreach_set(np.concatenate([to_linear(np.clip(pix[::-1]/255,0,1)),np.ones((h,w,1))],axis=2).astype('f').ravel())
    scn=main.scene; settings=scn.render.image_settings
    settings.file_format=fmt;settings.color_mode='RGB';settings.quality=99
    scn.view_settings.view_transform='Standard'
    im.save_render(os.path.abspath(name),scene=scn)
    bpy.data.images.remove(im)
    return bpy.data.images.load(os.path.abspath(name),check_existing=False)
def bake(m,ss=1):
    m.calc_loop_triangles()
    data=np.column_stack((np.array(sc.P),[v.normal[:] for v in m.vertices],occlusion(m))).astype('f')
    uv=m.uv_layers.active
    coords=np.array([d.uv[:] for d in uv.data]);coords[:,1]=1-coords[:,1];coords*=1024*ss
    img=np.zeros((1024,1024,3),dtype='f'); inside=np.zeros((1024,1024),bool)
    byname={p:[] for p in sc.charts}
    for t in m.loop_triangles:byname[sc.parts[t.polygon_index]].append(t)
    for part,triangles in byname.items():
        x,y,w,h=sc.charts[part]
        samples=np.zeros((h*ss,w*ss,7),dtype='f')
        offset=np.array([x*ss,y*ss])
        for t in triangles:
            A,B,C=coords[list(t.loops)]-offset
            a,b=B-A,C-A
            det=a[0]*b[1]-a[1]*b[0]
            lx,ly=np.floor(np.minimum(np.minimum(A,B),C)).astype(int)
            hx,hy=np.ceil(np.maximum(np.maximum(A,B),C)).astype(int)
            j,i=np.mgrid[ly:hy,lx:hx]
            dx=i+.5-A[0];dy=j+.5-A[1]
            u=(dx*b[1]-dy*b[0])/det;v=(dy*a[0]-dx*a[1])/det
            hit=(u>=-1e-6)&(v>=-1e-6)&(u+v<1.000001)
            u=u[hit,None];v=v[hit,None]
            p,q,r=data[list(t.vertices)]
            samples[j[hit],i[hit]]=p+(q-p)*u+(r-p)*v
        hit=np.linalg.norm(samples[:,:,:3],axis=2)>0
        j,i=np.where(hit)
        albedo=paint.shade(part,(i+.5)/(w*ss),(j+.5)/(h*ss),*samples[hit].T)
        rgb=np.zeros((h*ss,w*ss,3),'f')
        rgb[hit]=albedo
        C=rgb.reshape(h,ss,w,ss,3).sum(axis=(1,3));cnt=hit.reshape(h,ss,w,ss).sum(axis=(1,3))
        img[y:y+h,x:x+w]=C/np.maximum(cnt,1)[:,:,None]
        inside[y:y+h,x:x+w]=cnt>0
    print('atlas coverage',inside.mean())
    # Iterative colour bleed, independently extending every painted edge.
    for k in range(12):
        js,is_=np.where(~inside)
        if not len(js):break
        count=np.zeros((len(js),1),'f')
        sums=np.zeros((len(js),3),'f')
        for dy,dx in [(0,1),(0,-1),(1,0),(-1,0),(1,1),(-1,1),(1,-1),(-1,-1)]:
            u=(js+dy).clip(0,1023);v=(is_+dx).clip(0,1023)
            count[:,0]+=inside[u,v]
            sums+=img[u,v]
        img[js,is_]=sums/np.maximum(count,1)
        inside[js,is_]=count[:,0]>0
    return write(img,'tmp/glaze.jpg','JPEG')
def finish(obj):
    tex=bake(obj.data,2 if 'hq' in main.args or 'all' in main.args else 1) if 'reuse' not in main.args else bpy.data.images.load(os.path.abspath('tmp/glaze.jpg'))
    mat=bpy.data.materials['wax']
    mat.use_nodes=True
    tree=mat.node_tree
    tree.nodes.clear()
    out=tree.nodes.new('ShaderNodeOutputMaterial')
    bsdf=tree.nodes.new('ShaderNodeBsdfPrincipled')
    n=tree.nodes.new('ShaderNodeTexImage');n.image=tex
    tree.links.new(n.outputs[0],bsdf.inputs['Base Color']);tree.links.new(bsdf.outputs[0],out.inputs[0])
    tree.nodes.active=n
    obj.data.materials.append(mat)
    if 'all' in main.args:
        import package
        package.publish(obj)
    else:
        main.row(obj,[0,64,180,90,-36],'tmp/paint.png',2500,1000,1)
